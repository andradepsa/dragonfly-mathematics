#!/usr/bin/env python3
"""Dragonfly content-quality checker (separate program).

Objective score 0-100 with a per-criterion report. Fully local and
automatic: no API, no external service, no rate limit. Rigorous gate:
total >= MIN_SCORE (85) AND every criterion >= 80% of its maximum AND no
hard failure - any weak criterion bars the article, however high the
total. Enforced by the pre-test and again by the publishing test.

Criteria (100): structure 15, depth 20, references 20, coherence
(abstract-conclusion) 15, repetition 10, readability 10, originality 10.

Usage: python3 program/quality_check.py article.json [--json]
Exit 0 = approved (>= MIN_SCORE), 1 = barred.
"""
import json, sys, re, pathlib
from common import CFG, word_count, norm

MIN_SCORE = CFG.get("quality_min_score", 85)
CRITERION_MIN = CFG.get("quality_criterion_min_fraction", 0.8)
_ROOT = pathlib.Path(__file__).resolve().parent.parent
try:
    _SOURCES = json.loads((_ROOT / "theoretical-base-sources.json").read_text(encoding="utf-8"))["sources"]
except Exception:
    _SOURCES = []
STOP = set("the a an and or of to in for on with as by is are be this that from it its at".split())
MIDDLE = {"research": ("Method", "Results and Discussion"),
          "case-study": ("Method", "Results and Discussion"),
          "game-design": ("Method", "Development and Discussion")}

def _expected(t):
    m, r = MIDDLE.get(t, ("Approach", "Development and Discussion"))
    return ["Introduction", "Theoretical Background", m, r, "Conclusion"]

def _sentences(t):
    return [s.strip() for s in re.split(r"[.!?]+", t) if len(s.split()) >= 4]

def _shingles(words, n=8):
    return {" ".join(words[i:i+n]) for i in range(max(0, len(words)-n+1))}

def _sim(a, b):
    return len(a & b) / max(1, min(len(a), len(b))) if a and b else 0

def _cited(body):
    out = []
    for grp in re.findall(r"\[([0-9]+(?:\s*,\s*[0-9]+)*)\]", body):
        out += [int(x) for x in grp.split(",")]
    return out

def _recognized(r):
    if not isinstance(r, dict):
        return None
    src = " ".join(norm(r.get("source", ""))) + " " + " ".join(norm(r.get("database", "")))
    urls = " ".join(str(r.get(k, "")).lower() for k in ("url", "source_site"))
    for s in _SOURCES:
        if any(d in urls for d in s["domains"]):
            return s
        if any((" " + a + " ") in (" " + src + " ") for a in s["aliases"]):
            return s
    return None

