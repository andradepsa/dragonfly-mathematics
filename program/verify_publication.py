#!/usr/bin/env python3
"""Dragonfly publishing test: after generation, verify the whole article
end to end (page + LaTeX + PDF) against article-standard.md, like the
question pages verify the whole page after posting."""
import re,pathlib,shutil,subprocess,html
from common import CFG,published_iso,published_long,published_citation_date
from quality_check import quality_report,MIN_SCORE as QUALITY_MIN
def ref_text(r):
    if isinstance(r,dict):
        s=f"{r.get('authors','')} ({r.get('year','')}). {r.get('title','')}. {r.get('source','')}."
        if r.get("doi"): s+=f" https://doi.org/{r['doi']}"
        elif r.get("url"): s+=f" {r['url']}"
        return s
    return str(r)
def pdf_page_count(path):
    """Authoritative PDF page count, fail-closed (Paulo: 10-15 pages, no
    exceptions). pdfinfo (poppler) reads the PDF page tree; pdftotext form
    feeds cross-check it. Returns (pages, errors): pages is None and errors
    non-empty whenever the count cannot be proven - a paper whose page
    count is unproven is never published. Counting form feeds alone was
    the old gate: it trusts extracted text, ignores tool failures, and a
    blank/short final page can shift it."""
    errors=[]
    if not shutil.which("pdfinfo"):
        return None,["pdfinfo (poppler) missing: PDF page count cannot be proven (10-15 pages gate)"]
    r=subprocess.run(["pdfinfo",str(path)],capture_output=True,text=True)
    m=re.search(r"^Pages:\s*(\d+)\s*$",r.stdout or "",re.M)
    if r.returncode!=0 or not m:
        return None,[f"pdfinfo failed to read PDF page count: {(r.stderr or r.stdout or '')[:200]}"]
    pages=int(m.group(1))
    if not shutil.which("pdftotext"):
        return None,["pdftotext (poppler) missing: PDF cannot be verified end to end"]
    r2=subprocess.run(["pdftotext",str(path),"-"],capture_output=True,text=True)
    if r2.returncode!=0:
        return None,[f"pdftotext failed on PDF: {(r2.stderr or '')[:200]}"]
    feeds=(r2.stdout or "").count("\f")
    if feeds!=pages:
        errors.append(f"PDF page count disagreement: pdfinfo={pages} pdftotext={feeds}")
    lo=int(CFG.get("min_pages",10)); hi=int(CFG.get("max_pages",15))
    if not (lo<=pages<=hi):
        errors.append(f"PDF must be {lo}-{hi} pages: {pages}")
    return pages,errors
