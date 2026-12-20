# Dragonfly Article Standard — one pattern for every article type

Planning first, automation second. No article enters the automation until it
matches this standard; the pre-test enforces it before posting and the
publishing test enforces it again after generation, end to end, exactly like
the question pages (pre-test -> publish -> verify the whole page).

## Article types (same skeleton, type-specific middle)
`research` · `review` · `theoretical` · `case-study` · `educational` ·
`science-communication` · `game-design`

## Universal skeleton (international paper format, English only, 10-15 pages)
1. Title (30-160 chars, informative, no clickbait)
2. Journal name in the paper: **Dragonfly Journal of <Discipline>** in English
   (e.g. Dragonfly Journal of Mathematics). **No author name anywhere in the
   paper/PDF** — masthead, title block, header, footer, citation, declarations
   and PDF metadata carry the journal name; only the ORCID
   0009-0007-6299-2008 identifies the author in the paper. (The showcase page
   and the article JSON keep the author name for indexing.)
2b. Publication date and Greenwich time (mandatory): `published_at` in the
   article JSON, full day/month/year + UTC/GMT time, e.g.
   `"2026-12-20T22:05:00Z"`. Printed visibly in the paper and on the article
   page as **20 December 2026, 22:05 UTC (GMT)**, and carried in
   `citation_date`/`citation_publication_date`, `DC.date`,
   `article:published_time`, JSON-LD `datePublished`, Atom feed
   `<published>` and OAI-PMH `dc:date`/datestamp. The pre-test rejects a
   missing, invalid, non-UTC or future timestamp; the publishing test checks
   the visible date+time in page, LaTeX and PDF and every metadata form.
3. Abstract: 150-250 words, one paragraph, stating objective, method/approach,
   main result/finding and conclusion
4. Keywords: 3-6, lowercase, not repeating the whole title
5. Sections, in this order (headings exactly as named):
   - Introduction (problem, relevance, objective)
   - Theoretical Background (concepts and prior work, cited)
   - Method (research/case-study/game-design) OR Approach
     (review/theoretical/educational/science-communication)
   - Results and Discussion (research/case-study) OR Development and Discussion
     (all other types) — findings, interpretation, limits
   - Conclusion (answer to the objective, contribution, next steps)
6. Declarations (all required): ethics, funding, conflict_of_interest,
   data_availability, author_contributions, license = CC BY 4.0
7. References: at least 5 real, structured (authors, year, title, source,
   doi or url), every reference cited in the text as [n], every [n] in the
   reference list, numbered in citation order
7b. Theoretical base beyond BNCC (mandatory): the BNCC code is curricular
   alignment only and never counts as the theoretical base. At least 3
   references must come from recognized, heavyweight scientific publication
   sources in `theoretical-base-sources.json` — e.g. Nature Portfolio,
   Science (AAAS), PNAS, PLOS, The Lancet, NEJM, Cell Press, JAMA, BMJ,
   Springer Nature, Elsevier/ScienceDirect, Wiley, Taylor & Francis, SAGE,
   Oxford Academic, Cambridge, IEEE Xplore, ACM, Frontiers, SciELO, PubMed,
   PubMed Central, Crossref, DOAJ, OpenAlex, ERIC, arXiv, bioRxiv, medRxiv,
   JSTOR, Semantic Scholar, zbMATH, PhilPapers, UNESCO, OECD, WHO,
   World Bank, COPE, ORCID — with at least 2 distinct sources, at least 2 of
   them journal/publisher/index/database/preprint, and the Theoretical
   Background section itself citing at least 2 distinct recognized sources.
   Tag each such reference with `database` and `source_site` (the recognized
   site where it was found). The pre-test rejects a weak/BNCC-only base.
   Per-discipline heavyweight bases are listed in the registry
   (`discipline_bases`): Mathematics zbMATH/MathSciNet/AMS/SIAM/Project
   Euclid; Portuguese & English & Literature MLA/LLBA/SciELO/Dialnet/Persée;
   Chemistry ACS/RSC/ChemRxiv/PubChem/CAS/Reaxys; Physics APS/IOP/
   INSPIRE-HEP/NASA ADS/AIP; History Historical Abstracts/America: History
   and Life/Project MUSE; Geography GEOBASE/GeoRef/AGU/Copernicus/
   EarthArXiv; Biology PubMed/Europe PMC/GBIF/NCBI/eLife/BMC; Philosophy
   PhilPapers/Philosopher's Index/Stanford Encyclopedia; Sociology
   Sociological Abstracts/SocINDEX/IBSS/Annual Reviews; Computer Science
   ACM/IEEE/dblp/USENIX; Game DiGRA/ACM/IEEE/Games and Culture; General
   Knowledge UNESCO/OECD/World Bank/DOAJ/Crossref/OpenAlex. Prefer the
   discipline bases first, then the general heavyweight sources.
8. Optional, when used: figures/tables/equations, each with caption and source;
   classification codes (BNCC and/or international, e.g. MSC/JEL/UNESCO)

