#!/usr/bin/env python3
"""Dragonfly automatic publishing (same inbox pattern as the question pages).
Reads article-inbox/*.json -> pre-test -> anti-repetition (registry AND the
same batch: duplicate slug, similar title, similar abstract - the same paper
with a different name does not pass) -> mints ARK/Handle/URN (append-only
registry, numbers are never reused) -> standard showcase page + professional
LaTeX + PDF compiled from it -> publishing test -> index + sitemap + feed +
OAI + statistics page + report. English only. Maximum 5 articles per batch;
extras stay in the inbox for the next window (deferred, never lost).
A rejected article leaves nothing behind: its generated folder is removed,
so a failed paper is never half-published. A malformed JSON rejects only
itself, never the whole batch.
Usage: python3 program/publish_batch.py [--test]  (--test writes to test/, mints nothing real)"""
import json,sys,shutil,pathlib,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from common import R,CFG,norm
from pre_test_article import validate,fingerprint,sim
from verify_publication import verify
from generate_article import generate
MAX_PER_BATCH=5
def similarity_errors(a,known):
    """known: list of dicts with slug/title/abstract_fingerprint."""
    errors=[]; toks=set(norm(a.get("title",""))); fp=set(fingerprint(a))
    for info in known:
        if a.get("slug")==info.get("slug"):
            errors.append(f"duplicate slug (already published or in this batch): {info.get('slug')}")
        t2=set(norm(info.get("title","")))
        if toks and t2 and (len(toks&t2)/max(1,min(len(toks),len(t2)))>=0.5 or len(toks&t2)/max(1,len(toks|t2))>=0.5):
            errors.append(f"title too similar to {info.get('slug')} (repeated/similar paper)")
        if fp and sim(fp,set(info.get("abstract_fingerprint",[])))>=0.5:
            errors.append(f"abstract too similar to {info.get('slug')} (repeated/similar paper)")
    return errors
def main():
    test="--test" in sys.argv
    base=R/"test" if test else R
    reg_path=R/"identifier-registry.json"
    reg=json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else {"next":1,"articles":{}}
    inbox=sorted((R/"article-inbox").glob("*.json"))
    deferred=[f.name for f in inbox[MAX_PER_BATCH:]]
    inbox=inbox[:MAX_PER_BATCH]
    approved=[]; rejected=[]
    known=list(reg["articles"].values())
    for f in inbox:
        try:
            a=json.load(open(f,encoding="utf-8"))
        except Exception as ex:
            rejected.append({"file":f.name,"reasons":["invalid JSON: "+str(ex)[:200]]}); continue
        try:
            errors=validate(a)
        except Exception as ex:
            errors=["pre-test error: "+str(ex)[:200]]
        if isinstance(a,dict):
            errors+=similarity_errors(a,known)
            for fig in a.get("figures",[]) if isinstance(a.get("figures",[]),list) else []:
                if isinstance(fig,dict) and fig.get("file") and not (R/"article-inbox"/fig["file"]).exists() \
                   and not (base/"articles"/a.get("slug","")/fig["file"]).exists():
                    errors.append(f"figure file missing in article-inbox: {fig['file']}")
        if errors: rejected.append({"file":f.name,"reasons":errors}); continue
        n=reg["next"]+(len(approved) if test else 0); cd=CFG.get("discipline_code","a"); code=f"m10{cd}{n:06d}"
        ids={"ark":f"ark:/{CFG['identifiers']['ark_naan']}/{code}",
             "handle":f"{CFG['identifiers']['handle_prefix']}/{code}",
             "urn":f"urn:{CFG['identifiers']['urn_namespace']}:article:{cd if cd!='a' else ''}{n:06d}"}
        out_dir=base/"articles"/a["slug"]
        pre_existing=out_dir.exists() and a["slug"] in reg["articles"]
        try:
            out_dir.mkdir(parents=True,exist_ok=True)
            for fig in a.get("figures",[]) if isinstance(a.get("figures",[]),list) else []:
                if isinstance(fig,dict) and fig.get("file") and (R/"article-inbox"/fig["file"]).exists():
                    shutil.copy(R/"article-inbox"/fig["file"],out_dir/fig["file"])
            generate(a,ids,base=base)
            errors=verify(a,ids,base)
        except Exception as ex:
            errors=["generation/LaTeX compilation: "+str(ex)[:500]]
        if errors:
            if not pre_existing and out_dir.exists():
                shutil.rmtree(out_dir)  # rejected paper leaves nothing published
            rejected.append({"file":f.name,"reasons":errors}); continue
        entry={"slug":a["slug"],"title":a["title"],"discipline":a["discipline"],"bncc":a.get("bncc",""),
               "article_type":a.get("article_type",""),"author":a["author"],"orcid":a["orcid"],
               "abstract_fingerprint":fingerprint(a),**ids}
        approved.append({k:v for k,v in entry.items() if k!="abstract_fingerprint"})
        known.append(entry)  # anti-repetition also inside this batch
        if not test:
            reg["articles"][a["slug"]]=entry; reg["next"]=n+1
            (R/"article-inbox/processed").mkdir(parents=True,exist_ok=True)
            shutil.move(str(f),R/"article-inbox/processed"/f.name)
    if not test:
        reg_path.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding="utf-8")
        (R/"articles.json").write_text(json.dumps(
            [{k:v for k,v in x.items() if k!="abstract_fingerprint"} for x in reg["articles"].values()],
            ensure_ascii=False,indent=2),encoding="utf-8")
        # Total automation: one approved JSON updates the whole site by
        # itself (home, articles list, sitemap, feed, OAI, statistics page).
        subprocess.run([sys.executable,"program/generate_showcase.py"],cwd=R,check=True,capture_output=True,text=True)
    report={"approved":approved,"rejected":rejected,"deferred":deferred,"test":test}
    (base/"latest-report.json").parent.mkdir(parents=True,exist_ok=True)
    (base/"latest-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
