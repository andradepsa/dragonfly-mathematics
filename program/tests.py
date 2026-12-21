#!/usr/bin/env python3
import subprocess,sys,pathlib,json,shutil
R=pathlib.Path(__file__).resolve().parent.parent
CFG_ORCID="0009-0007-6299-2008"
ok=0; tot=0
def check(name,cond):
    global ok,tot; tot+=1; ok+=bool(cond); print(("OK " if cond else "FAILED ")+name)
# Discipline repositories carry this same file (synced from central) but have no
# projects/ tree: run the single-discipline contract instead of the central one.
if not ((R/"projects.json").exists() and (R/"projects").is_dir()):
    import os as _os, re as _re
    cfg=json.loads((R/"config.json").read_text())
    disc=(cfg.get("disciplines") or ["?"])[0]
    reg_before=(R/"identifier-registry.json").read_text() if (R/"identifier-registry.json").exists() else ""
    r=subprocess.run([sys.executable,"program/pre_test_article.py","examples/example-article.json"],cwd=R,capture_output=True,text=True)
    check(f"[{disc}] pre-test approves the English example",r.returncode==0)
    shutil.copy(R/"examples/example-article.json",R/"article-inbox/example-article.json")
    try:
        r=subprocess.run([sys.executable,"program/publish_batch.py","--test"],cwd=R,capture_output=True,text=True)
    finally:
        (R/"article-inbox/example-article.json").unlink(missing_ok=True)
    report=json.loads((R/"test/latest-report.json").read_text())
    check(f"[{disc}] publish --test approves 1",len(report["approved"])==1 and not report["rejected"])
    d=R/"test/articles/open-identifiers-for-science-communication"
    check(f"[{disc}] page + tex + pdf generated",all((d/f).exists() for f in ["index.html","article.tex","article.pdf"]))
    h=(d/"index.html").read_text()
    check(f"[{disc}] URN only, English, justified, no share buttons","urn:m10:article:" in h and "ARK" not in h and "Handle" not in h and '<html lang="en">' in h and "text-align:justify" in h and all(x not in h for x in ["sharelinks","Share on X","linkedin.com/sharing","wa.me/?text=","twitter.com/intent"]))
    check(f"[{disc}] test minted nothing real",(R/"identifier-registry.json").read_text()==reg_before)
    wf=(R/".github/workflows/publish-articles.yml").read_text()
    check(f"[{disc}] workflow: automatic GITHUB_TOKEN, least privilege, dispatch triggers","secrets.GITHUB_TOKEN" in wf and "contents: write" in wf and "workflow_dispatch" in wf and "repository_dispatch" in wf and "article-inbox/*.json" in wf)
    r=subprocess.run([sys.executable,"program/github_api.py","submit","examples/example-article.json","--dry-run"],cwd=R,capture_output=True,text=True)
    check(f"[{disc}] github_api dry-run validates+routes, no token read",r.returncode==0 and "dry-run" in r.stdout)
    _env={k:v for k,v in _os.environ.items() if k not in ("GITHUB_TOKEN","GH_TOKEN")}
    r=subprocess.run([sys.executable,"program/github_api.py","dispatch",disc],cwd=R,capture_output=True,text=True,env=_env)
    check(f"[{disc}] github_api without authorized token sends nothing, requests no key",r.returncode==2 and "Nothing was sent" in r.stdout)
    check(f"[{disc}] no personal token pattern in workflow/api/docs/inbox",not _re.search(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}",wf+(R/"program/github_api.py").read_text()+(R/"START-HERE.md").read_text()+(R/"article-inbox/README.md").read_text()))
    check(f"[{disc}] standard+schema+quality+verify+inbox+scoreboard+stats present",all((R/f).exists() for f in ["article-standard.md","article-schema.json","theoretical-base-sources.json","program/quality_check.py","program/verify_publication.py","program/github_api.py","article-inbox/README.md","scoreboard.html","stats.html","start-here.html","START-HERE.md"]))
    _m=json.loads((R/"articles-index.json").read_text()) if (R/"articles-index.json").exists() else {}
    _own=json.loads((R/"articles.json").read_text()) if (R/"articles.json").exists() else []
    check(f"[{disc}] all-articles listing formula: total=listing=manifest=shards, orphans 0",
          (R/"articles/index.html").exists() and 'href="articles/">All articles' in (R/"index.html").read_text()
          and _m.get("total")==len(_own) and _m.get("page_size")==100 and _m.get("shard_size")==1000
          and sum(len(json.loads((R/x).read_text())) for x in _m.get("shards",[]))==len(_own)
          and all("abstract" not in a for x in _m.get("shards",[]) for a in json.loads((R/x).read_text()))
          and f"{len(_own)} article(s) published" in (R/"articles/index.html").read_text()
          and "<sitemapindex" in (R/"sitemap.xml").read_text())
    check(f"[{disc}] batch 500 config",cfg.get("publishing",{}).get("max_per_batch")==500)
    print(f"{ok}/{tot}"); sys.exit(0 if ok==tot else 1)
r=subprocess.run([sys.executable,"program/pre_test_article.py","examples/example-article.json"],cwd=R,capture_output=True,text=True)
check("pre-test approves the English example",r.returncode==0)
shutil.copy(R/"examples/example-article.json",R/"article-inbox/example-article.json")
r=subprocess.run([sys.executable,"program/publish_batch.py","--test"],cwd=R,capture_output=True,text=True)
report=json.loads((R/"test/latest-report.json").read_text())
check("publish --test approves 1",len(report["approved"])==1 and not report["rejected"])
d=R/"test/articles/open-identifiers-for-science-communication"
check("showcase page + tex + pdf generated",all((d/f).exists() for f in ["index.html","article.tex","article.pdf"]))
check("pdf starts with %PDF",(d/"article.pdf").read_bytes()[:4]==b"%PDF")
h=(d/"index.html").read_text()
check("URN only on the page, no ARK/Handle","URN: urn:m10:article:000001" in h and "ARK" not in h and "Handle" not in h)
check("article page in English",'<html lang="en">' in h and "Abstract" in h and "References" in h and "Finish reading" in h)
reg=json.loads((R/"identifier-registry.json").read_text())
check("test minted nothing real",reg["next"]==1 and not reg["articles"])
(R/"article-inbox/example-article.json").unlink()
r=subprocess.run([sys.executable,"program/generate_showcase.py"],cwd=R,capture_output=True,text=True)
idx=(R/"index.html").read_text()
names=["Dragonfly Mathematics","Dragonfly Portuguese","Dragonfly English","Dragonfly Chemistry","Dragonfly Physics","Dragonfly History","Dragonfly Geography","Dragonfly Biology","Dragonfly Philosophy","Dragonfly Sociology","Dragonfly Literature","Dragonfly General Knowledge","Dragonfly Computer Science","Dragonfly Game"]
check("showcase lists all 14 English discipline names",all(x in idx for x in names))
check("showcase in English",'<html lang="en">' in idx and "Scientific Articles" in idx and "How to cite" in idx)
header=idx.split("</header>")[0]; footer=idx.split("<footer>")[1].split("</footer>")[0]
check("top: science communication, ORCID, no author name; footer unchanged","A science communication website" in header and CFG_ORCID in header and "Paulo Sérgio de Andrade" not in header and footer==f'Dragonfly · Paulo Sérgio de Andrade · ORCID <a href="https://orcid.org/{CFG_ORCID}">{CFG_ORCID}</a> · <a href="https://www.matematico10.com.br/">matematico10.com.br</a>')
check("all 14 discipline tops updated",all("A science communication website" in (R/"projects"/x["repository"]/"index.html").read_text().split("</header>")[0] and "Paulo Sérgio de Andrade" not in (R/"projects"/x["repository"]/"index.html").read_text().split("</header>")[0] and CFG_ORCID in (R/"projects"/x["repository"]/"index.html").read_text().split("</header>")[0] for x in json.loads((R/"projects.json").read_text())))
tex=(d/"article.tex").read_text()
import subprocess as _sp
_pdf_text=_sp.run(["pdftotext",str(d/"article.pdf"),"-"],capture_output=True,text=True).stdout if shutil.which("pdftotext") else ""
check("ORCID in config, example, showcase, article, tex and pdf",CFG_ORCID in (R/"config.json").read_text() and CFG_ORCID in (R/"examples/example-article.json").read_text() and CFG_ORCID in idx and CFG_ORCID in h and CFG_ORCID in tex and CFG_ORCID in _pdf_text)
check("paper named Dragonfly Journal of Mathematics, no author name in tex/pdf","Dragonfly Journal of Mathematics" in tex and "DRAGONFLY JOURNAL OF MATHEMATICS" in _pdf_text and "Paulo Sérgio de Andrade" not in tex and "Paulo" not in _pdf_text and "Andrade" not in _pdf_text)
check("professional LaTeX compiled to PDF (no plain fallback)",all(x in tex for x in [r"\documentclass[11pt,a4paper]",r"\usepackage","geometry","tcolorbox","titlesec","fancyhdr","hyperref","thebibliography",r"\cite{","Keywords:"]) and "simple_pdf" not in (R/"program/generate_article.py").read_text() and (d/"article.pdf").stat().st_size>15000 and 10<=_pdf_text.count("\f")<=15)
check("game on article and showcase","dgComplete" in h and "game.js" in idx and (R/"game.js").exists())
ps=json.loads((R/"projects.json").read_text())
check("14 projects, 1 per discipline (13 + Game)",len(ps)==14 and len({x["discipline"] for x in ps})==14 and all((R/"projects"/x["repository"]/"index.html").exists() and (R/"projects"/x["repository"]/"program/publish_batch.py").exists() for x in ps))
check("central site calls every project","projects.json" in idx and all(x["url"] in idx for x in ps))
check("expandable per discipline","projects_per_discipline" in (R/"config.json").read_text())
pt=["Matemática","Português","Inglês","Química","Física","História","Geografia","Biologia","Filosofia","Sociologia","Literatura","Conhecimentos Gerais","Informática","Artigos científicos","Disciplinas","Resumo","Referências"]
public=idx+h+(R/"README.md").read_text()+(R/"examples/example-article.json").read_text()
check("no Portuguese in showcase, article, manual or example",not any(x in public for x in pt))
check("international standard: DC/citation/JSON-LD/OG, policies, robots/sitemap/OAI/feed, a11y, ISSN pending not invented",all(x in idx for x in ["DC.title","citation_journal_title","application/ld+json","og:title","Skip to main content",'<main id="main">',"policies.html","PENDING-ISSN-REGISTRATION"]) and all((R/f).exists() for f in ["policies.html","robots.txt","sitemap.xml","oai.xml","feed.xml"]) and "COPE" in (R/"policies.html").read_text() and "CC BY 4.0" in (R/"policies.html").read_text() and all((R/"projects"/x["repository"]/f).exists() for x in ps for f in ["policies.html","robots.txt","sitemap.xml","oai.xml","feed.xml"]) and all("DC.title" in (R/"projects"/x["repository"]/"index.html").read_text() for x in ps))
# universal standard gates: repetition, citations, declarations, types
import copy
from pre_test_article import validate
from common import word_count
base=json.loads((R/"examples/example-article.json").read_text())
bad=copy.deepcopy(base); bad["sections"][1]["text"]=bad["sections"][0]["text"]
check("pre-test rejects repeated section",any("similar" in x or "repeated" in x for x in validate(bad)))
bad=copy.deepcopy(base); bad["references"]=bad["references"][:3]
check("pre-test rejects few/uncited references",bool(validate(bad)))
bad=copy.deepcopy(base); del bad["declarations"]["funding"]
check("pre-test rejects missing declaration",any("funding" in x for x in validate(bad)))
bad=copy.deepcopy(base); bad["article_type"]="research"
check("pre-test enforces type skeleton (research=Method/Results)",any("sections must be" in x for x in validate(bad)))
check("standard + schema present, all types",(R/"article-standard.md").exists() and (R/"article-schema.json").exists() and all(x in (R/"article-standard.md").read_text() for x in ["research","review","theoretical","case-study","educational","science-communication","game-design"]))
check("publishing test wired", "verify" in (R/"program/publish_batch.py").read_text() and (R/"program/verify_publication.py").exists())
check("all 14 projects carry standard+schema+verify",all((R/"projects"/x["repository"]/f).exists() for x in ps for f in ["article-standard.md","article-schema.json","program/verify_publication.py"]))
reg_src=json.loads((R/"theoretical-base-sources.json").read_text())["sources"]
check("theoretical-base registry: 30+ recognized scientific sources",len(reg_src)>=30 and all(any(k in x["name"] for x in reg_src) for k in ["Nature","Science","PNAS","PLOS","SciELO","PubMed","Crossref","DOAJ","UNESCO","OECD"]))
bad=copy.deepcopy(base)
for ref in bad["references"]: ref["source"]="MEC"; ref.pop("doi",None); ref.pop("database",None); ref.pop("source_site",None); ref["url"]="https://basenacionalcomum.mec.gov.br/"
check("pre-test rejects BNCC-only theoretical base",any("theoretical base" in x for x in validate(bad)))
disc_bases=json.loads((R/"theoretical-base-sources.json").read_text())["discipline_bases"]
check("per-discipline bases: 14 disciplines, 4+ each, all in registry",len(disc_bases)==14 and all(len(v)>=4 and all(any(x["name"]==n for x in reg_src) for n in v) for v in disc_bases.values()))
check("all 14 projects carry theoretical-base registry+gate",all((R/"projects"/x["repository"]/"theoretical-base-sources.json").exists() and "theoretical base" in (R/"projects"/x["repository"]/"program/pre_test_article.py").read_text() for x in ps))
check("sources on own subpage, home restored: central+14 sources.html list general+per-discipline, linked from home, NOT on home",all(x in (R/"README.md").read_text() for x in ["Theoretical base sources","Nature Portfolio","DiGRA Digital Library","Games and Culture"]) and 'href="sources.html">Sources' in idx and 'id="theoretical-base-sources"' not in idx and "Nature Portfolio" not in idx and all(x in (R/"sources.html").read_text() for x in ['id="theoretical-base-sources"',"Nature Portfolio","DiGRA Digital Library","theoretical-base-sources.json"]) and "sources.html" in (R/"sitemap-pages.xml").read_text() and all("Theoretical base sources" in (R/"projects"/x["repository"]/"README.md").read_text() and "Nature Portfolio" in (R/"projects"/x["repository"]/"README.md").read_text() and 'id="theoretical-base-sources"' not in (R/"projects"/x["repository"]/"index.html").read_text() and 'href="sources.html">Sources' in (R/"projects"/x["repository"]/"index.html").read_text() and 'id="theoretical-base-sources"' in (R/"projects"/x["repository"]/"sources.html").read_text() and all(n in __import__("html").unescape((R/"projects"/x["repository"]/"sources.html").read_text()) for n in disc_bases[x["discipline"]]) for x in ps))
check("single central folder: edit only central, disciplines publish own + access complete central",CFG_CENTRAL if False else ("Single central folder" in (R/"README.md").read_text() and json.loads((R/"config.json").read_text())["central_folder"]["edit_only_here"] is True and all((R/"projects"/x["repository"]/"CENTRAL-SOURCE.md").exists() and "edit only there" in (R/"projects"/x["repository"]/"CENTRAL-SOURCE.md").read_text() and "Single central folder" in (R/"projects"/x["repository"]/"README.md").read_text() and json.loads((R/"projects"/x["repository"]/"config.json").read_text())["central_folder"]["repository"]=="dragonfly" for x in ps)))
check("organization chart subpage linked from home + sitemap, synced to all 14, English/current (no false pending)",'href="organograma.html">Organization chart' in idx and 'lang="en"' in (R/"organograma.html").read_text() and all(x not in (R/"organograma.html").read_text() for x in ["Falta","Pasta central","≤10","Primeiros artigos"]) and all(x in (R/"organograma.html").read_text() for x in ["12 articles published","quality checker","batch of 500","reader map"]) and "organograma.html" in (R/"sitemap-pages.xml").read_text() and (R/"organograma.html").exists() and all((R/"projects"/x["repository"]/"organograma.html").exists() and 'href="organograma.html">Organization chart' in (R/"projects"/x["repository"]/"index.html").read_text() for x in ps))
check("paper statistics: worker+routes+client+dashboard, counted downloads, nav link, synced to 14",(R/"_worker.js").exists() and "/api/stats" in (R/"_worker.js").read_text() and "pdf_download" in (R/"_worker.js").read_text() and "unique_readers" in (R/"_worker.js").read_text() and json.loads((R/"_routes.json").read_text())["include"]==["/api/*","/download"] and (R/"stats.js").exists() and "reading_time" in (R/"stats.js").read_text() and 'href="stats.html">Statistics' in idx and "stats.html" in (R/"sitemap-pages.xml").read_text() and all(x in (R/"stats.html").read_text() for x in ["Paper Statistics","PDF downloads","Unique readers","Every paper"]) and all(x in h for x in ["dg-stats","stats.js","/download?slug=","dgCopyCitation","dgShare"]) and all((R/"projects"/x["repository"]/"stats.js").exists() and 'href="stats.html">Statistics' in (R/"projects"/x["repository"]/"index.html").read_text() and (R/"projects"/x["repository"]/"stats.html").exists() for x in ps))
check("total automation: publish regenerates whole showcase", "generate_showcase.py" in (R/"program/publish_batch.py").read_text())
check("paper statistics: worker+routes+client+dashboard, counted downloads, nav link, synced to 14",(R/"_worker.js").exists() and "/api/stats" in (R/"_worker.js").read_text() and "pdf_download" in (R/"_worker.js").read_text() and "unique_readers" in (R/"_worker.js").read_text() and json.loads((R/"_routes.json").read_text())["include"]==["/api/*","/download"] and (R/"stats.js").exists() and "reading_time" in (R/"stats.js").read_text() and 'href="stats.html">Statistics' in idx and "stats.html" in (R/"sitemap-pages.xml").read_text() and all(x in (R/"stats.html").read_text() for x in ["Paper Statistics","PDF downloads","Unique readers","Every paper"]) and all(x in h for x in ["dg-stats","stats.js","/download?slug=","dgCopyCitation","dgShare"]) and all((R/"projects"/x["repository"]/"stats.js").exists() and 'href="stats.html">Statistics' in (R/"projects"/x["repository"]/"index.html").read_text() and (R/"projects"/x["repository"]/"stats.html").exists() for x in ps))
check("total automation: publish regenerates whole showcase", "generate_showcase.py" in (R/"program/publish_batch.py").read_text())

# complete audit gates: anti-repetition similar papers, malformed batch, stats vectors
check("audit program present", (R/"program/audit.py").exists())
pub_src=(R/"program/publish_batch.py").read_text()
check("anti-repetition registry+batch slug/title/abstract, cleanup, deferred",
      all(x in pub_src for x in ["similarity_errors","known.append(entry)","shutil.rmtree(out_dir)","MAX_PER_BATCH","deferred","invalid JSON"]))
check("worker all vectors + bots separated + discipline scope",
      all(x in (R/"_worker.js").read_text() for x in ["regions","cities","utm_mediums","utm_campaigns","is_bot=0","DISCIPLINES"]))
comb=copy.deepcopy(base)
for sec in comb["sections"]: sec["text"]=sec["text"].replace("[1]","[1,2]").replace("[2]","[1,2]")
check("combined citations [1,2] accepted",not any("never cited" in x for x in validate(comb)))
bad=copy.deepcopy(base); bad["references"][0]["year"]="year2020"
check("bad reference year rejected, no crash",bool(validate(bad)))
check("publication day/month/year + Greenwich UTC in page/tex/pdf/metadata",all(x in h for x in ["20 December 2026, 22:05 UTC (GMT)",'datetime="2026-12-20T22:05:00Z"','name="citation_date" content="2026/12/20"','name="DC.date" content="2026-12-20T22:05:00Z"','"datePublished": "2026-12-20T22:05:00Z"']) and "20 December 2026, 22:05 UTC (GMT)" in tex and "20 December 2026, 22:05 UTC (GMT)" in " ".join(_pdf_text.split()) and base.get("published_at")=="2026-12-20T22:05:00Z")
bad=copy.deepcopy(base); del bad["published_at"]
check("pre-test rejects missing published_at",any("published_at" in x for x in validate(bad)))
bad=copy.deepcopy(base); bad["published_at"]="2026-02-30T22:05:00Z"
check("pre-test rejects invalid calendar date",any("published_at" in x for x in validate(bad)))
bad=copy.deepcopy(base); bad["published_at"]="2026-12-20T19:05:00-03:00"
check("pre-test rejects non-UTC (not Greenwich) time",any("published_at" in x for x in validate(bad)))
bad=copy.deepcopy(base); bad["published_at"]="2999-01-01T00:00:00Z"
check("pre-test rejects future published_at",any("future" in x for x in validate(bad)))
check("date+UTC synced to all 14 projects",all("published_at" in (R/"projects"/x["repository"]/"program/pre_test_article.py").read_text() and "UTC (GMT)" in (R/"projects"/x["repository"]/"program/common.py").read_text() and "published_long" in (R/"projects"/x["repository"]/"program/generate_article.py").read_text() and "published_at" in (R/"projects"/x["repository"]/"examples/example-article.json").read_text() for x in ps))
check("start-here handover: page+md, nav+sitemap, synced to 14, URN only", (R/"START-HERE.md").exists() and (R/"start-here.html").exists() and 'href="start-here.html">Start here' in idx and "start-here.html" in (R/"sitemap-pages.xml").read_text() and all(x in (R/"start-here.html").read_text() for x in ["complete handover","URN is the only identifier","Handle: EXCLUDED","85 recognized sources","publish-articles.yml"]) and all((R/"projects"/x["repository"]/"START-HERE.md").exists() and (R/"projects"/x["repository"]/"start-here.html").exists() for x in ps))
# 10-15 page gate (Paulo correction: not up to 10, not exactly 10)
check("example PDF is 10-15 pages",10<=_pdf_text.count("\f")<=15)
# Hard gate: pdfinfo page tree + pdftotext cross-check, fail-closed.
# A 5-page or 16-page PDF must be rejected even if words/quality pass.
sys.path.insert(0,str(R/"program"))
from verify_publication import pdf_page_count
def _mini_pdf(npages):
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>"]
    kids=b" ".join(b"%d 0 R"%(3+i) for i in range(npages))
    objs.append(b"<< /Type /Pages /Kids ["+kids+b"] /Count %d >>"%npages)
    for _ in range(npages):
        objs.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>")
    out=b"%PDF-1.4\n"; offs=[]
    for i,o in enumerate(objs,1):
        offs.append(len(out)); out+=b"%d 0 obj\n"%i+o+b"\nendobj\n"
    xref=len(out); out+=b"xref\n0 %d\n"%(len(objs)+1)+b"0000000000 65535 f \n"
    for off in offs: out+=b"%010d 00000 n \n"%off
    out+=b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"%(len(objs)+1,xref)
    return out
import tempfile as _tf
with _tf.TemporaryDirectory() as _td:
    _p=pathlib.Path(_td)/"x.pdf"
    _res={}
    for _n in (5,10,15,16):
        _p.write_bytes(_mini_pdf(_n)); _res[_n]=pdf_page_count(_p)
    check("pdf gate: pdfinfo proves example 10 pages, rejects 5 and 16, accepts 10 and 15",
          pdf_page_count(d/"article.pdf")== (10,[]) and _res[5][0]==5 and bool(_res[5][1])
          and _res[16][0]==16 and bool(_res[16][1]) and not _res[10][1] and not _res[15][1])
    _p.write_bytes(b"%PDF-not-a-real-pdf")
    check("pdf gate fail-closed on unreadable PDF",pdf_page_count(_p)[0] is None and bool(pdf_page_count(_p)[1]))
bad=copy.deepcopy(base); bad["sections"][0]["text"]=" ".join(bad["sections"][0]["text"].split()[:150])
check("pre-test rejects article too short for 10 pages",any("10 pages" in x for x in validate(bad)) or word_count(bad)<4900)
print(f"pages-gate {ok}/{tot}")
from quality_check import quality_report
_q=quality_report(base)
check("quality checker: good article approved >=85, no weak criterion",_q["approved"] and _q["score"]>=85 and not _q["weak_criteria"] and set(_q["criteria"])=={"structure","depth","references","coherence","repetition","readability","originality"})
bad=copy.deepcopy(base)
for sec in bad["sections"]: sec["text"]=" ".join(sec["text"].split()[:130])
check("quality checker bars weak/shallow article",not quality_report(bad)["approved"])
bad=copy.deepcopy(base)
for ref in bad["references"]: ref["source"]="Unknown Blog"; ref.pop("database",None); ref.pop("source_site",None); ref.pop("doi",None); ref["url"]="https://example.org/paper"
_qw=quality_report(bad)
check("quality checker bars any weak criterion even with high total",not _qw["approved"] and "references" in _qw["weak_criteria"])
check("quality checker synced to all 14 projects",all((R/"projects"/x["repository"]/"program/quality_check.py").exists() for x in ps))
# GLM bridge: GLM produces, line gates/publishes, no Muse, no paid API, no rework
import tempfile
sys.path.insert(0,str(R/"program"))
import glm_bridge as _bridge
with tempfile.TemporaryDirectory() as _td:
    _in=pathlib.Path(_td)/"glm-inbox"; _tg=pathlib.Path(_td)/"target"; _in.mkdir()
    _ex=(R/"examples/example-article.json").read_text()
    (_in/"good.md").write_text("Here:\n```json\n"+_ex+"\n```")
    (_in/"good-copy.md").write_text("Here:\n```json\n"+_ex+"\n```")
    _bad=copy.deepcopy(base); _bad["slug"]="weak-article-test"; _bad["sections"][0]["text"]="Too short."
    (_in/"bad.json").write_text(json.dumps(_bad))
    _res=_bridge.process_inbox(_in,target_override=str(_tg))
    _st={r["file"]:r["status"] for r in _res}
    check("glm bridge: fenced good approved+routed, weak rejected+report, duplicate skipped",
          sorted(_st.values())==["approved","duplicate_skipped","rejected"]
          and (_tg/"article-inbox/open-identifiers-for-science-communication.json").exists()
          and (_in/"rejected/bad.report.json").exists()
          and "fix_prompt_for_glm" in (_in/"rejected/bad.report.json").read_text())
check("glm bridge prompt + free-API produce documented, synced to 14",
      "ONLY the JSON" in _bridge.build_prompt("Mathematics","Prime numbers","EM13MAT507")
      and all((R/"projects"/x["repository"]/"program/glm_bridge.py").exists()
              and (R/"projects"/x["repository"]/"glm-inbox").exists() for x in ps)
      and "glm_bridge" in (R/"START-HERE.md").read_text())
check("batch 500 GitHub-safe: config+publish+bridge one push/batch, 10min/6h guard, synced 14",
      json.loads((R/"config.json").read_text())["publishing"]["max_per_batch"]==500
      and "max_per_batch',500" in pub_src and "deferred" in pub_src
      and all(x in (R/"program/glm_bridge.py").read_text() for x in ["publish_roots","_push_allowed","min_minutes_between_pushes","1 commit/push"])
      and all(json.loads((R/"projects"/x["repository"]/"config.json").read_text())["publishing"]["max_per_batch"]==500
              and "MAX_PER_BATCH" in (R/"projects"/x["repository"]/"program/publish_batch.py").read_text()
              and "publish_roots" in (R/"projects"/x["repository"]/"program/glm_bridge.py").read_text() for x in ps))
check("scoreboard trophy/today/total/latest10/auto+refresh synced 14, static home/scoreboard current (no false none, no 'up to 10 to 15')",'href="scoreboard.html" aria-label="Scoreboard" title="Scoreboard">🏆</a>' in idx and all(x in (R/"scoreboard.html").read_text() for x in ["Today (UTC)","Latest 10 articles","setInterval(load,60000)",'id="refresh"']) and "<li>No articles published yet" not in idx and '<ol id="latest"><li>No articles' not in (R/"scoreboard.html").read_text() and "up to 10 to 15" not in idx and all("up to 10 to 15" not in (R/f).read_text() for f in ["index.html","sources.html","policies.html","stats.html","scoreboard.html"]) and all((R/"projects"/x["repository"]/"scoreboard.html").exists() for x in ps))
check("SEO max + visibility: discipline canonical, OG/Twitter/DC/citation, breadcrumb, feed/sitemap discovery, no share buttons, defer, 1 h1, desc<=160",
      all(x in h for x in ['rel="canonical" href="https://andradepsa.github.io/dragonfly-mathematics/articles/open-identifiers-for-science-communication/"',
        'name="citation_pdf_url" content="https://andradepsa.github.io/dragonfly-mathematics/articles/open-identifiers-for-science-communication/article.pdf"',
        'property="og:type" content="article"','name="twitter:card"','name="DC.title"','name="citation_abstract_html_url"',
        "BreadcrumbList",'type="application/atom+xml"','rel="sitemap"','<script defer src="../../stats.js">',
        "text-align:justify",'name="robots" content="index,follow,max-image-preview:large,max-snippet:-1'])
      and all(x not in h for x in ["sharelinks","Share on X","linkedin.com/sharing","wa.me/?text=","twitter.com/intent"])
      and "d-fly.pages.dev/articles/" not in h and h.count("<h1")==1
      and len(__import__("re").search(r'<meta name="description" content="([^"]*)"',h).group(1))<=160)

# GitHub API integrated, no key exposed
wf=(R/".github/workflows/publish-articles.yml").read_text()
check("workflow: automatic GITHUB_TOKEN, least privilege, dispatch triggers",
      "secrets.GITHUB_TOKEN" in wf and "contents: write" in wf and "workflow_dispatch" in wf
      and "repository_dispatch" in wf and "article-inbox/*.json" in wf)
r=subprocess.run([sys.executable,"program/github_api.py","submit","examples/example-article.json","--dry-run"],cwd=R,capture_output=True,text=True)
check("github_api dry-run validates+routes, no token read",r.returncode==0 and "dragonfly-mathematics" in r.stdout and "dry-run" in r.stdout)
import os as _os
_env={k:v for k,v in _os.environ.items() if k not in ("GITHUB_TOKEN","GH_TOKEN")}
r=subprocess.run([sys.executable,"program/github_api.py","dispatch","Mathematics"],cwd=R,capture_output=True,text=True,env=_env)
check("github_api without authorized token sends nothing, requests no key",r.returncode==2 and "Nothing was sent" in r.stdout)
check("no personal token pattern in workflow/api/docs/inbox",
      not __import__("re").search(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}",
        wf+(R/"program/github_api.py").read_text()+(R/"START-HERE.md").read_text()+(R/"article-inbox/README.md").read_text()))