def quality_report(a):
    """Return {score, min_score, approved, criteria:{name:{score,max,notes}}}."""
    crit = {}
    def add(name, score, maximum, notes):
        crit[name] = {"score": round(max(0, min(maximum, score)), 1),
                      "max": maximum, "notes": notes}
    if not isinstance(a, dict):
        a = {}
    secs = [s for s in a.get("sections", []) if isinstance(s, dict)] \
        if isinstance(a.get("sections"), list) else []
    titles = [s.get("title", "") for s in secs]
    body = " ".join(s.get("text", "") for s in secs)
    abstract = a.get("abstract", "") if isinstance(a.get("abstract"), str) else ""
    words = word_count(a)
    refs = a.get("references", []) if isinstance(a.get("references"), list) else []
    cited = _cited(body)

    # --- structure (15)
    notes, sc = [], 0
    if titles == _expected(a.get("article_type", "")):
        sc += 6
    else:
        notes.append("sections not in standard order for the article type")
    lens = [len(s.get("text", "").split()) for s in secs]
    if lens and min(lens) >= 120:
        sc += 3
    else:
        notes.append("a section is under 120 words")
    if lens and max(lens) <= 3 * max(1, min(lens)):
        sc += 2
    else:
        notes.append("sections very unbalanced")
    abw = len(abstract.split())
    if 150 <= abw <= 250:
        sc += 2
    else:
        notes.append(f"abstract {abw} words (150-250)")
    kw = a.get("keywords", [])
    if isinstance(kw, list) and 3 <= len(kw) <= 6:
        sc += 2
    else:
        notes.append("keywords must be 3-6")
    add("structure", sc, 15, notes)

    # --- depth (20): 10-15 pages of substance, citations, evidence objects
    notes, sc = [], 0
    lo, hi = CFG.get("min_words", 4900), CFG.get("max_words", 8600)
    if lo <= words <= hi:
        sc += 10
    elif words >= lo * 0.6:
        sc += 5; notes.append(f"{words} words, outside {lo}-{hi} for 10-15 pages")
    else:
        notes.append(f"only {words} words, far below {lo} for 10 pages")
    if lens and sum(lens) / len(lens) >= 700:
        sc += 4
    elif lens and sum(lens) / len(lens) >= 400:
        sc += 2; notes.append("sections could be deeper")
    else:
        notes.append("sections shallow on average")
    density = len(cited) / max(1, words / 1000)
    if density >= 3:
        sc += 3
    elif density >= 1.5:
        sc += 1.5; notes.append("citation density low")
    else:
        notes.append("almost no citations for the length")
    extras = sum(len(a.get(k, [])) for k in ("figures", "tables", "equations")
                 if isinstance(a.get(k), list))
    sc += 3 if extras >= 2 else (1.5 if extras == 1 else 0)
    if not extras:
        notes.append("no figure/table/equation")
    add("depth", sc, 20, notes)

    # --- references (20): grounded, linked, cited, recognized base
    notes, sc = [], 0
    if len(refs) >= 8:
        sc += 4
    elif len(refs) >= 5:
        sc += 2.5; notes.append("only 5-7 references")
    else:
        notes.append("fewer than 5 references")
    structured = sum(1 for r in refs if isinstance(r, dict)
                     and all(r.get(k) for k in ("authors", "year", "title", "source")))
    linked = sum(1 for r in refs if isinstance(r, dict) and
                 (re.fullmatch(r"10\.\d{4,9}/[A-Za-z0-9._;()/:+-]+", str(r.get("doi", "")))
                  or re.fullmatch(r"https?://[^\s{}<>\\]+", str(r.get("url", "")))))
    if refs and structured == len(refs):
        sc += 4
    else:
        notes.append("unstructured reference(s)")
    if refs and linked == len(refs):
        sc += 4
    else:
        notes.append("reference without DOI or clean link")
    rec = [_recognized(r) for r in refs]
    rec_idx = [i for i, s in enumerate(rec, 1) if s]
    if len(rec_idx) >= 3:
        sc += 3
    else:
        notes.append("under 3 references from recognized scientific sources")
    if len({rec[i-1]["name"] for i in rec_idx}) >= 2:
        sc += 2
    else:
        notes.append("recognized base from a single source")
    tb = next((s.get("text", "") for s in secs if s.get("title") == "Theoretical Background"), "")
    if len({rec[n-1]["name"] for n in _cited(tb) if 1 <= n <= len(rec) and rec[n-1]}) >= 2:
        sc += 2
    else:
        notes.append("Theoretical Background cites under 2 recognized sources")
    if refs and all(i in cited for i in range(1, len(refs) + 1)):
        sc += 1
    else:
        notes.append("reference never cited")
    add("references", sc, 20, notes)

    # --- coherence abstract <-> conclusion / title (15)
    notes, sc = [], 0
    def content_words(t):
        return {w for w in norm(t) if len(w) > 3 and w not in STOP}
    concl = next((s.get("text", "") for s in secs if s.get("title") == "Conclusion"), "")
    aw, cw, tw = content_words(abstract), content_words(concl), content_words(a.get("title", ""))
    overlap = len(aw & cw) / max(1, min(len(aw), len(cw))) if aw and cw else 0
    if overlap >= 0.35:
        sc += 7
    elif overlap >= 0.2:
        sc += 4; notes.append("abstract-conclusion overlap modest")
    else:
        notes.append("abstract and conclusion barely share vocabulary")
    low = abstract.lower()
    parts = sum(1 for words_ in (["objective", "aim", "purpose", "goal"],
                                 ["method", "approach", "review", "analysis", "study", "design"],
                                 ["result", "finding", "show", "found", "evidence"],
                                 ["conclusion", "conclude", "therefore", "contribute"])
                if any(w in low for w in words_))
    sc += parts  # up to 4
    if parts < 4:
        notes.append("abstract missing objective/method/result/conclusion")
    if tw and len(tw & aw) / len(tw) >= 0.4:
        sc += 4
    elif tw and tw & aw:
        sc += 2; notes.append("title weakly reflected in abstract")
    else:
        notes.append("title not reflected in abstract")
    add("coherence", sc, 15, notes)

    # --- repetition (10)
    notes, sc = [], 10
    sents = [" ".join(norm(s)) for s in _sentences(abstract + " " + body)]
    dup = [s for s in set(sents) if sents.count(s) > 1 and len(s.split()) >= 8]
    if dup:
        sc -= min(4, len(dup)); notes.append(f"{len(dup)} repeated sentence(s)")
    paras = [" ".join(norm(p)) for p in re.split(r"\n\s*\n", body) if len(p.split()) >= 20]
    if len(paras) != len(set(paras)):
        sc -= 3; notes.append("duplicate paragraph")
    sh = [_shingles(norm(s.get("text", ""))) for s in secs]
    worst = max((_sim(sh[i], sh[j]) for i in range(len(sh))
                 for j in range(i + 1, len(sh))), default=0)
    if worst >= 0.35:
        sc -= 3; notes.append(f"sections too similar ({worst:.2f})")
    elif worst >= 0.2:
        sc -= 1.5; notes.append(f"sections somewhat similar ({worst:.2f})")
    if _sim(_shingles(norm(abstract)), _shingles(norm(body))) >= 0.35:
        sc -= 2; notes.append("abstract copied from body")
    add("repetition", sc, 10, notes)

    # --- readability (10)
    notes, sc = [], 0
    sl = [len(s.split()) for s in _sentences(body)]
    if sl:
        avg = sum(sl) / len(sl)
        sc += 5 if avg <= 25 else (3 if avg <= 35 else 0)
        if avg > 25:
            notes.append(f"average sentence {avg:.0f} words")
        long_ = sum(1 for x in sl if x > 60)
        sc += 3 if not long_ else max(0, 3 - long_)
        if long_:
            notes.append(f"{long_} sentence(s) over 60 words")
        paras_w = [len(p.split()) for p in re.split(r"\n\s*\n", body) if p.strip()]
        sc += 2 if paras_w and max(paras_w) <= 350 else 0
        if paras_w and max(paras_w) > 350:
            notes.append("very long paragraph(s)")
    else:
        notes.append("no readable body text")
    add("readability", sc, 10, notes)

    # --- originality (10): lexical diversity, unique shingles, no filler
    notes, sc = [], 0
    vocab = norm(body)
    if vocab:
        ttr = len(set(vocab)) / len(vocab)
        sc += 5 if ttr >= 0.18 else (3 if ttr >= 0.12 else 1)
        if ttr < 0.18:
            notes.append(f"lexical diversity {ttr:.2f}")
        all_sh = [" ".join(vocab[i:i+8]) for i in range(max(0, len(vocab) - 7))]
        uniq = len(set(all_sh)) / max(1, len(all_sh))
        sc += 5 if uniq >= 0.95 else (3 if uniq >= 0.85 else 0)
        if uniq < 0.95:
            notes.append(f"repeated phrasing (unique 8-grams {uniq:.2f})")
    else:
        notes.append("empty body")
    add("originality", sc, 10, notes)

    score = round(sum(c["score"] for c in crit.values()), 1)
    # Rigorous gate: high total is not enough - ANY weak criterion bars.
    weak = [k for k, v in crit.items() if v["score"] < v["max"] * CRITERION_MIN]
    hard = []
    if not (CFG.get("min_words", 4900) <= words <= CFG.get("max_words", 8600)):
        hard.append(f"words {words} outside {CFG.get('min_words',4900)}-{CFG.get('max_words',8600)} (10-15 pages)")
    if len(rec_idx) < 3:
        hard.append("under 3 references from recognized scientific sources")
    if refs and linked < len(refs):
        hard.append("reference without DOI or clean link")
    if dup:
        hard.append("repeated sentence(s)")
    return {"score": score, "min_score": MIN_SCORE,
            "criterion_min_fraction": CRITERION_MIN,
            "weak_criteria": weak, "hard_failures": hard,
            "approved": score >= MIN_SCORE and not weak and not hard,
            "criteria": crit}

def format_report(rep):
    lines = [f"Quality score: {rep['score']}/100 "
             f"({'APPROVED' if rep['approved'] else 'BARRED'}, minimum {rep['min_score']}, "
             f"every criterion >= {int(rep.get('criterion_min_fraction',0.8)*100)}%)"]
    if rep.get("weak_criteria"):
        lines.append("  WEAK CRITERIA (barred): " + ", ".join(rep["weak_criteria"]))
    if rep.get("hard_failures"):
        lines.append("  HARD FAILURES: " + "; ".join(rep["hard_failures"]))
    for name, c in rep["criteria"].items():
        line = f"  {name}: {c['score']}/{c['max']}"
        if c["notes"]:
            line += " — " + "; ".join(c["notes"])
        lines.append(line)
    return "\n".join(lines)

if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--json"]
    a = json.load(open(args[0], encoding="utf-8"))
    rep = quality_report(a)
    print(json.dumps(rep, ensure_ascii=False, indent=2) if "--json" in sys.argv
          else format_report(rep))
    sys.exit(0 if rep["approved"] else 1)
