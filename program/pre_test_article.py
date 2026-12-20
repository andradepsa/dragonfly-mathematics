#!/usr/bin/env python3
"""Dragonfly pre-test: universal article standard (article-standard.md).
Any article type, international paper format, English only, 10-15 pages.
Many tests at once: structure, size, citations, declarations, references,
readability, internal repetition and language. All must pass.
Usage: python3 program/pre_test_article.py article.json"""
import json,sys,re,unicodedata,pathlib
from common import CFG,word_count,norm,parse_published_at
from quality_check import quality_report,MIN_SCORE as QUALITY_MIN
import datetime
_ROOT=pathlib.Path(__file__).resolve().parent.parent
try:
    THEORETICAL_SOURCES=json.loads((_ROOT/"theoretical-base-sources.json").read_text(encoding="utf-8"))["sources"]
except Exception:
    THEORETICAL_SOURCES=[]
def recognized_source(r):
    """Match a reference against the recognized scientific-source registry
    (theoretical-base-sources.json) by source name/alias or URL domain.
    BNCC/MEC deliberately does not count: it is curricular alignment only."""
    src=" ".join(norm(r.get("source","")))+" "+" ".join(norm(r.get("database","")))
    urls=" ".join(str(r.get(k,"")).lower() for k in ("url","source_site"))
    for s in THEORETICAL_SOURCES:
        if any(d in urls for d in s["domains"]): return s
        if any((" "+a+" ") in (" "+src+" ") for a in s["aliases"]): return s
    return None
PT_MARKERS={"artigo","cientifico","cientifica","resumo","introducao","conclusao","disciplina","palavras-chave","referencias","matematica","portugues","geografia","biologia","quimica","fisica","historia","filosofia","sociologia","literatura","informatica","ingles"}
TYPES={"research","review","theoretical","case-study","educational","science-communication","game-design"}
MIDDLE={"research":("Method","Results and Discussion"),"case-study":("Method","Results and Discussion"),"game-design":("Method","Development and Discussion")}
def expected_sections(t):
    m,r=MIDDLE.get(t,("Approach","Development and Discussion"))
    return ["Introduction","Theoretical Background",m,r,"Conclusion"]
def sentences(t): return [s.strip() for s in re.split(r"[.!?]+",t) if len(s.split())>=4]
def shingles(words,n=8): return {" ".join(words[i:i+n]) for i in range(max(0,len(words)-n+1))}
def sim(a,b): return len(a&b)/max(1,min(len(a),len(b))) if a and b else 0
def fingerprint(a): return sorted(shingles(norm(a.get("abstract",""))))
def cited_numbers(body):
    out=[]
    for grp in re.findall(r"\[([0-9]+(?:\s*,\s*[0-9]+)*)\]",body):
        out += [int(x) for x in grp.split(",")]
    return out