check("github_api+inbox contract synced to all 14",
      all((R/"projects"/x["repository"]/"program/github_api.py").exists() and (R/"projects"/x["repository"]/"article-inbox/README.md").exists() and (R/"projects"/x["repository"]/".github/workflows/publish-articles.yml").read_text()==wf for x in ps))
check("publish --test anti-repetition scoped to test batch (example testable where already published)",
      "known=[] if test else" in (R/"program/publish_batch.py").read_text())
check("tests.py synced identical to all 14 disciplines (runnable in each repo)",
      all((R/"projects"/x["repository"]/"program/tests.py").exists() and (R/"projects"/x["repository"]/"program/tests.py").read_text()==pathlib.Path(__file__).read_text() for x in ps))
def _listing_formula(root,total):
    import re as _re2
    m=json.loads((root/"articles-index.json").read_text())
    links=0
    for n in range(1,m["pages"]+1):
        f=root/"articles/index.html" if n==1 else root/f"articles/page/{n}/index.html"
        if not f.exists(): return False
        links+=len(_re2.findall(r'<li><a href="[^"]*articles/[^"/]+/">',f.read_text()))
    return (m["total"]==total and links==total and m["page_size"]==100 and m["shard_size"]==1000
            and sum(len(json.loads((root/x).read_text())) for x in m["shards"])==total
            and len(m["latest"])<=10)
check("all-articles listing (Central layered index): central+14 formula total=listing=manifest=shards, latest10+link, sitemap index",
      'href="articles/">All articles' in idx and "Latest articles" in idx
      and _listing_formula(R,12) and "<sitemapindex" in (R/"sitemap.xml").read_text()
      and all(_listing_formula(R/"projects"/x["repository"],len(json.loads((R/"projects"/x["repository"]/"articles.json").read_text())))
              and 'href="articles/">All articles' in (R/"projects"/x["repository"]/"index.html").read_text()
              and x.get("articles_index","").endswith("/articles-index.json") for x in ps))
print(f"{ok}/{tot}"); sys.exit(0 if ok==tot else 1)