def verify(a,ids,base):
    e=[]
    _q=quality_report(a)
    if not _q["approved"]: e.append(f"content quality {_q['score']}/100 below minimum {QUALITY_MIN}")
    d=pathlib.Path(base)/"articles"/a["slug"]
    for f in ("index.html","article.tex","article.pdf"):
        if not (d/f).exists(): e.append(f"missing {f}")
    if e: return e
    h=(d/"index.html").read_text(encoding="utf-8"); tex=(d/"article.tex").read_text(encoding="utf-8")
    pdf=(d/"article.pdf").read_bytes()
    if not pdf.startswith(b"%PDF"): e.append("PDF is not a real PDF")
    if len(pdf)<15000: e.append(f"PDF too small to be a typeset paper: {len(pdf)} bytes")
    journal=f"Dragonfly Journal of {a['discipline']}"
    pdf_text=""
    _npages,_perr=pdf_page_count(d/"article.pdf")
    e+=_perr
    if shutil.which("pdftotext"):
        r=subprocess.run(["pdftotext",str(d/"article.pdf"),"-"],capture_output=True,text=True)
        if r.returncode!=0: e.append(f"pdftotext failed on PDF: {(r.stderr or '')[:200]}")
        pdf_text=r.stdout or ""
        flat=" ".join(pdf_text.split())
        for label,needle in [("journal name",journal.upper()),("title",a["title"]),
            ("ORCID",CFG["author_orcid"]),("abstract heading","Abstract"),
            ("keywords","Keywords:"),("declarations","Declarations"),
            ("references","References"),("license","CC BY 4.0"),("URN",ids["urn"]),
            ("publication day/month/year + Greenwich time",published_long(a))]:
            if needle not in flat: e.append(f"PDF missing {label}")
        for sec in a["sections"]:
            if sec["title"] not in flat: e.append(f"PDF missing section: {sec['title']}")
        if a["author"] in flat: e.append("author name must not appear in the paper (journal name + ORCID only)")
    from generate_article import article_base
    _canon=f"{article_base(a)}/articles/{a['slug']}/"
    for label,needle in [("title",html.escape(a["title"])),("author",a["author"]),("ORCID",CFG["author_orcid"]),
        ("abstract",html.escape(a["abstract"][:80])),("URN",ids["urn"]),
        ("canonical (discipline site, not showcase)",f'rel="canonical" href="{_canon}"'),
        ("citation_pdf_url discipline",f'name="citation_pdf_url" content="{_canon}article.pdf"'),
        ("citation meta","citation_title"),
        ("robots max snippet",'name="robots" content="index,follow,max-image-preview:large,max-snippet:-1'),
        ("OG article",'property="og:type" content="article"'),("OG url canonical",f'property="og:url" content="{_canon}"'),
        ("Twitter card",'name="twitter:card" content="summary_large_image"'),("OG image",'property="og:image"'),("DC.title",'name="DC.title"'),
        ("citation abstract url",f'name="citation_abstract_html_url" content="{_canon}"'),
        ("BreadcrumbList JSON-LD","BreadcrumbList"),("ScholarlyArticle graph",'"@graph"'),
        ("Atom autodiscovery",'type="application/atom+xml"'),("sitemap discovery",'rel="sitemap"'),
        ("PDF alternate",'type="application/pdf"'),("LaTeX alternate",'type="application/x-tex"'),
("deferred stats script",'<script defer src="../../stats.js">'),
        ("justified text","text-align:justify"),("single h1 marker",'<h1 id="article-title">'),
        ("JSON-LD ScholarlyArticle","ScholarlyArticle"),("license","CC BY 4.0"),("game","dgComplete"),
        ("declarations","Data Availability"),("references heading","References"),
        ("statistics box","dg-stats"),("statistics script","stats.js"),
        ("counted PDF download","/download?slug="+a["slug"]),("counted LaTeX download","file=tex"),
        ("copy citation","dgCopyCitation"),("share","dgShare"),
        ("visible publication date+UTC",published_long(a)),
        ("time datetime UTC",f'datetime="{published_iso(a)}"'),
        ("citation_date",f'name="citation_date" content="{published_citation_date(a)}"'),
        ("citation_publication_date","citation_publication_date"),
        ("DC.date",f'name="DC.date" content="{published_iso(a)}"'),
        ("article:published_time",f'article:published_time" content="{published_iso(a)}"'),
        ("JSON-LD datePublished",f'"datePublished": "{published_iso(a)}"')]:
        if needle not in h: e.append(f"page missing {label}")
    for s in a["sections"]:
        if html.escape(s["title"]) not in h or html.escape(s["text"][:60]) not in h: e.append(f"page missing section: {s['title']}")
        if s["title"] not in tex: e.append(f"LaTeX missing section: {s['title']}")
    for r in a["references"]:
        t=ref_text(r)
        if html.escape(t.split(" http")[0][:60]) not in h: e.append(f"page missing reference: {t[:60]}")
    for label,needle in [("title",a["title"][:60]),("journal name",journal),("ORCID",CFG["author_orcid"]),
        ("URN",ids["urn"]),
        ("abstract box","Abstract"),("keywords","Keywords:"),("declarations","Declarations"),
        ("references","References"),("bibliography","thebibliography"),("citations",r"\cite{"),
        ("geometry","geometry"),("hyperref metadata","pdftitle"),("masthead/header","fancyhead"),
        ("section styling","titleformat"),("license","CC BY 4.0"),
        ("publication date+UTC in LaTeX",published_long(a)),
        ("publication ISO UTC in LaTeX",published_iso(a))]:
        if needle not in tex: e.append(f"LaTeX missing {label}")
    if a["author"] in tex: e.append("author name must not appear in the LaTeX paper (journal name + ORCID only)")
    if '<html lang="en">' not in h: e.append("page lang is not en")
    if h.count("<h1")!=1: e.append(f"page must have exactly one h1: {h.count('<h1')}")
    _dm=re.search(r'<meta name="description" content="([^"]*)"',h)
    if not _dm or not (50<=len(html.unescape(_dm.group(1)))<=160):
        e.append("meta description must be 50-160 chars (SEO)")
    if "d-fly.pages.dev/articles/" in h and "d-fly.pages.dev" not in _canon:
        e.append("canonical/citation URLs point at showcase, not discipline site (SEO)")
    for x in ("sharelinks","Share on X","linkedin.com/sharing","wa.me/?text=","twitter.com/intent"):
        if x in h: e.append(f"share button must not be on article page (owner decision): {x}")
    for x in ("lorem","placeholder","TODO"):
        if x in h or x in tex: e.append(f"placeholder in output: {x}")
    return e
