import json,pathlib,re,unicodedata
R=pathlib.Path(__file__).resolve().parent.parent
CFG=json.loads((R/"config.json").read_text(encoding="utf-8"))
def norm(s):
    s=unicodedata.normalize("NFKD",str(s).lower()); s="".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]"," ",s).split()
def word_count(a):
    t=a.get("abstract","")+" "+" ".join(s.get("title","")+" "+s.get("text","") for s in a.get("sections",[]))
    return len(t.split())
