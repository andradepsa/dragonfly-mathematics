#!/usr/bin/env python3
"""Generate the article showcase page (HTML) + professional LaTeX + PDF
compiled from that LaTeX, with URN. English only.

The PDF is ALWAYS compiled from article.tex (Tectonic/XeLaTeX/LuaLaTeX/
pdfLaTeX). There is no plain-text fallback: if no LaTeX compiler is found,
generation fails loudly instead of shipping an unformatted PDF.
Masthead rule (Paulo): the paper is named "Dragonfly Journal of
<Discipline>" in English and carries NO author name anywhere in the
PDF (masthead, title block, footer, citation, declarations, metadata);
only the ORCID identifies the author in the paper.
"""
import html,pathlib,json,os,re,shutil,subprocess,urllib.parse
from verify_publication import ref_text
from common import R,CFG,published_iso,published_long,published_citation_date
def esc(s): return html.escape(str(s))
def article_base(a):
    """Canonical base of the discipline site that actually hosts the article.
    Central config points at d-fly.pages.dev (showcase); an article lives on
    its discipline repository site, so canonical/citation/OG URLs must use
    that base even when generated from the central folder (SEO-max gate)."""
    if CFG.get("discipline")==a.get("discipline") and CFG.get("site_base"):
        return CFG["site_base"].rstrip("/")
    for proj in CFG.get("projects",[]) or []:
        if proj.get("discipline")==a.get("discipline") and proj.get("url"):
            return proj["url"].rstrip("/")
    return CFG["site_base"].rstrip("/")
def meta_description(a, limit=160):
    t=" ".join(str(a.get("abstract","")).split())
    if len(t)<=limit: return t
    cut=t[:limit-1].rsplit(" ",1)[0].rstrip(",;:.")
    return cut+"\u2026"
def _min_css(css):
    css=re.sub(r"/\*.*?\*/","",css,flags=re.S)
    css=re.sub(r"\s+"," ",css)
    css=re.sub(r"\s*([{}:;,>])\s*",r"\1",css)
    css=css.replace(";}", "}").strip()
    return css
def _ref_html(r):
    t=esc(ref_text(r))
    t=re.sub(r"(https://doi\.org/[^\s&lt;]+)",
             r'<a href="\1" rel="noopener">\1</a>',t)
    t=re.sub(r'(?<!href=")(https://(?!doi\.org/)[^\s&lt;]+)',
             r'<a href="\1" rel="noopener">\1</a>',t)
    return t
def tex_esc(s):
    s=str(s)
    s=s.replace("\\","\x00").replace("&",r"\&").replace("%",r"\%").replace("$",r"\$")
    s=s.replace("#",r"\#").replace("_",r"\_").replace("{",r"\{").replace("}",r"\}")
    s=s.replace("~",r"\textasciitilde{}").replace("^",r"\textasciicircum{}")
    s=s.replace("\x00",r"\textbackslash{}")
    s=s.replace("\u201c","``").replace("\u201d","''").replace("\u2018","`").replace("\u2019","'")
    s=s.replace("\u2014","---").replace("\u2013","--").replace("\u2026",r"\dots{}")
    return s
def tex_body(s):
    """Escape text, split paragraphs, turn [n] / [n,m] citations into \\cite."""
    out=[]
    for para in re.split(r"\n\s*\n",str(s).strip()):
        t=tex_esc(" ".join(para.split()))
        t=re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]",
                 lambda m:r"\cite{"+",".join("ref"+x.strip() for x in m.group(1).split(","))+"}",t)
        out.append(t)
    return "\n\n".join(out)
def find_latex():
    env=os.environ.get("DRAGONFLY_LATEX")
    cands=[env] if env else []
    cands+=[shutil.which(x) for x in ("xelatex","lualatex","pdflatex","tectonic")]
    for root in (pathlib.Path.home()/"workspace/tools",R/"tools",R.parent/"tools",R.parent.parent/"tools"):
        cands+=[str(x) for x in sorted(root.glob(".TinyTeX/bin/*/xelatex"))]
        cands+=[str(root/"tectonic")]
    for c in cands:
        if c and pathlib.Path(c).exists() and os.access(c,os.X_OK): return c
    return None
def compile_pdf(d):
    exe=find_latex()
    if not exe:
        raise RuntimeError("no LaTeX compiler found (tectonic/xelatex/lualatex/pdflatex); "
            "install Tectonic or TeX Live, or set DRAGONFLY_LATEX - refusing to ship an unformatted PDF")
    name=pathlib.Path(exe).name
    if name=="tectonic":
        cmd=[exe,"--keep-logs","--outdir",str(d),str(d/"article.tex")]
        runs=[cmd]
    else:
        cmd=[exe,"-interaction=nonstopmode","-halt-on-error","-output-directory",str(d),str(d/"article.tex")]
        runs=[cmd,cmd]  # second pass: citations, bookmarks, page numbers
    log=""
    for cmd in runs:
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=600)
        log=(r.stdout or "")+(r.stderr or "")
        if r.returncode!=0:
            tail="\n".join(log.splitlines()[-40:])
            raise RuntimeError(f"LaTeX compilation failed with {name}:\n{tail}")
    pdf=d/"article.pdf"
    if not pdf.exists() or pdf.stat().st_size<5000 or not pdf.read_bytes()[:4]==b"%PDF":
        raise RuntimeError("LaTeX ran but article.pdf is missing or invalid")
    for ext in ("aux","log","out","toc","bbl","blg","fls","fdb_latexmk","synctex.gz"):
        f=d/f"article.{ext}"
        if f.exists(): f.unlink()
    return pdf