def validate(a):
    e=[]
    if not isinstance(a,dict): return ["article must be a JSON object"]
    for k in ("slug","title","abstract","discipline","author","orcid","language","article_type"):
        if not isinstance(a.get(k,""),str): e.append(f"{k} must be text"); a=dict(a); a[k]=""
    if not re.fullmatch(r"[a-z0-9-]{8,100}",a.get("slug","")): e.append("invalid slug")
    if not (30<=len(a.get("title",""))<=160): e.append("title must be 30-160 characters")
    if a.get("language")!="en": e.append('language must be "en" (English only)')
    if a.get("article_type") not in TYPES: e.append("article_type must be one of: "+", ".join(sorted(TYPES)))
    if a.get("discipline") not in CFG["disciplines"]: e.append("discipline must be one of the 14 Dragonfly disciplines, in English")
    if a.get("author")!="Paulo Sérgio de Andrade": e.append("author must be Paulo Sérgio de Andrade")
    if a.get("orcid")!=CFG.get("author_orcid"): e.append(f"orcid must be {CFG.get('author_orcid')}")
    if a.get("bncc") and not re.fullmatch(r"EM13[A-Z]{2,3}\d{3}",a["bncc"]): e.append("invalid BNCC code (e.g. EM13MAT507)")
    _pub=parse_published_at(a)
    if _pub is None: e.append('published_at required, valid day/month/year + Greenwich time in UTC, e.g. "2026-12-20T22:05:00Z"')
    elif _pub>datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=5): e.append("published_at must not be in the future (UTC)")
    ab=a.get("abstract",""); abw=len(ab.split())
    if not (150<=abw<=250): e.append(f"abstract must be 150-250 words (has {abw})")
    low=ab.lower()
    for label,words in [("objective",["objective","aim","purpose","goal"]),("method/approach",["method","approach","review","analysis","study","design"]),("result/finding",["result","finding","show","found","evidence"]),("conclusion",["conclusion","conclude","therefore","contribute"])]:
        if not any(w in low for w in words): e.append(f"abstract must state its {label}")
    kw=a.get("keywords",[])
    if not isinstance(kw,list) or not all(isinstance(k,str) and k.strip() for k in kw):
        e.append("keywords must be a list of 3-6 words"); kw=[k for k in kw if isinstance(k,str)] if isinstance(kw,list) else []
    if not (3<=len(kw)<=6): e.append("keywords must be 3-6")
    if len({k.lower() for k in kw})!=len(kw): e.append("duplicate keyword")
    secs=a.get("sections",[])
    if not isinstance(secs,list) or not all(isinstance(x,dict) for x in secs):
        e.append("sections must be a list of objects"); secs=[x for x in secs if isinstance(x,dict)] if isinstance(secs,list) else []
    for x in secs:
        if not isinstance(x.get("title",""),str): x["title"]=""
        if not isinstance(x.get("text",""),str): x["text"]=""
    titles=[s.get("title","") for s in secs]
    exp=expected_sections(a.get("article_type",""))
    if titles!=exp: e.append(f"sections must be exactly, in order: {' > '.join(exp)} (got: {' > '.join(titles) or 'none'})")
    for s in secs:
        if len(s.get("text","").split())<120: e.append(f"section too short (min 120 words): {s.get('title')}")
    refs=a.get("references",[])
    if not isinstance(refs,list): e.append("references must be a list"); refs=[]
    if len(refs)<5: e.append("at least 5 structured references")
    for i,r in enumerate(refs,1):
        if not isinstance(r,dict) or not all(r.get(k) for k in ("authors","year","title","source")):
            e.append(f"reference {i} must have authors, year, title, source"); continue
        try: year=int(r["year"])
        except (TypeError,ValueError): year=0
        if not (1900<=year<=2100): e.append(f"reference {i} year out of range")
        if r.get("doi") and not re.fullmatch(r"10\.\d{4,9}/[A-Za-z0-9._;()/:+-]+",str(r["doi"])): e.append(f"reference {i} invalid DOI")
        if not r.get("doi") and not re.fullmatch(r"https?://[^\s{}<>\\]+",str(r.get("url",""))): e.append(f"reference {i} needs a DOI or a clean http(s) url")
    body=" ".join(s.get("text","") for s in secs)
    cited=cited_numbers(body)
    if cited and (min(cited)<1 or max(cited)>len(refs)): e.append("citation [n] outside the reference list")
    uncited=[i for i in range(1,len(refs)+1) if i not in cited]
    if uncited: e.append("references never cited in the text: "+", ".join(map(str,uncited)))
    if list(dict.fromkeys(cited))!=sorted(set(cited)): e.append("references must be numbered in first-citation order")
    for s in secs:
        if s.get("title")!="Conclusion" and not cited_numbers(s.get("text","")):
            e.append(f"section without any citation: {s.get('title')}")
    # Theoretical base beyond BNCC: strong, recognized scientific sources.
    rec=[recognized_source(r) if isinstance(r,dict) else None for r in refs]
    rec_idx=[i for i,s in enumerate(rec,1) if s]
    if len(rec_idx)<3: e.append(f"theoretical base too weak: at least 3 references from recognized scientific sources (theoretical-base-sources.json), beyond BNCC (has {len(rec_idx)})")
    if len({rec[i-1]["name"] for i in rec_idx})<2: e.append("theoretical base needs at least 2 distinct recognized scientific sources")
    if sum(1 for i in rec_idx if rec[i-1]["category"] in {"journal","publisher","index","database","preprint"})<2: e.append("theoretical base needs at least 2 references from recognized journals/publishers/indexes/databases (not only institutions/BNCC)")
    tb=next((s.get("text","") for s in secs if s.get("title")=="Theoretical Background"),"")
    tb_rec={rec[n-1]["name"] for n in cited_numbers(tb) if 1<=n<=len(rec) and rec[n-1]}
    if len(tb_rec)<2: e.append("Theoretical Background must cite at least 2 distinct recognized scientific sources (beyond BNCC)")
    decl=a.get("declarations",{})
    if not isinstance(decl,dict): e.append("declarations must be an object"); decl={}
    for k in ("ethics","funding","conflict_of_interest","data_availability","author_contributions","license"):
        if not str(decl.get(k,"")).strip(): e.append(f"declaration missing: {k}")
    if decl.get("license") and "CC BY 4.0" not in decl["license"]: e.append("license must be CC BY 4.0")
    for kind in ("figures","tables"):
        items=a.get(kind,[])
        if not isinstance(items,list): e.append(f"{kind} must be a list"); continue
        for i,f in enumerate(items,1):
            if not isinstance(f,dict) or not f.get("caption") or not f.get("source"):
                e.append(f"{kind[:-1]} {i} needs caption and source"); continue
            if kind=="figures" and f.get("file") and not re.fullmatch(r"[A-Za-z0-9._-]+\.(png|jpg|jpeg|pdf)",str(f["file"])):
                e.append(f"figure {i} file must be a plain png/jpg/pdf filename (no path)")
            if kind=="tables" and f.get("rows"):
                rows=f["rows"]
                if not isinstance(rows,list) or not all(isinstance(r,list) and r for r in rows) or len({len(r) for r in rows})!=1:
                    e.append(f"table {i} rows must all have the same number of cells")
    eqs=a.get("equations",[])
    if not isinstance(eqs,list) or not all(isinstance(x,str) and x.strip() for x in eqs):
        e.append("equations must be a list of LaTeX strings")
    else:
        for i,x in enumerate(eqs,1):
            if any(t in x for t in (r"\input",r"\include",r"\write",r"\openout",r"\immediate")):
                e.append(f"equation {i} contains a forbidden LaTeX command")
    # The paper carries the journal name + ORCID only: the author name must
    # not appear in title/abstract/keywords/sections (declarations are
    # rewritten to "The author" by the generator).
    if "Paulo" in (a.get("title","")+" "+ab+" "+" ".join(kw)+" "+body) or "Andrade" in (a.get("title","")+" "+ab+" "+" ".join(kw)+" "+body):
        e.append("author name must not appear in the paper text (journal name + ORCID only)")
    words=word_count(a); pages=words/CFG["words_per_page"]
    if words<CFG.get("min_words",4900): e.append(f"article too short for 10 pages: {words} words (min {CFG.get('min_words',4900)} words, PDF must be 10-15 pages)")
    if words>CFG.get("max_words",8600): e.append(f"article too long for 15 pages: {words} words (max {CFG.get('max_words',8600)} words, PDF must be 10-15 pages)")
    sents=[" ".join(norm(s)) for s in sentences(ab+" "+body)]
    dup=[s for s in set(sents) if sents.count(s)>1 and len(s.split())>=8]
    if dup: e.append(f"repeated sentence(s) inside the article: {len(dup)}")
    paras=[" ".join(norm(p)) for p in re.split(r"\n\s*\n",body) if len(p.split())>=20]
    if len(paras)!=len(set(paras)): e.append("duplicate paragraph inside the article")
    sh=[shingles(norm(s.get("text",""))) for s in secs]
    for i in range(len(sh)):
        for j in range(i+1,len(sh)):
            if sim(sh[i],sh[j])>=0.35: e.append(f"sections too similar (repetition): {titles[i]} x {titles[j]}")
    if sim(shingles(norm(ab)),shingles(norm(body)))>=0.35: e.append("abstract copied from the body (repetition)")
    sl=[len(s.split()) for s in sentences(body)]
    if sl and sum(sl)/len(sl)>35: e.append("sentences too long on average (>35 words)")
    if sl and max(sl)>60: e.append("sentence over 60 words")
    full=(a.get("title","")+" "+ab+" "+" ".join(titles)+" "+body).lower()
    plain="".join(c for c in unicodedata.normalize("NFKD",full) if not unicodedata.combining(c))
    found=sorted(PT_MARKERS & set(re.findall(r"[a-z-]+",plain)))
    if found: e.append("Portuguese text found, articles are English only: "+", ".join(found))
    _q=quality_report(a)
    if not _q["approved"]:
        _weak=", ".join(f"{k} {v['score']}/{v['max']}" for k,v in _q["criteria"].items() if v["score"]<v["max"]*0.7)
        e.append(f"content quality {_q['score']}/100 below minimum {QUALITY_MIN} (weak: {_weak}); run program/quality_check.py for the full report")
    txt=json.dumps(a,ensure_ascii=False).lower()
    for x in ["lorem","placeholder","todo","xxx","example text"]:
        if re.search(r"\b"+re.escape(x)+r"\b",txt): e.append(f"placeholder not allowed: {x}")
    return e
if __name__=="__main__":
    a=json.load(open(sys.argv[1],encoding="utf-8")); e=validate(a)
    print("REJECTED: "+"; ".join(e) if e else f"APPROVED {a['slug']} [{a.get('article_type')}] ~{word_count(a)/CFG['words_per_page']:.1f} pages, {word_count(a)} words")
    sys.exit(1 if e else 0)
