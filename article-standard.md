# Dragonfly Article Standard — one pattern for every article type

Planning first, automation second. No article enters the automation until it
matches this standard; the pre-test enforces it before posting and the
publishing test enforces it again after generation, end to end, exactly like
the question pages (pre-test -> publish -> verify the whole page).

## Article types (same skeleton, type-specific middle)
`research` · `review` · `theoretical` · `case-study` · `educational` ·
`science-communication` · `game-design`

## Universal skeleton (international paper format, English only, <=10 pages)
1. Title (30-160 chars, informative, no clickbait)
2. Journal name in the paper: **Dragonfly Journal of <Discipline>** in English
   (e.g. Dragonfly Journal of Mathematics). **No author name anywhere in the
   paper/PDF** — masthead, title block, header, footer, citation, declarations
   and PDF metadata carry the journal name; only the ORCID
   0009-0007-6299-2008 identifies the author in the paper. (The showcase page
   and the article JSON keep the author name for indexing.)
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
- Total 1,000-4,500 words (about 2.2-10 pages); each section >=120 words
- English only (Portuguese markers rejected); no placeholder/TODO/lorem
- No repeated sentences, no duplicate paragraphs, no near-duplicate sections
  (shingle similarity), abstract not copied from the body
- Every section except Conclusion carries at least one citation [n]
- Sentences readable: average <=35 words, none over 60 words
- Slug, discipline (one of the 14, English), author and ORCID exact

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
  and <=10 pages
- Whole page checked: title, author, ORCID, abstract, keywords, all sections,
  declarations, references, license, ARK + Handle + URN, canonical,
  citation_* meta, JSON-LD ScholarlyArticle, game button, no placeholder,
  no Portuguese markers, footer intact
- LaTeX carries journal name/title/ORCID/identifiers/abstract/keywords/
  sections/declarations/references and no author name
- Failure = article rejected in latest-report.json, nothing minted as final
  in test mode; in production the batch report names the exact failure

Identifiers: URN ready; ARK NAAN and Handle prefix still pending registration
(never invented). ISSN pending. Nothing here claims peer review we do not do.