def build_tex(a,ids):
    journal=f"Dragonfly Journal of {a['discipline']}"
    atype=str(a.get("article_type","")).replace("-"," ").title()
    classif=", ".join(a.get("classification",[]))
    meta=[]
    if a.get("bncc"): meta.append(f"BNCC {a['bncc']}")
    if classif: meta.append(classif)
    decl_order=["ethics","funding","conflict_of_interest","data_availability","author_contributions","license"]
    decl=a.get("declarations",{})
    decl_tex="\n".join(r"\paragraph{%s} %s"%({"ethics":"Ethics","funding":"Funding","conflict_of_interest":"Conflict of Interest","data_availability":"Data Availability","author_contributions":"Author Contributions","license":"License"}[k],tex_body(str(decl[k]).replace(a["author"],"The author")))
                       for k in decl_order if decl.get(k))
    secs="\n\n".join(r"\section{%s}"%tex_esc(s["title"])+"\n"+tex_body(s["text"]) for s in a["sections"])
    refs=[]
    for i,r in enumerate(a["references"],1):
        if isinstance(r,dict):
            t=r"%s (%s). %s. \textit{%s}."%(tex_esc(r.get("authors","")),tex_esc(r.get("year","")),
                                             tex_esc(r.get("title","")),tex_esc(r.get("source","")))
            if r.get("doi"): t+=r" \href{https://doi.org/%s}{https://doi.org/%s}"%(r["doi"],tex_esc(r["doi"]))
            elif r.get("url"): t+=r" \url{%s}"%r["url"]
        else:
            t=tex_esc(ref_text(r))
        refs.append(r"\bibitem{ref%d} %s"%(i,t))
    floats=""
    for f in a.get("figures",[]):
        if f.get("file"):
            floats+=r"\begin{figure}[htbp]\centering\includegraphics[width=0.85\linewidth]{%s}\caption{%s Source: %s}\end{figure}"%(
                f["file"],tex_esc(f["caption"]),tex_esc(f["source"]))+"\n"
    for t in a.get("tables",[]):
        if t.get("rows"):
            ncol=max(len(row) for row in t["rows"])
            rows=r" \\ ".join(" & ".join(tex_esc(c) for c in list(row)+[""]*(ncol-len(row))) for row in t["rows"])
            floats+=r"\begin{table}[htbp]\centering\caption{%s Source: %s}\begin{tabular}{%s}\toprule %s \\ \bottomrule\end{tabular}\end{table}"%(
                tex_esc(t["caption"]),tex_esc(t["source"]),"l"*ncol,rows)+"\n"
    for eq in a.get("equations",[]):
        floats+=r"\begin{equation}%s\end{equation}"%eq+"\n"
    cite=f"{a['title']}. {journal}. Published {published_long(a)}."
    tex=r"""% Dragonfly article - professional LaTeX, compiled to article.pdf.
% Journal: __JOURNAL__ (no author name in the paper; ORCID only).
% URN: __URN__
% Published: __PUBLISHED_LONG__ (__PUBLISHED_ISO__)
% ORCID: __ORCID_URL__
\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[english]{babel}
\usepackage{iftex}
\ifPDFTeX
  \usepackage{mathptmx}\usepackage[scaled=0.92]{helvet}\usepackage{courier}
\else
  \usepackage{fontspec}
  \setmainfont{texgyretermes}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
  \setsansfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
  \setmonofont{texgyrecursor}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic,Scale=0.88]
\fi
\usepackage[a4paper,top=22mm,bottom=24mm,left=24mm,right=24mm,headheight=14pt]{geometry}
\usepackage{microtype}
\usepackage{setspace}\setstretch{1.08}
\usepackage{parskip}\setlength{\parskip}{0.45em}\setlength{\parindent}{0pt}
\usepackage[table]{xcolor}
\definecolor{dgnavy}{HTML}{14213D}
\definecolor{dggold}{HTML}{B7791F}
\definecolor{dggray}{HTML}{5A6472}
\definecolor{dglight}{HTML}{F2F0E9}
\usepackage{titlesec}
\titleformat{\section}{\normalfont\large\bfseries\color{dgnavy}}{\thesection}{0.7em}{}
\titlespacing*{\section}{0pt}{1.5em}{0.55em}
\titleformat{\paragraph}[runin]{\normalfont\normalsize\bfseries\color{dgnavy}}{}{0pt}{}
\titlespacing*{\paragraph}{0pt}{0.7em}{0.6em}
\usepackage{fancyhdr}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\sffamily\color{dggray}__JOURNAL_UPPER__}
\fancyhead[R]{\small\sffamily\color{dggray}__ATYPE__}
\fancyfoot[L]{\footnotesize\color{dggray}__JOURNAL__ \textperiodcentered{} ORCID __ORCID__}
\fancyfoot[R]{\footnotesize\color{dggray}\thepage}
\renewcommand{\headrulewidth}{0.6pt}\renewcommand{\footrulewidth}{0pt}
\fancypagestyle{firstpage}{\fancyhf{}
  \fancyfoot[L]{\footnotesize\color{dggray}__JOURNAL__ \textperiodcentered{} ORCID __ORCID__ \textperiodcentered{} CC BY 4.0}
  \fancyfoot[R]{\footnotesize\color{dggray}\thepage}
  \renewcommand{\headrulewidth}{0pt}}
\usepackage{graphicx}\usepackage{booktabs}\usepackage{caption}
\captionsetup{font=small,labelfont={bf,color=dgnavy},margin=6pt}
\usepackage{tcolorbox}
\usepackage{enumitem}
\usepackage{url}\usepackage{xurl}
\usepackage[colorlinks=true,linkcolor=dgnavy,citecolor=dgnavy,urlcolor=dggold,
  pdftitle={__TITLE_PLAIN__},pdfauthor={__JOURNAL__},
  pdfsubject={__JOURNAL__},pdfkeywords={__KEYWORDS_PLAIN__}]{hyperref}
\usepackage{bookmark}
\widowpenalty=10000\clubpenalty=10000
\begin{document}
\thispagestyle{firstpage}
\begin{center}
{\sffamily\bfseries\color{dgnavy}\fontsize{13}{16}\selectfont __JOURNAL_UPPER__\par}
\vspace{2pt}
{\small\sffamily\color{dggray}A science communication journal \textperiodcentered{} __ATYPE__\par}
\vspace{6pt}
{\color{dggold}\rule{\linewidth}{1.6pt}\par}
\vspace{14pt}
{\LARGE\bfseries\color{dgnavy}__TITLE__\par}
\vspace{12pt}
{\small ORCID: \href{__ORCID_URL__}{__ORCID_URL__}\par}
\vspace{3pt}
{\small\sffamily\color{dggray}Published: __PUBLISHED_LONG__\par}
__META_LINE__
\end{center}
\vspace{8pt}
\begin{tcolorbox}[colback=dglight,colframe=dggold,boxrule=0.9pt,
  arc=1.5mm,left=10pt,right=10pt,top=8pt,bottom=8pt]
{\sffamily\bfseries\color{dgnavy}Abstract\par}\vspace{4pt}
__ABSTRACT__
\par\vspace{7pt}
{\small\textbf{Keywords:} __KEYWORDS__}
\end{tcolorbox}
\vspace{6pt}
\begin{tcolorbox}[colback=white,colframe=dgnavy!45,boxrule=0.5pt,arc=1.5mm,
  left=10pt,right=10pt,top=7pt,bottom=7pt]
\footnotesize\raggedright
\textbf{Article identifiers}\\[2pt]
URN: \texttt{__URN__}\\[3pt]
\textbf{Published:} __PUBLISHED_LONG__\\[3pt]
\textbf{How to cite:} __CITE__ \texttt{__URN__}\\[3pt]
\textbf{License:} CC BY 4.0 (\url{https://creativecommons.org/licenses/by/4.0/})
\end{tcolorbox}

__SECTIONS__

__FLOATS__
\section*{Declarations}
\addcontentsline{toc}{section}{Declarations}
__DECLARATIONS__

\small\raggedright
\renewcommand{\refname}{References}
\begin{thebibliography}{99}
\setlength{\itemsep}{3pt}\setlength{\parskip}{0pt}
__REFERENCES__
\end{thebibliography}
\end{document}
"""
    repl={"__JOURNAL_UPPER__":tex_esc(journal.upper()),"__JOURNAL__":tex_esc(journal),
      "__ATYPE__":tex_esc(atype),
      "__ORCID_URL__":CFG["author_orcid_url"],"__ORCID__":CFG["author_orcid"],
      "__TITLE_PLAIN__":a["title"].replace("{","").replace("}",""),
      "__TITLE__":tex_esc(a["title"]),
      "__KEYWORDS_PLAIN__":", ".join(a["keywords"]).replace("{","").replace("}",""),
      "__KEYWORDS__":tex_esc(", ".join(a["keywords"])),
      "__ABSTRACT__":tex_body(a["abstract"]),
      "__META_LINE__":(r"\vspace{3pt}{\small\color{dggray}%s\par}"%tex_esc(" · ".join(meta))) if meta else "",
      "__PUBLISHED_LONG__":tex_esc(published_long(a)),"__PUBLISHED_ISO__":published_iso(a),
      "__URN__":tex_esc(ids["urn"]),
      "__CITE__":tex_esc(cite),"__SECTIONS__":secs,"__FLOATS__":floats,
      "__DECLARATIONS__":decl_tex,"__REFERENCES__":"\n".join(refs)}
    for k,v in repl.items(): tex=tex.replace(k,v)
    return tex
