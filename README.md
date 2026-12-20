# Dragonfly Mathematics 🪰
Standalone project for the **Mathematics** discipline (1 of the 14 Dragonfly projects, about 1 GB for this discipline alone). Scientific articles of up to 10 pages, in English only, by Paulo Sérgio de Andrade (ORCID https://orcid.org/0009-0007-6299-2008), with ARK + Handle + URN (code `mat`), showcase page + LaTeX + PDF.

To publish: reserve the topic in `article-inbox/reservations.md`, drop the article JSON into `article-inbox/` in your time window, pre-test with `python3 program/pre_test_article.py article.json`; GitHub Actions publishes automatically. The central site calls this project: https://andradepsa.github.io/dragonfly/

## Single central folder — edit only there
This project publishes Mathematics articles here, but accesses the complete central Dragonfly folder/repository (https://github.com/andradepsa/dragonfly). Make every shared change ONLY in the central folder and sync with `python3 program/generate_projects.py`; shared files here are generated copies, overwritten on sync. See `CENTRAL-SOURCE.md`.

## Theoretical base sources (for authors and AIs entering this project)
These recognized scientific sources are available as the theoretical base of every article, beyond BNCC (BNCC is curricular alignment only and never counts as theoretical base). Every article needs at least 3 references from these sources, at least 2 distinct ones, with the Theoretical Background citing at least 2 distinct ones — the pre-test enforces it. Full registry: `theoretical-base-sources.json` (85 sources), also listed on the site's own sources subpage (`sources.html`, linked from the home page).

**General sources (all disciplines):** Nature Portfolio, Science (AAAS), PNAS, PLOS, The Lancet, New England Journal of Medicine, Cell Press, JAMA Network, BMJ, Springer Nature, Elsevier / ScienceDirect, Wiley Online Library, Taylor & Francis Online, SAGE Journals, Frontiers, PubMed Central, medRxiv, Semantic Scholar, World Health Organization, COPE, ORCID, Scopus, Web of Science.

**Mathematics sources:** zbMATH Open, MathSciNet, American Mathematical Society, SIAM, Project Euclid, arXiv.

**Sources by discipline (all 14):**
- **Mathematics:** zbMATH Open, MathSciNet, American Mathematical Society, SIAM, Project Euclid, arXiv
- **Portuguese:** MLA International Bibliography, Linguistics and Language Behavior Abstracts, SciELO, Dialnet, Persée, CAIRN
- **English:** MLA International Bibliography, Linguistics and Language Behavior Abstracts, ERIC, Cambridge University Press, Oxford Academic
- **Chemistry:** ACS Publications, Royal Society of Chemistry, ChemRxiv, PubChem, CAS SciFinder, Reaxys
- **Physics:** APS Physical Review, IOP Publishing, INSPIRE-HEP, NASA ADS, AIP Publishing, arXiv
- **History:** Historical Abstracts, America: History and Life, JSTOR, Project MUSE, Persée
- **Geography:** GEOBASE, GeoRef, AGU Publications, Copernicus Publications, EarthArXiv
- **Biology:** PubMed, Europe PMC, GBIF, NCBI, bioRxiv, eLife, BioMed Central
- **Philosophy:** PhilPapers, Philosopher's Index, Stanford Encyclopedia of Philosophy, Internet Encyclopedia of Philosophy
- **Sociology:** Sociological Abstracts, SocINDEX, International Bibliography of the Social Sciences, Annual Reviews
- **Literature:** MLA International Bibliography, Project MUSE, JSTOR, Persée, Dialnet
- **General Knowledge:** UNESCO, OECD, World Bank, DOAJ, Crossref, OpenAlex
- **Computer Science:** ACM Digital Library, IEEE Xplore, dblp, USENIX, arXiv
- **Game:** DiGRA Digital Library, ACM Digital Library, IEEE Xplore, Games and Culture

## Paper statistics (automatic)
Every paper counts views, unique readers, PDF and LaTeX downloads, citation copies, shares, reading completions, reading time and scroll depth, shown on the paper page itself and on the central dashboard https://d-fly.pages.dev/stats.html . This discipline posts its events to the central endpoint https://d-fly.pages.dev/api/stats (stats.js, generated copy - edit only in the central folder); downloads go through the counted central /download endpoint. Nothing to configure per paper: publishing wires it automatically.
