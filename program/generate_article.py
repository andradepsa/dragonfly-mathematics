#!/usr/bin/env python3
"""Generate the article showcase page (HTML) + professional LaTeX + PDF
compiled from that LaTeX, with ARK/Handle/URN. English only.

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
from common import R,CFG
def esc(s): return html.escape(str(s))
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
    cite=f"{a['title']}. {journal}."
    tex=r"""% Dragonfly article - professional LaTeX, compiled to article.pdf.
% Journal: __JOURNAL__ (no author name in the paper; ORCID only).
% ARK: __ARK__
% Handle: __HANDLE__
% URN: __URN__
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
ARK: \texttt{__ARK__}\\
Handle: \texttt{__HANDLE__}\\
URN: \texttt{__URN__}\\[3pt]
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
      "__ARK__":tex_esc(ids["ark"]),"__HANDLE__":tex_esc(ids["handle"]),"__URN__":tex_esc(ids["urn"]),
      "__CITE__":tex_esc(cite),"__SECTIONS__":secs,"__FLOATS__":floats,
      "__DECLARATIONS__":decl_tex,"__REFERENCES__":"\n".join(refs)}
    for k,v in repl.items(): tex=tex.replace(k,v)
    return tex
def generate(a,ids,base=R):
    d=base/"articles"/a["slug"]; d.mkdir(parents=True,exist_ok=True)
    sections="".join(f"<section><h2>{esc(s['title'])}</h2><p>{esc(s['text'])}</p></section>" for s in a["sections"])
    refs="".join(f"<li>{esc(ref_text(r))}</li>" for r in a["references"])
    decl=a.get("declarations",{})
    decl_html="<h2>Declarations</h2><ul>"+"".join(f"<li><strong>{esc(k.replace(chr(95),chr(32)).title())}:</strong> {esc(v)}</li>" for k,v in decl.items())+"</ul>"
    ld=json.dumps({"@context":"https://schema.org","@type":"ScholarlyArticle","headline":a["title"],"author":{"@type":"Person","name":a["author"],"identifier":CFG["author_orcid_url"]},"abstract":a["abstract"],"keywords":a["keywords"],"license":CFG.get("license_url","https://creativecommons.org/licenses/by/4.0/"),"isAccessibleForFree":True,"identifier":[ids["ark"],ids["handle"],ids["urn"]]}).replace("</","<\\/")
    stats_base="https://d-fly.pages.dev"
    def dl(file):
        q=urllib.parse.urlencode({"slug":a["slug"],"discipline":a["discipline"],"file":file,
            "to":f"{CFG['site_base']}/articles/{a['slug']}/article.{file}"})
        return f"{stats_base}/download?{q}"
    dl_pdf=dl("pdf"); dl_tex=dl("tex")
    js=lambda v: html.escape(json.dumps(v,ensure_ascii=False),quote=True)
    cite_text=f"{a['title']}. Dragonfly Journal of {a['discipline']}. {ids['urn']}"
    page=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(a['title'])} | Dragonfly {esc(a['discipline'])}</title><meta name="description" content="{esc(a['abstract'][:170])}">
<link rel="canonical" href="{CFG['site_base']}/articles/{a['slug']}/">
<script type="application/ld+json">{ld}</script>
<meta name="citation_journal_title" content="Dragonfly {esc(a['discipline'])}"><meta name="citation_language" content="en"><meta name="citation_pdf_url" content="{CFG['site_base']}/articles/{a['slug']}/article.pdf">
<meta name="citation_title" content="{esc(a['title'])}"><meta name="citation_author" content="{esc(a['author'])}"><meta name="citation_author_orcid" content="{CFG['author_orcid_url']}">
<meta name="theme-color" content="#0b0e17">
<style>:root{{--bg:#0b0e17;--card:#121827;--text:#eaeef5;--muted:#8b99b5;--gold:#f5a623;--gold-d:#c47b10;--gold-hi:#ffc857;--border:rgba(255,255,255,.07);--shadow:0 8px 24px rgba(0,0,0,.45)}}*{{box-sizing:border-box}}body{{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--text);max-width:820px;margin:auto;padding:24px;line-height:1.6}}h1{{color:var(--gold)}}h2{{color:var(--gold-hi)}}a{{color:var(--gold)}}a:hover{{color:var(--gold-hi)}}section,footer{{background:var(--card);border:1px solid var(--border);border-radius:16px;box-shadow:var(--shadow);padding:16px 20px;margin:16px 0}}footer{{color:var(--muted)}}.ids{{background:var(--card);border:1px solid var(--border);box-shadow:var(--shadow);padding:12px;border-radius:12px;font-family:monospace;font-size:.9em;word-break:break-all}}</style></head>
<body><nav><a href="../../">Dragonfly</a> · Dragonfly {esc(a['discipline'])} · {esc(a.get("article_type",""))} · BNCC {esc(a.get("bncc",""))}</nav>
<h1>{esc(a['title'])}</h1><p><strong>{esc(a['author'])}</strong> · ORCID <a href="{CFG['author_orcid_url']}">{CFG['author_orcid']}</a></p>
<div class="ids">ARK: {esc(ids['ark'])}<br>Handle: {esc(ids['handle'])}<br>URN: {esc(ids['urn'])}<br>ORCID: <a href="{CFG['author_orcid_url']}">{CFG['author_orcid_url']}</a></div>
<h2>Abstract</h2><p>{esc(a['abstract'])}</p><p><strong>Keywords:</strong> {esc(', '.join(a['keywords']))}</p>
{sections}{decl_html}<h2>References</h2><ol>{refs}</ol>
<div id="dg-stats" class="ids" data-slug="{a['slug']}" data-discipline="{esc(a['discipline'])}" aria-live="polite">📊 Paper statistics loading…</div>
<div id="dg-score" aria-live="polite"></div>
<p><button data-dg-slug="{a['slug']}" onclick="dgComplete({js(a['slug'])},{js(a['discipline'])});dgStatsEvent({js(a['slug'])},{js(a['discipline'])},'reading_complete')">🎮 Finish reading and earn 100 points</button>
<button onclick="dgCopyCitation({js(a['slug'])},{js(a['discipline'])},{js(cite_text)})">Copy citation</button>
<button onclick="dgShare({js(a['slug'])},{js(a['discipline'])},{js(a['title'])})">Share</button></p>
<script src="../../game.js"></script><script src="../../stats.js"></script>
<p><a href="{dl_pdf}">PDF download</a> · <a href="{dl_tex}">LaTeX download</a> · <a href="../../stats.html">Statistics</a> · <a href="../../">All articles</a></p>
<footer>Dragonfly {esc(a['discipline'])} — scientific publishing by Paulo Sérgio de Andrade · ORCID <a href="{CFG['author_orcid_url']}">{CFG['author_orcid']}</a></footer></body></html>"""
    (d/"index.html").write_text(page,encoding="utf-8")
    (d/"article.tex").write_text(build_tex(a,ids),encoding="utf-8")
    compile_pdf(d)
    return d