ARTICLE_CSS = """
:root{--bg:#0b0e17;--bg2:#0e1322;--card:#121827;--card2:#161e30;--text:#eaeef5;--body:#d7deeb;
--muted:#93a3bd;--gold:#f5a623;--gold-d:#c47b10;--gold-hi:#ffc857;--border:rgba(255,255,255,.08);
--shadow:0 10px 30px rgba(0,0,0,.45);--radius:16px}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(1100px 480px at 50% -120px,rgba(245,166,35,.10),transparent 60%),var(--bg);
color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.6}
a{color:var(--gold);text-decoration:none}
a:hover{color:var(--gold-hi);text-decoration:underline}
a:focus-visible,button:focus-visible{outline:2px solid var(--gold);outline-offset:2px;border-radius:4px}
.skip{position:absolute;left:-9999px;top:0;background:var(--gold);color:#14100a;padding:8px 14px;border-radius:0 0 10px 0;font-weight:700;z-index:50}
.skip:focus{left:0}
#progress{position:fixed;inset:0 auto auto 0;height:3px;width:0;background:linear-gradient(90deg,var(--gold-d),var(--gold-hi));z-index:60}
.topbar{border-bottom:1px solid var(--border);background:#0b0e17;position:sticky;top:0;z-index:40}
.topbar-in{max-width:1180px;margin:auto;padding:12px 20px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.brand{font-weight:800;letter-spacing:.04em;color:var(--text);font-size:1.02rem}
.brand .fly{color:var(--gold)}
.crumbs{color:var(--muted);font-size:.9rem}
.crumbs a{color:var(--muted)}
.crumbs a:hover{color:var(--gold-hi)}
.topbar nav{margin-left:auto;display:flex;gap:16px;font-size:.92rem;flex-wrap:wrap}
.wrap{max-width:1180px;margin:auto;padding:34px 20px 10px}
.hero{max-width:880px}
.kicker{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}
.badge{display:inline-block;padding:3px 11px;border:1px solid rgba(245,166,35,.45);border-radius:999px;
color:var(--gold-hi);font-size:.78rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;background:rgba(245,166,35,.08)}
.badge.plain{border-color:var(--border);color:var(--muted);background:var(--card)}
h1{font-family:Georgia,"Times New Roman",serif;font-size:clamp(1.9rem,4.4vw,3rem);line-height:1.16;
margin:0 0 18px;font-weight:700;letter-spacing:-.01em}
.byline{display:flex;gap:10px 22px;flex-wrap:wrap;color:var(--muted);font-size:.98rem;margin-bottom:6px}
.byline strong{color:var(--text)}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0 30px}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:11px 18px;border-radius:12px;border:1px solid var(--border);
background:var(--card2);color:var(--text);font:inherit;font-weight:650;font-size:.95rem;cursor:pointer}
.btn:hover{border-color:rgba(245,166,35,.55);color:var(--gold-hi);text-decoration:none}
.btn.primary{background:linear-gradient(180deg,var(--gold-hi),var(--gold));color:#1a1206;border-color:transparent}
.btn.primary:hover{color:#1a1206;filter:brightness(1.06)}
.btn:disabled{opacity:.65;cursor:default}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:34px;align-items:start}
@media(max-width:920px){.layout{grid-template-columns:minmax(0,1fr)}aside{position:static!important;order:-1}}
article{min-width:0}
.abstract{background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--border);
border-left:4px solid var(--gold);border-radius:var(--radius);box-shadow:var(--shadow);padding:24px 28px;margin-bottom:14px}
.abstract h2,.sec h2{font-family:Georgia,"Times New Roman",serif}
.abstract h2{margin:0 0 10px;font-size:1.25rem;color:var(--gold-hi)}
.abstract p{margin:0;color:var(--body);font-size:1.04rem;line-height:1.75;text-align:justify;text-justify:inter-word;hyphens:auto}
.keywords{margin-top:16px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.keywords span.lab{color:var(--muted);font-weight:700;font-size:.85rem;text-transform:uppercase;letter-spacing:.06em}
.chip{padding:3px 11px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid var(--border);font-size:.86rem;color:var(--body)}
.sec{padding:26px 2px 6px;border-bottom:1px solid var(--border);scroll-margin-top:84px}
.sec h2{font-size:1.55rem;line-height:1.3;margin:0 0 16px;color:var(--text)}
.sec h2 .num{color:var(--gold);margin-right:.45em}
.sec p{font-family:Georgia,"Times New Roman",serif;font-size:1.09rem;line-height:1.82;color:var(--body);
margin:0 0 1.05em;max-width:72ch;hyphens:auto;text-align:justify;text-justify:inter-word}
.sec p:first-of-type::first-letter{font-size:1.55em;line-height:1;color:var(--gold-hi);font-weight:700}
sup.cite{font-size:.72em;line-height:0}
sup.cite a{color:var(--gold-hi);padding:0 1px}
figure.float,.tablewrap{margin:22px 0;background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:18px 20px;overflow-x:auto}
figure.float img{max-width:100%;height:auto;border-radius:10px;display:block;margin:auto}
figcaption,.tabcap{color:var(--muted);font-size:.92rem;margin-top:12px;line-height:1.55}
figcaption strong,.tabcap strong{color:var(--gold-hi)}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--border);vertical-align:top}
th{color:var(--gold-hi);border-bottom:2px solid rgba(245,166,35,.5);font-size:.85rem;text-transform:uppercase;letter-spacing:.05em}
tbody tr:hover{background:rgba(255,255,255,.03)}
.equation{margin:22px 0;padding:18px 20px;background:var(--card);border:1px solid var(--border);border-radius:var(--radius);
text-align:center;font-family:Georgia,serif;font-size:1.15rem;color:var(--text);overflow-x:auto}
.decl{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:6px 0 10px}
.decl div{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px 18px}
.decl dt{color:var(--gold-hi);font-weight:750;font-size:.86rem;text-transform:uppercase;letter-spacing:.05em;margin-bottom:6px}
.decl dd{margin:0;color:var(--body);font-size:.96rem;line-height:1.65;text-align:justify;text-justify:inter-word;hyphens:auto}
ol.refs{padding-left:1.6em;margin:0}
ol.refs li{color:var(--body);line-height:1.7;text-align:justify;text-justify:inter-word;hyphens:auto;margin-bottom:.85em;padding-left:.3em;scroll-margin-top:84px;overflow-wrap:anywhere}
ol.refs li::marker{color:var(--gold);font-weight:700}
aside{position:sticky;top:84px;display:grid;gap:16px}
.panel{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);box-shadow:var(--shadow);padding:20px 22px}
.panel h2{font-size:.86rem;text-transform:uppercase;letter-spacing:.09em;color:var(--gold-hi);margin:0 0 14px}
.panel ol{margin:0;padding-left:1.35em}
.panel ol li{margin-bottom:.55em;line-height:1.45}
.panel ol a{color:var(--body)}
.panel ol a:hover{color:var(--gold-hi)}
.panel dl{margin:0;display:grid;gap:11px}
.panel dt{color:var(--muted);font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;font-weight:700}
.panel dd{margin:2px 0 0;color:var(--body);overflow-wrap:anywhere;font-size:.95rem}
.panel .mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.88rem}
.citebox{color:var(--body);font-size:.94rem;line-height:1.65;overflow-wrap:anywhere}
#dg-stats{color:var(--body);font-size:.94rem;line-height:1.75;overflow-wrap:anywhere}
.finish{margin:34px 0 8px;background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid rgba(245,166,35,.35);
border-radius:var(--radius);padding:26px 28px;text-align:center}
.finish p{color:var(--muted);margin:0 0 16px}
#dg-score{margin-top:16px;color:var(--gold-hi);font-weight:650}
footer{border-top:1px solid var(--border);margin-top:44px}
.foot-in{max-width:1180px;margin:auto;padding:26px 20px 40px;color:var(--muted);display:flex;gap:12px 26px;flex-wrap:wrap;font-size:.93rem}
.foot-in nav{margin-left:auto;display:flex;gap:16px;flex-wrap:wrap}
@media(max-width:640px){.wrap{padding:24px 16px 6px}.abstract{padding:20px}.sec p{font-size:1.04rem}.btn{padding:10px 14px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}#progress{display:none}}
.sec,.finish{content-visibility:auto;contain-intrinsic-size:auto 700px}
.keywords ul{display:flex;gap:8px;flex-wrap:wrap;list-style:none;margin:0;padding:0}
.sharelinks{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.sharelinks a{padding:8px 13px;border:1px solid var(--border);border-radius:999px;font-size:.88rem;color:var(--body);background:rgba(255,255,255,.04)}
.sharelinks a:hover{color:var(--gold-hi);border-color:rgba(245,166,35,.55);text-decoration:none}
@media(forced-colors:active){.btn,.badge,.chip,.panel,.abstract{border:1px solid CanvasText}a{color:LinkText}}
@media print{.topbar,.actions,aside,.finish,#progress{display:none!important}body{background:#fff;color:#111}
.sec p,.abstract p,ol.refs li{color:#222}.abstract,.panel{box-shadow:none}}
"""