## Size and quality gates (pre-test, all must pass)
- Total 4,900-8,600 words, typeset PDF of 10-15 pages (not fewer, not more); each section >=120 words
- English only (Portuguese markers rejected); no placeholder/TODO/lorem
- No repeated sentences, no duplicate paragraphs, no near-duplicate sections
  (shingle similarity), abstract not copied from the body
- Every section except Conclusion carries at least one citation [n]
- Sentences readable: average <=35 words, none over 60 words
- Slug, discipline (one of the 14, English), author and ORCID exact
- `published_at` valid day/month/year + Greenwich (UTC/GMT) time, not future


## Content-quality checker (separate program, mandatory)
`program/quality_check.py article.json [--json]` scores content 0-100 with a
per-criterion report: structure 15, depth 20, references 20 (grounded,
structured, DOI/link, recognized base), coherence abstract-conclusion 15,
repetition 10, readability 10, originality 10. **Below 85/100, or any criterion under 80% of its maximum, the article is
barred** — the pre-test enforces it before posting and the publishing test
enforces it again after generation. Run it before submitting and fix the
weak criteria named in the report.

## Anti-repetition across articles (publishing test)
- Duplicate slug rejected; title containment/Jaccard >=0.5 against the
  registry rejected; abstract fingerprint similarity >=0.5 rejected
  (same topic with a different name does not pass)
- Topic only from the catalog, reserved first in reservations.md

## LaTeX paper (professional, compiled - never plain text)
- The paper is created in LaTeX first (`article.tex`) and the PDF is compiled
  from it (XeLaTeX/LuaLaTeX/pdfLaTeX/Tectonic). No plain-text fallback: with
  no LaTeX compiler, generation fails loudly instead of shipping an
  unformatted PDF. GitHub Actions installs TinyTeX + the packages below.
- A4, TeX Gyre Termes/Heros/Cursor, navy + gold journal styling, masthead
  with the journal name, running header/footer with page numbers, abstract
  and identifiers boxes, keywords, numbered sections, run-in declaration
  headings, numbered bibliography with real \cite citations and DOI/URL
  hyperlinks, PDF metadata/bookmarks (hyperref), figures/tables/equations
  with captions and sources when present.

## Publishing test (after generation, before it counts as published)
- Page + LaTeX + PDF exist; PDF is a real typeset PDF (size, extracted text,
  journal name, sections, declarations, references, ORCID, no author name)
  and 10-15 pages
- Whole page checked: title, author, ORCID, publication day/month/year +
  Greenwich (UTC/GMT) time visible and in citation_date/DC.date/JSON-LD,
  abstract, keywords, all sections,
  declarations, references, license, URN, canonical,
  citation_* meta, JSON-LD ScholarlyArticle, game button, no placeholder,
  no Portuguese markers, footer intact
- LaTeX carries journal name/title/ORCID/identifiers/abstract/keywords/
  sections/declarations/references and no author name
- Failure = article rejected in latest-report.json, nothing minted as final
  in test mode; in production the batch report names the exact failure

Identifier: URN only, ready
(never invented). ISSN pending. Nothing here claims peer review we do not do.

## Article page on the site (professional journal layout)
The generated article page (`articles/<slug>/index.html`, built only by
`program/generate_article.py` in the central folder) is a professional journal
page, never a wall of text: masthead + breadcrumbs, journal/type/BNCC badges,
serif title, byline with ORCID, publication date/time (UTC) and reading time,
Download PDF / LaTeX / Copy citation / Share actions (no X/LinkedIn/WhatsApp/e-mail share buttons — owner decision, enforced by the publication test), highlighted abstract
card with keyword chips, numbered sections with real paragraphs and
superscript citation links to the reference list, justified body text (abstract, sections, declarations, references; hyphenated), styled tables/figures/
equations, declarations grid, hanging-indent references, and a sticky sidebar
(Contents, Article information with URN, How to cite, Paper statistics).
Responsive (sidebar stacks on mobile), accessible (skip link, focus rings,
ARIA labels), print stylesheet, reading-progress bar. Dark site colors
(#0b0e17 / #121827 / gold #f5a623). Any layout change is made in the central
generator, tested first on the test article, then synced to all 14 disciplines
with `python3 program/generate_projects.py`.

## SEO maximum + visibility beyond SEO (article page)
Canonical, citation_pdf_url, OG/Twitter, DC.*, citation_* and JSON-LD
(ScholarlyArticle + BreadcrumbList graph) always point at the discipline
site that hosts the article (never the d-fly showcase), meta description
50-160 chars, robots index/follow with max-snippet:-1, exactly one h1.
Visibility: Atom feed autodiscovery + sitemap link + PDF/LaTeX alternates
in the head, sitemap
with lastmod, Atom entries with summary/author/categories/PDF link, OAI
records with dc:subject/dc:description. Speed: system fonts only (no
webfont), minified inline CSS, deferred stats/game scripts, preconnect to
the statistics origin, lazy/async figures, content-visibility sections.
Accessibility: skip link, landmarks, labelled controls, 44px targets,
focus-visible, reduced-motion and forced-colors support, justified text.
The publication test fails closed on any of these.
