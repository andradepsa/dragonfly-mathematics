#!/usr/bin/env python3
"""Dragonfly publishing test: after generation, verify the whole article
end to end (page + LaTeX + PDF) against article-standard.md, like the
question pages verify the whole page after posting."""
import re,pathlib,shutil,subprocess,html
from common import CFG
def ref_text(r):
    if isinstance(r,dict):
        s=f"{r.get('authors','')} ({r.get('year','')}). {r.get('title','')}. {r.get('source','')}."
        if r.get("doi"): s+=f" https://doi.org/{r['doi']}"
        elif r.get("url"): s+=f" {r['url']}"
        return s
    return str(r)
def verify(a,ids,base):
    e=[]; d=pathlib.Path(base)/"articles"/a["slug"]
    for f in ("index.html","article.tex","article.pdf"):
        if not (d/f).exists(): e.append(f"missing {f}")
    if e: return e
    h=(d/"index.html").read_text(encoding="utf-8"); tex=(d/"article.tex").read_text(encoding="utf-8")
    pdf=(d/"article.pdf").read_bytes()
    if not pdf.startswith(b"%PDF"): e.append("PDF is not a real PDF")
    if len(pdf)<15000: e.append(f"PDF too small to be a typeset paper: {len(pdf)} bytes")
    journal=f"Dragonfly Journal of {a['discipline']}"
    pdf_text=""
    if not shutil.which("pdftotext"):
        e.append("pdftotext (poppler) missing: PDF cannot be verified end to end")
    if shutil.which("pdftotext"):
        r=subprocess.run(["pdftotext",str(d/"article.pdf"),"-"],capture_output=True,text=True)
        pdf_text=r.stdout or ""
        npages=pdf_text.count("\f")
        if npages>10: e.append(f"PDF over 10 pages: {npages}")
        flat=" ".join(pdf_text.split())
        for label,needle in [("journal name",journal.upper()),("title",a["title"]),
            ("ORCID",CFG["author_orcid"]),("abstract heading","Abstract"),
            ("keywords","Keywords:"),("declarations","Declarations"),
            ("references","References"),("license","CC BY 4.0"),("URN",ids["urn"])]:
            if needle not in flat: e.append(f"PDF missing {label}")
        for sec in a["sections"]:
            if sec["title"] not in flat: e.append(f"PDF missing section: {sec['title']}")
        if a["author"] in flat: e.append("author name must not appear in the paper (journal name + ORCID only)")
    for label,needle in [("title",html.escape(a["title"])),("author",a["author"]),("ORCID",CFG["author_orcid"]),
        ("abstract",html.escape(a["abstract"][:80])),("ARK",ids["ark"]),("Handle",ids["handle"]),("URN",ids["urn"]),
        ("canonical",f"{CFG['site_base']}/articles/{a['slug']}/"),("citation meta","citation_title"),
        ("JSON-LD ScholarlyArticle","ScholarlyArticle"),("license","CC BY 4.0"),("game","dgComplete"),
        ("declarations","Data Availability"),("references heading","References"),
        ("statistics box","dg-stats"),("statistics script","stats.js"),
        ("counted PDF download","/download?slug="+a["slug"]),("counted LaTeX download","file=tex"),
        ("copy citation","dgCopyCitation"),("share","dgShare")]:
        if needle not in h: e.append(f"page missing {label}")
    for s in a["sections"]:
        if html.escape(s["title"]) not in h or html.escape(s["text"][:60]) not in h: e.append(f"page missing section: {s['title']}")
        if s["title"] not in tex: e.append(f"LaTeX missing section: {s['title']}")
    for r in a["references"]:
        t=ref_text(r)
        if html.escape(t[:60]) not in h: e.append(f"page missing reference: {t[:60]}")
    for label,needle in [("title",a["title"][:60]),("journal name",journal),("ORCID",CFG["author_orcid"]),
        ("ARK",ids["ark"]),("Handle",ids["handle"]),("URN",ids["urn"]),
        ("abstract box","Abstract"),("keywords","Keywords:"),("declarations","Declarations"),
        ("references","References"),("bibliography","thebibliography"),("citations",r"\cite{"),
        ("geometry","geometry"),("hyperref metadata","pdftitle"),("masthead/header","fancyhead"),
        ("section styling","titleformat"),("license","CC BY 4.0")]:
        if needle not in tex: e.append(f"LaTeX missing {label}")
    if a["author"] in tex: e.append("author name must not appear in the LaTeX paper (journal name + ORCID only)")
    if '<html lang="en">' not in h: e.append("page lang is not en")
    for x in ("lorem","placeholder","TODO"):
        if x in h or x in tex: e.append(f"placeholder in output: {x}")
    return e