def _sec_id(title, i):
    s = re.sub(r"[^a-z0-9]+", "-", str(title).lower()).strip("-")
    return f"sec-{i}-{s}" if s else f"sec-{i}"

def _para_html(text, link_cites_after=0):
    """Paragraphs split on blank lines; [n]/[n,m] become superscript links
    to the reference list. Citations starting before link_cites_after chars
    of the raw text stay plain (keeps the verified text prefix intact)."""
    out, offset = [], 0
    for para in re.split(r"\n\s*\n", str(text).strip()):
        raw = " ".join(para.split())
        start = str(text).find(para.strip()[:40], offset) if para.strip() else offset
        if start < 0: start = offset
        t = esc(raw)
        def repl(m):
            if start + m.start() < link_cites_after:
                return m.group(0)
            links = ",".join(
                f'<a href="#ref-{n.strip()}" aria-label="Reference {n.strip()}">{n.strip()}</a>'
                for n in m.group(1).split(","))
            return f'<sup class="cite">[{links}]</sup>'
        t = re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]", repl, t)
        out.append(f"<p>{t}</p>")
        offset = start + len(para)
    return "".join(out)

def _floats_html(a):
    out, tn, fn = [], 0, 0
    for f in a.get("figures", []) or []:
        if f.get("file"):
            fn += 1
            out.append(f'<figure class="float"><img src="{esc(f["file"])}" alt="{esc(f.get("caption",""))}" loading="lazy" decoding="async" fetchpriority="low">'
                       f'<figcaption><strong>Figure {fn}.</strong> {esc(f.get("caption",""))} '
                       f'<em>Source: {esc(f.get("source",""))}</em></figcaption></figure>')
    for t in a.get("tables", []) or []:
        rows = t.get("rows") or []
        if rows:
            tn += 1
            head = "".join(f"<th scope=\"col\">{esc(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows[1:])
            out.append(f'<div class="tablewrap"><table><caption class="tabcap"><strong>Table {tn}.</strong> {esc(t.get("caption",""))} '
                       f'<em>Source: {esc(t.get("source",""))}</em></caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
    for eq in a.get("equations", []) or []:
        pretty = str(eq).replace(r"\geq", "≥").replace(r"\leq", "≤").replace(r"\times", "×")
        out.append(f'<div class="equation" role="math" aria-label="{esc(eq)}">{esc(pretty)}</div>')
    return "".join(out)

def generate(a, ids, base=R):
    d = base / "articles" / a["slug"]; d.mkdir(parents=True, exist_ok=True)
    journal = f"Dragonfly Journal of {a['discipline']}"
    atype = str(a.get("article_type", "")).replace("-", " ").title()
    words = len(a["abstract"].split()) + sum(len(s["text"].split()) for s in a["sections"])
    minutes = max(1, round(words / 200))
    toc_items, sections_html = [], []
    for i, s in enumerate(a["sections"], 1):
        sid = _sec_id(s["title"], i)
        toc_items.append(f'<li><a href="#{sid}">{esc(s["title"])}</a></li>')
        sections_html.append(
            f'<section class="sec" id="{sid}" aria-labelledby="{sid}-h">'
            f'<h2 id="{sid}-h"><span class="num">{i}.</span>{esc(s["title"])}</h2>'
            f'{_para_html(s["text"], link_cites_after=70)}</section>')
    toc_items.append('<li><a href="#declarations">Declarations</a></li>')
    toc_items.append('<li><a href="#references">References</a></li>')
    refs = "".join(f'<li id="ref-{i}">{_ref_html(r)}</li>' for i, r in enumerate(a["references"], 1))
    decl_order = ["ethics", "funding", "conflict_of_interest", "data_availability",
                  "author_contributions", "license"]
    decl = a.get("declarations", {})
    decl_keys = [k for k in decl_order if decl.get(k)] + [k for k in decl if k not in decl_order]
    decl_html = ('<section class="sec" id="declarations"><h2>Declarations</h2><dl class="decl">'
                 + "".join(f'<div><dt>{esc(k.replace(chr(95), chr(32)).title())}</dt><dd>{esc(decl[k])}</dd></div>'
                           for k in decl_keys) + "</dl></section>")
    keywords = "<ul>" + "".join(f'<li class="chip">{esc(k)}</li>' for k in a["keywords"]) + "</ul>"
    badges = f'<span class="badge">{esc(journal)}</span>'
    if atype: badges += f'<span class="badge plain">{esc(atype)}</span>'
    if a.get("bncc"): badges += f'<span class="badge plain">BNCC {esc(a["bncc"])}</span>'
    for c in a.get("classification", []) or []:
        badges += f'<span class="badge plain">{esc(c)}</span>'
    js = lambda v: html.escape(json.dumps(v, ensure_ascii=False), quote=True)
    abase = article_base(a)
    canonical = f"{abase}/articles/{a['slug']}/"
    pdf_url = canonical + "article.pdf"; tex_url = canonical + "article.tex"
    desc = meta_description(a)
    license_url = CFG.get("license_url", "https://creativecommons.org/licenses/by/4.0/")
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "ScholarlyArticle", "@id": canonical + "#article",
         "mainEntityOfPage": canonical, "url": canonical,
         "headline": a["title"], "name": a["title"], "description": desc,
         "abstract": a["abstract"], "keywords": a["keywords"],
         "inLanguage": "en", "articleSection": a["discipline"], "wordCount": words,
         "author": {"@type": "Person", "@id": CFG["author_orcid_url"],
                    "name": a["author"], "identifier": CFG["author_orcid_url"],
                    "sameAs": [CFG["author_orcid_url"]]},
         "publisher": {"@type": "Organization", "name": "Dragonfly",
                       "url": "https://d-fly.pages.dev/"},
         "isPartOf": {"@type": "Periodical", "name": journal, "url": abase + "/"},
         "license": license_url, "isAccessibleForFree": True,
         "image": "https://d-fly.pages.dev/og-image.png",
         "datePublished": published_iso(a), "dateModified": published_iso(a),
         "identifier": [{"@type": "PropertyValue", "propertyID": "URN",
                         "value": ids["urn"]}],
         "encoding": [
             {"@type": "MediaObject", "encodingFormat": "application/pdf",
              "contentUrl": pdf_url},
             {"@type": "MediaObject", "encodingFormat": "application/x-tex",
              "contentUrl": tex_url}]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Dragonfly",
             "item": "https://d-fly.pages.dev/"},
            {"@type": "ListItem", "position": 2, "name": journal,
             "item": abase + "/"},
            {"@type": "ListItem", "position": 3, "name": a["title"],
             "item": canonical}]}]},
        ensure_ascii=False).replace("</", "<\\/")
    _q = lambda v: urllib.parse.quote(str(v), safe="")
    share_links = "".join(
        f'<a href="{u}" target="_blank" rel="noopener" '
        f'onclick="dgStatsEvent({js(a["slug"])},{js(a["discipline"])},\'share\')">{label}</a>'
        for label, u in [
            ("Share on X", f"https://twitter.com/intent/tweet?text={_q(a['title'])}&url={_q(canonical)}"),
            ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={_q(canonical)}"),
            ("WhatsApp", f"https://wa.me/?text={_q(a['title'] + ' ' + canonical)}"),
            ("E-mail", f"mailto:?subject={_q(a['title'])}&body={_q(canonical)}")])
    stats_base = "https://d-fly.pages.dev"
    def dl(file):
        q = urllib.parse.urlencode({"slug": a["slug"], "discipline": a["discipline"], "file": file,
            "to": f"{canonical}article.{file}"})
        return f"{stats_base}/download?{q}"
    dl_pdf, dl_tex = dl("pdf"), dl("tex")
    cite_text = f"{a['title']}. {journal}. Published {published_long(a)}. {ids['urn']}"
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(a['title'])} | {esc(journal)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{esc(a['author'])}">
<meta name="keywords" content="{esc(', '.join(a['keywords']))}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="en" href="{canonical}">
<link rel="alternate" hreflang="x-default" href="{canonical}">
<link rel="alternate" type="application/pdf" title="PDF" href="{pdf_url}">
<link rel="alternate" type="application/x-tex" title="LaTeX source" href="{tex_url}">
<link rel="alternate" type="application/atom+xml" title="{esc(journal)} articles" href="{abase}/feed.xml">
<link rel="sitemap" type="application/xml" href="{abase}/sitemap.xml">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ccircle cx='50' cy='50' r='42' fill='%23f5a623'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://d-fly.pages.dev" crossorigin>
<link rel="dns-prefetch" href="https://d-fly.pages.dev">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{esc(journal)}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{esc(a['title'])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="article:author" content="{CFG['author_orcid_url']}">
<meta property="article:section" content="{esc(a['discipline'])}">
<meta property="article:published_time" content="{published_iso(a)}">
<meta property="article:modified_time" content="{published_iso(a)}">
{''.join(f'<meta property="article:tag" content="{esc(k)}">' for k in a['keywords'])}
<meta property="og:image" content="https://d-fly.pages.dev/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Dragonfly — scientific articles">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://d-fly.pages.dev/og-image.png">
<meta name="twitter:title" content="{esc(a['title'])}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="DC.title" content="{esc(a['title'])}">
<meta name="DC.creator" content="{esc(a['author'])}">
<meta name="DC.subject" content="{esc(', '.join(a['keywords']))}">
<meta name="DC.description" content="{esc(desc)}">
<meta name="DC.publisher" content="{esc(journal)}">
<meta name="DC.language" content="en">
<meta name="DC.type" content="Text">
<meta name="DC.identifier" content="{esc(ids['urn'])}">
<meta name="DC.rights" content="CC BY 4.0">
<meta name="DC.date" content="{published_iso(a)}">
<meta name="citation_journal_title" content="{esc(journal)}">
<meta name="citation_language" content="en">
<meta name="citation_title" content="{esc(a['title'])}">
<meta name="citation_author" content="{esc(a['author'])}">
<meta name="citation_author_orcid" content="{CFG['author_orcid_url']}">
<meta name="citation_date" content="{published_citation_date(a)}">
<meta name="citation_publication_date" content="{published_citation_date(a)}">
<meta name="citation_online_date" content="{published_citation_date(a)}">
<meta name="citation_abstract_html_url" content="{canonical}">
<meta name="citation_fulltext_html_url" content="{canonical}">
<meta name="citation_pdf_url" content="{pdf_url}">
{''.join(f'<meta name="citation_keywords" content="{esc(k)}">' for k in a['keywords'])}
<script type="application/ld+json">{ld}</script>
<meta name="theme-color" content="#0b0e17">
<style>{_min_css(ARTICLE_CSS)}</style></head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<div id="progress" aria-hidden="true"></div>
<header class="topbar"><div class="topbar-in">
<a class="brand" href="../../" aria-label="Dragonfly home"><span class="fly" aria-hidden="true">🪰</span> Dragonfly</a>
<span class="crumbs"><a href="../../">Dragonfly {esc(a['discipline'])}</a> › Article</span>
<nav aria-label="Site"><a href="../../">All articles</a><a href="../../stats.html">Statistics</a><a href="../../scoreboard.html">Scoreboard</a><a href="../../policies.html">Policies</a></nav>
</div></header>
<div class="wrap">
<div class="hero">
<div class="kicker">{badges}</div>
<h1 id="article-title">{esc(a['title'])}</h1>
<p class="byline"><span><strong>{esc(a['author'])}</strong></span>
<span>ORCID <a rel="author noopener" href="{CFG['author_orcid_url']}">{CFG['author_orcid']}</a></span>
<span>Published <time datetime="{published_iso(a)}">{published_long(a)}</time></span>
<span>{words:,} words · about {minutes} min read</span></p>
<div class="actions">
<a class="btn primary" href="{dl_pdf}" aria-label="Download PDF (10 to 15 pages)"><span aria-hidden="true">⬇</span> Download PDF</a>
<a class="btn" href="{dl_tex}" aria-label="Download LaTeX source"><span aria-hidden="true">⬇</span> LaTeX source</a>
<button class="btn" type="button" onclick="dgCopyCitation({js(a['slug'])},{js(a['discipline'])},{js(cite_text)})">Copy citation</button>
<button class="btn" type="button" onclick="dgShare({js(a['slug'])},{js(a['discipline'])},{js(a['title'])})">Share</button>
</div>
<nav class="sharelinks" aria-label="Share this article">{share_links}</nav>
</div>
<div class="layout">
<main id="main"><article aria-labelledby="article-title">
<section class="abstract" aria-labelledby="abstract-h"><h2 id="abstract-h">Abstract</h2>
<p>{esc(a['abstract'])}</p>
<div class="keywords"><span class="lab">Keywords</span>{keywords}</div>
</section>
{''.join(sections_html)}
{_floats_html(a)}
{decl_html}
<section class="sec" id="references"><h2>References</h2><ol class="refs">{refs}</ol></section>
<div class="finish">
<p>Finished reading this article?</p>
<button class="btn primary" type="button" data-dg-slug="{a['slug']}" onclick="dgComplete({js(a['slug'])},{js(a['discipline'])});dgStatsEvent({js(a['slug'])},{js(a['discipline'])},'reading_complete')">🎮 Finish reading and earn 100 points</button>
<div id="dg-score" aria-live="polite"></div>
</div>
</article></main>
<aside aria-label="Article tools and information">
<nav class="panel" aria-label="Contents"><h2>Contents</h2><ol>{''.join(toc_items)}</ol></nav>
<section class="panel" aria-label="Article information"><h2>Article information</h2><dl>
<div><dt>Journal</dt><dd>{esc(journal)}</dd></div>
<div><dt>URN</dt><dd class="mono">URN: {esc(ids['urn'])}</dd></div>
<div><dt>Published</dt><dd><time datetime="{published_iso(a)}">{published_long(a)}</time></dd></div>
<div><dt>Author ORCID</dt><dd><a href="{CFG['author_orcid_url']}">{CFG['author_orcid_url']}</a></dd></div>
<div><dt>License</dt><dd><a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> — open access</dd></div>
</dl></section>
<section class="panel" aria-label="How to cite"><h2>How to cite</h2>
<p class="citebox">{esc(cite_text)}</p>
<button class="btn" type="button" onclick="dgCopyCitation({js(a['slug'])},{js(a['discipline'])},{js(cite_text)})">Copy citation</button>
</section>
<section class="panel" aria-label="Paper statistics"><h2>Paper statistics</h2>
<div id="dg-stats" data-slug="{a['slug']}" data-discipline="{esc(a['discipline'])}" aria-live="polite">📊 Paper statistics loading…</div>
</section>
</aside>
</div>
</div>
<footer><div class="foot-in">
<span>Dragonfly {esc(a['discipline'])} — scientific publishing by Paulo Sérgio de Andrade · ORCID <a href="{CFG['author_orcid_url']}">{CFG['author_orcid']}</a> · CC BY 4.0</span>
<nav aria-label="Footer"><a href="../../">All articles</a><a href="../../stats.html">Statistics</a><a href="../../policies.html">Policies</a><a href="https://www.matematico10.com.br/">matematico10.com.br</a></nav>
</div></footer>
<script defer src="../../game.js"></script><script defer src="../../stats.js"></script>
<script>
var _t=false;addEventListener("scroll",function(){{if(_t)return;_t=true;
requestAnimationFrame(function(){{_t=false;var h=document.documentElement;
var p=h.scrollHeight>innerHeight?100*scrollY/(h.scrollHeight-innerHeight):0;
document.getElementById("progress").style.width=Math.min(100,Math.max(0,p))+"%";}});}},{{passive:true}});
</script>
</body></html>"""
    (d / "index.html").write_text(page, encoding="utf-8")
    (d / "article.tex").write_text(build_tex(a, ids), encoding="utf-8")
    compile_pdf(d)
    return d
