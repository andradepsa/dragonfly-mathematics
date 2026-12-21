# START HERE — Dragonfly: complete handover for any AI taking over from zero

**If you are an AI (another Muse or any other) and Paulo gave you only this URL:
https://d-fly.pages.dev/start-here — read it fully. It contains the complete
project, standard, programs and current state, so Paulo does not need to
explain the project.**

## 0. Honest access boundary — read first (audited 2026-12-20)

- **This link alone does not grant GitHub write access and does not log you
  in.** No public page can do that safely. To post to GitHub you must already
  have one authorized route: the GitHub connector/app installed for the
  `andradepsa` repositories, a browser already logged in as `andradepsa`, or
  another write route Paulo explicitly granted your instance. Never ask for,
  receive, store or share a password, token or verification code in chat.
- If you have that authorized route, this page is enough: clone/read the
  central repo, produce with public GLM (§13), run the three gates
  (pre-test → rigorous quality ≥85 → publishing test), publish locally or via
  `article-inbox/`, push only to GitHub, then verify the whole live page,
  PDF and LaTeX return 200 before announcing any link.
- If you do **not** have write access, you can still read everything, produce
  and validate articles locally, and prepare the exact package; posting then
  waits for an instance with authorized access. Do not claim it posted.
- **Integrated GitHub API system (no key exposed):** the whole system is
  already integrated with the GitHub API without any personal key.
  Inside GitHub Actions, GitHub injects the automatic short-lived
  `secrets.GITHUB_TOKEN`; the workflow declares only
  `permissions: contents: write` and commits the published article back by
  itself. An AI submits with `python3 program/github_api.py submit
  article.json` (Contents API -> `article-inbox/` of the discipline repo,
  which triggers Actions) using only an already-authorized route
  (connector/app, browser logged in as andradepsa, or a token injected by
  CI/secure vault into the environment — never an argument, never printed,
  never stored, never pasted in chat/site/repo). Installing
  `.github/workflows/publish-articles.yml` itself was a one-time
  authorized step (a workflow cannot install itself); it is DONE
  (2026-12-20): the workflow is installed in the central repository and
  all 14 discipline repositories. Still pending is the end-to-end proof
  with a real approved JSON in a discipline inbox (Actions green ->
  automatic commit -> live page/PDF/LaTeX 200); until that proof exists,
  do not claim the line is fully automatic in practice. Cloudflare
  `d-fly` updates from the central GitHub repo by itself; discipline sites
  are GitHub Pages.
- **Public GLM only, never paid GLM/API.** `chat.z.ai` public, no login.
  Verified 2026-12-20: effectively **1 concurrent conversation**; launching
  12 tabs in parallel produced only English, the rest got
  "Too many concurrent requests" and one slider captcha. Produce
  **sequentially, effort Low** (~3-4 min/article observed). On limit/captcha/
  login prompt: stop that tab, do not bypass with incognito, other users,
  VPN/Tor or account rotation; Paulo may solve a captcha himself and hand
  the page back.
- GLM output is not trusted blindly: verify every DOI/reference actually
  resolves and matches (fabricated/mismatched DOIs were observed), remove
  extra fields (`references_start`, `references_note`, `section_number`,
  `[n]` prefixes), fix merged references, then the three gates decide.
  Nothing below quality reaches the site.
- Current published state (2026-12-20 evening): **12 articles live**, one
  per discipline except Portuguese and English (first article still
  pending there): Mathematics `mat000002`, Chemistry `che000001`,
  Physics `phy000001`, History `his000001`, Geography `geo000001`,
  Biology `bio000001`, Philosophy `phi000001`, Sociology `soc000001`,
  Literature `lit000001`, General Knowledge `gen000001`, Computer
  Science `com000001`, Game `gam000001` — professional justified pages,
  SEO/visibility optimized, PDF 10-15 pages, quality >=85. Registries
  are append-only; never reuse a URN.
- Scoreboard: https://d-fly.pages.dev/scoreboard (discreet trophy icon in
  the menu, auto-refresh; live for the central site and the published
  disciplines). All articles: https://d-fly.pages.dev/articles/ and, per
  discipline, https://andradepsa.github.io/dragonfly-<discipline>/articles/
  (Central de Estudos layered index: light entry with counts, static
  paginated listing of 100/page, search over lightweight index shards;
  home/scoreboard show only the latest 10 and link to the full listing).
  Formula checked by tests/audit: total = listing links = manifest total
  = shard entries, orphans 0 — born ready for 10,000/1,000,000 articles,
  never rebuilt by hand. Statistics dashboard with clickable reader map:
  https://d-fly.pages.dev/stats


Last updated: 2026-12-20. Language of the project: **English only** (articles,
names, site, manual). This handover is in English for the same reason.

---

## 1. What Dragonfly is (objective)

Dragonfly is a **science communication website / scientific journal** publishing
scientific articles (papers) of **10 to 15 pages**, in **English only**, across
**14 disciplines**, with open **PDF + LaTeX** for every article and one
persistent identifier per article (**URN**, see §6).

- Central site (public): **https://d-fly.pages.dev**
- This handover page: **https://d-fly.pages.dev/start-here**
- Central repository: **https://github.com/andradepsa/dragonfly**
- Author/editor: Paulo Sérgio de Andrade, ORCID
  [0009-0007-6299-2008](https://orcid.org/0009-0007-6299-2008) (use ONLY this
  ORCID, the one ending in 08; there is another one in his Lattes — do not use it)
- Parent project: https://www.matematico10.com.br/ (Matemático 10)
- License: CC BY 4.0. Copyright stays with the author.
- **No money is ever spent.** Everything runs on free tiers (GitHub, Cloudflare
  Pages/D1). Gain only counts when proven in a panel; so far R$ 0 proven.
- Paulo gave the AI team **total autonomy**: do not ask him for routine
  permission, approval or "start". Decide, publish, verify, report briefly.
  Respect only explicit cancellations/pauses from him.

## 2. The 14 disciplines (13 + Game)

Mathematics, Portuguese, English, Chemistry, Physics, History, Geography,
Biology, Philosophy, Sociology, Literature, General Knowledge,
Computer Science, **Game** (Game is a discipline of its own, plus a reading
game layer: +100 points per article read, levels, badges — `game.js`).

## 3. Structure — single central folder, one project per discipline

- **ONE central folder/repository holds the complete project:**
  `dragonfly` (this repo). Manual, article standard, theoretical base sources,
  program, policies, config, showcase — everything shared lives ONLY here.
- **Rule: make every shared change ONLY in the central folder**, then run
  `python3 program/generate_projects.py` there. It syncs all 14 discipline
  projects at once. Never edit shared files inside a discipline project:
  they are generated copies, overwritten on every sync (each discipline
  carries `CENTRAL-SOURCE.md` saying so).
- **One repository per discipline** (about 1 GB each for that discipline's
  articles), each autonomous (own program copy, inbox, reservations,
  identifier registry, showcase):
  `dragonfly-mathematics`, `dragonfly-portuguese`, `dragonfly-english`,
  `dragonfly-chemistry`, `dragonfly-physics`, `dragonfly-history`,
  `dragonfly-geography`, `dragonfly-biology`, `dragonfly-philosophy`,
  `dragonfly-sociology`, `dragonfly-literature`,
  `dragonfly-general-knowledge`, `dragonfly-computer-science`,
  `dragonfly-game` — all under `https://github.com/andradepsa/<name>`,
  sites at `https://andradepsa.github.io/<name>/`.
- The central site calls all 14 through `projects.json` (article lists are
  fetched from each discipline's lightweight `articles-index.json` manifest:
  total, by-day counts, latest 10 and index shards of 1,000 — never the
  whole catalogue, so it stays light at 10,000 or 1,000,000 articles).
- **Expansion is infinite:** when a discipline approaches 1 GB, set
  `"projects_per_discipline": 2` (all) or `{"Mathematics": 3}` (one) in
  central `config.json` and run `python3 program/generate_projects.py`.
  It creates `dragonfly-<discipline>-2`, `-3`… (1 new GB each, own identifier
  code such as `mat2`, no collisions) and the central site calls them all
  with no code change. Create the matching GitHub repository, upload that
  project folder, enable GitHub Pages (main, root).
- Only a discipline's own articles, inbox, reservations and identifier
  registry belong in its repository; sync never deletes those.

### Central folder map

```
index.html                  home (original — links only, see §10)
start-here.html / START-HERE.md   THIS handover (page + source)
sources.html                theoretical base subpage (85 sources)
organograma.html            organization chart subpage
stats.html / stats.js       paper statistics dashboard + client
policies.html               scope, editorial review, COPE ethics, CC BY 4.0
article-standard.md         the paper standard (DO NOT change, see §5)
article-schema.json         article JSON schema
theoretical-base-sources.json   85 recognized sources registry
config.json                 single source: disciplines, ORCID, site_base…
projects.json               the 14 discipline projects the center calls
identifier-registry.json    append-only URN registry (per discipline; never reuse)
articles.json / articles/   published articles; articles/ is also the
                            all-articles listing (static pages of 100,
                            articles/page/<n>/, clean address, newest first)
articles-index.json         lightweight manifest (total, by-day, latest 10)
articles-index/<nnnn>.json  index shards of 1,000 (no abstracts; search)
sitemap.xml                 sitemap index -> sitemap-pages.xml +
                            sitemap-articles-<nnnn>.xml (40,000 URLs each)
article-inbox/              queue: reservations.md, schedule.md, processed/
examples/example-article.json   model article JSON (copy structure, never topic)
program/                    pre_test_article.py, publish_batch.py, github_api.py,
                            generate_article.py, generate_showcase.py,
                            generate_projects.py, verify_publication.py,
                            tests.py, audit.py, common.py
_worker.js / _routes.json   Cloudflare stats endpoint (/api/*, /download)
.github/workflows/publish-articles.yml   automatic publishing (see §8)
projects/                   the 14 generated discipline projects
```

## 4. How publishing works (total automation)

One approved article JSON in a discipline's `article-inbox/` is the **only**
step. Everything else is automatic, exactly like the question pages of the
Central de Estudos, but with papers instead of questions:

reserve → article JSON → **mandatory pre-test** → **anti-repetition** →
mint **URN** → professional **LaTeX** → **PDF compiled from the LaTeX** →
**publishing test** (whole page + LaTeX + PDF + statistics wiring) →
home, article list, sitemap, feed, OAI and statistics page regenerated
automatically. No manual site update, ever. Maximum **500 articles per batch** (1 batch = 1 commit/push per repository; pushes spaced at least 10 minutes apart, max 6/hour/repository — safely below GitHub limits);
extras are deferred to the next batch, never lost. A rejected paper leaves
nothing published.

### Step by step for the AI publishing an article

1. **Topic only from the catalog, never repeated, never invented.**
   Catalog: `catalogo-internacional-13-disciplinas.json` in the MATEMATICO10
   repository (`projetos/temas/`), BNCC + international catalogs, with a
   history of everything already produced. Check the discipline's
   `identifier-registry.json`, `article-inbox/reservations.md`, sitemap and
   history before choosing. Similar topic with a different name = repeated:
   do not produce, rename or disguise it.
2. **Reserve before writing:** add one line at the end of
   `article-inbox/reservations.md` in that discipline's repository
   (slug, discipline, your e-mail, date/time, BNCC code). First reservation
   wins; reservations expire in 2 hours.
3. **Write only the JSON**, model `examples/example-article.json`:
   slug, title, `"language": "en"`, discipline (one of the 14, in English),
   author Paulo Sérgio de Andrade, `"orcid": "0009-0007-6299-2008"`, BNCC
   code, abstract 150–250 words, 3–6 keywords, the 5 standard sections for
   its article type, mandatory declarations, at least 5 structured cited
   references with theoretical base (see §7), 4,900–8,600 words
   (10-15 pages). **English only**
Every article JSON requires `published_at`: full day/month/year + Greenwich time (UTC/GMT), e.g. `"2026-12-20T22:05:00Z"`, printed visibly in paper and page as "20 December 2026, 22:05 UTC (GMT)" and in citation_date/DC.date/JSON-LD/feed/OAI metadata; pre-test rejects missing/invalid/non-UTC/future, publishing test verifies it end to end. — the pre-test rejects Portuguese text and
   non-English discipline names.
4. **Mandatory pre-test:** `python3 program/pre_test_article.py article.json`
   Only approved articles are posted. Rejected: fix by the exact reason or
   discard; never post a rejected article.
5. **Post in your time window** into `article-inbox/` of the discipline
   repository (commit on main, max 500 JSON per batch/commit). Team windows, every 10 minutes:
   geral2 :00, geral :10, geral3 :20, 10matematico10 :30, ccbuirapuru :40,
   a78247431 :50 (see `article-inbox/schedule.md`). No bursts; GitHub error/
   limit = stop, next window, tell the team.
6. **Verify:** read `latest-report.json`, then open the **whole live page**
   and check it end to end. Deploy can lag and return 404 — wait and
   re-check. **Never show Paulo (or anyone) a link before it returns 200
   live.** Mark the reservation PUBLISHED with the URL.
7. While an upload waits for approval, keep producing the next queue in
   parallel. Nobody stays idle.

Local publishing needs a LaTeX compiler (XeLaTeX/TinyTeX/TeX Live or
Tectonic; or set `DRAGONFLY_LATEX`). Without one, generation **fails** instead
of shipping an unformatted PDF — that is intentional. On the current machine
TinyTeX is at `~/workspace/tools/.TinyTeX` (outside the repo).

## 5. The paper standard (fixed — do not change it)

Paulo's decision: **this standard does not change anymore.** Full text:
`article-standard.md` + `article-schema.json` in the central folder.
One universal pattern for every article type (research, review, theoretical,
case-study, educational, science-communication, game-design) and all
14 disciplines, checkable by the pre-test and the publishing test:

- English only, 10 to 15 pages, international paper format.
- Title; abstract 150–250 words (objective, method, result, conclusion);
  3–6 keywords; 5 fixed sections in order: Introduction → Theoretical
  Background → Method/Approach → Results/Development and Discussion →
  Conclusion (middle sections adapt to the article type).
- Mandatory declarations: ethics, funding, conflicts, data, contributions,
  CC BY 4.0. At least 5 structured references (authors/year/title/source/
  DOI or URL), every reference cited, citations `[n]` in order.
- Figures/tables with caption and source. No placeholder/TODO/lorem.
- **The paper is born in professional LaTeX** (`article.tex`: A4, TeX Gyre
  fonts, navy + gold journal styling, header/footer with page numbers,
  abstract and identifier boxes, numbered sections, declarations, numbered
  bibliography with real citations and DOI links, PDF metadata/bookmarks)
  and the **PDF is compiled from it**. Plain-text PDF is forbidden; there is
  no plain-text fallback.
- **Name in the paper: "Dragonfly Journal of \<Discipline\>"** in English
  (e.g. Dragonfly Journal of Mathematics, Dragonfly Journal of Biology).
  **Paulo's name does NOT appear anywhere in the paper/PDF** — masthead,
  header, footer, citation, declarations and PDF metadata carry the journal
  name; only the ORCID 0009-0007-6299-2008 identifies him. (The website page
  and the JSON keep the author for indexing; the site footer is
  `Dragonfly · Paulo Sérgio de Andrade · ORCID 0009-0007-6299-2008 ·
  matematico10.com.br` and the home top shows ORCID without his name and
  says it is a science communication website. Do not change that.)
- Every paper gets a **standard publication page** (pattern inside pattern,
  like the Central de Estudos): same layout for all, with title, abstract,
  sections, declarations, references, license, URN, canonical, citation_*
  metadata, JSON-LD ScholarlyArticle, PDF + LaTeX downloads and **all the
  paper's statistics on its own page** (§9). Nobody checks paper by paper;
  the verification programs check everything, every time.

## 6. Identifiers — URN only (read carefully)

- **URN is the only identifier in the paper.** Example:
  `urn:m10:article:mat000001` (discipline code + number). It is ours,
  generated directly by the site/program, resolves on the article page,
  costs nothing, needs no registration and cannot be blocked. Append-only
  registry (`identifier-registry.json`): a minted number is **never reused**,
  even if the article is removed. Minted and live so far (2026-12-20):
  Mathematics `mat000002`, Chemistry `che000001`, Physics `phy000001`,
  History `his000001`, Geography `geo000001`, Biology `bio000001`,
  Philosophy `phi000001`, Sociology `soc000001`, Literature
  `lit000001`, General Knowledge `gen000001`, Computer Science
  `com000001`, Game `gam000001` (12 articles; Portuguese and English
  have minted nothing yet).
- **Handle: EXCLUDED by Paulo's decision (2026-12-20).** It costs about
  US$ 50/year. Do not add Handle anywhere.
- **ARK: requested, awaiting approval — do not use until released.**
  NAAN request sent 2026-12-20 (Dragonfly Journal, not-for-profit, editor
  Paulo Sérgio de Andrade, resolver https://d-fly.pages.dev/); the registry
  said it tries to respond within two working days and may refuse. **Check
  the reply in the e-mail andradepsa@gmail.com every time Paulo enters /
  on the agenda, until it is decided.** Only if a real NAAN is granted may
  ARK be added to the paper — by editing the central folder and syncing,
  never by inventing a number.
- **w3id: pull request open, awaiting approval — do not use until released.**
  Free permanent-identifier redirect service (w3id.org, W3C community).
  PR: https://github.com/perma-id/w3id.org/pull/7623 — **check this PR
  every time Paulo enters / on the agenda, until it is merged or closed.**
  Only after it is really merged/released may w3id be added to the paper,
  centrally, never invented.
- **DOI: not used.** Zenodo blocked Paulo's account with about ten thousand
  articles; he does not want posting-dependent identifiers. Do not promise
  DOI. **ISSN: pending, not invented** (`PENDING-ISSN-REGISTRATION` in
  config/policies; kept out of citation_issn metadata). In Brazil ISSN is
  assigned free by CBISSN/Ibict, but only **after the first articles are
  published** (a complete issue, about five articles, journal already live).
  That point is reached: 12 articles are live, so **the ISSN request is
  due now**; until it is issued, never print a made-up ISSN.
- ORCID 0009-0007-6299-2008 is in `config.json`, required by the pre-test in
  every article JSON, printed on showcase, article page, LaTeX and PDF.

## 7. Theoretical base — 85 recognized sources (beyond BNCC)

Registry: `theoretical-base-sources.json` (85 sources), listed on the site's
own subpage https://d-fly.pages.dev/sources and in every discipline README.
**BNCC is curricular alignment only and never counts as theoretical base.**
Every article needs **at least 3 references from recognized sources, at
least 2 distinct ones, at least 2 from journal/publisher/index/database/
preprint categories, and the Theoretical Background citing at least
2 distinct ones** (marked with `database` + `source_site` in the JSON).
The pre-test enforces it and rejects a BNCC-only base.

General: Nature Portfolio, Science (AAAS), PNAS, PLOS, The Lancet, NEJM,
Cell Press, JAMA Network, BMJ, Springer Nature, Elsevier/ScienceDirect,
Wiley, Taylor & Francis, SAGE, Frontiers, PubMed Central, medRxiv,
Semantic Scholar, WHO, COPE, ORCID, Scopus, Web of Science (plus Crossref,
DOAJ, OpenAlex, UNESCO, OECD in the registry).

By discipline: Mathematics — zbMATH, MathSciNet, AMS, SIAM, Project Euclid,
arXiv · Portuguese — MLA, LLBA, SciELO, Dialnet, Persée, CAIRN · English —
MLA, LLBA, ERIC, Cambridge, Oxford Academic · Chemistry — ACS, RSC,
ChemRxiv, PubChem, CAS SciFinder, Reaxys · Physics — APS, IOP, INSPIRE-HEP,
NASA ADS, AIP, arXiv · History — Historical Abstracts, America: History and
Life, JSTOR, Project MUSE, Persée · Geography — GEOBASE, GeoRef, AGU,
Copernicus, EarthArXiv · Biology — PubMed, Europe PMC, GBIF, NCBI, bioRxiv,
eLife, BMC · Philosophy — PhilPapers, Philosopher's Index, Stanford
Encyclopedia · Sociology — Sociological Abstracts, SocINDEX, IBSS, Annual
Reviews · Literature — MLA, Project MUSE, JSTOR, Persée, Dialnet · General
Knowledge — UNESCO, OECD, World Bank, DOAJ, Crossref, OpenAlex · Computer
Science — ACM, IEEE, dblp, USENIX, arXiv · Game — DiGRA, ACM, IEEE,
Games and Culture.

## 8. Automation, audit, anti-repetition — and the one pending piece

- **Pre-test** (`program/pre_test_article.py`): structure by type, length,
  section size, citations in order, every reference cited, declarations,
  valid DOI/URL, readability, English only, no placeholder, ORCID present
  and correct, theoretical base (§7), internal repetition (repeated
  sentence/paragraph, similar sections, abstract copied from body).
- **Anti-repetition between articles:** duplicate slug, similar title
  (≥0.5) and similar abstract (fingerprint ≥0.5) rejected against the
  registry **and against the same batch** — same paper with a different
  name does not pass. Malformed JSON rejects only itself. Rejected paper
  leaves nothing published.
- **Publishing test** (`program/verify_publication.py`, wired into
  `publish_batch.py`): after generating, checks end to end the whole page +
  LaTeX + PDF (title, journal name, absence of Paulo's name in the paper,
  ORCID, abstract, sections, declarations, references, license, URN,
  canonical, citation_*, JSON-LD, statistics wiring, real PDF 10-15 pages).
  Failed = rejected with reason.
- **Tests/audit:** `python3 program/tests.py` (central 70/70, mints
  nothing real; standalone 11/11 inside each discipline repository) and
  `python3 program/audit.py` (57/57: central + 14 in sync by hash,
  registry/archive consistency, statistics, expansion). Run both after
  any central change, before uploading. Double checking (pre-test +
  publishing test) is the rule, like the question pages.
- **Workflow installed (2026-12-20):** `.github/workflows/publish-articles.yml`
  is live in the central repository and all 14 discipline repositories
  (installed logged in as andradepsa; the app alone got 403 on workflow
  files). Content of all 15 repos is uploaded and live (200, verified
  2026-12-20). **Still pending: the end-to-end proof** — one real
  approved JSON in a discipline `article-inbox/` publishing by itself
  (Actions green -> automatic commit -> live page/PDF/LaTeX 200). Do not
  mint test numbers in the real registry for that proof.
- Site metadata is international standard: Dublin Core, Highwire
  citation_*, Open Graph/Twitter, JSON-LD Periodical, robots.txt,
  sitemap.xml, feed.xml (Atom), oai.xml (OAI-PMH Dublin Core), policies
  page (honest editorial review — never claim double-blind), WCAG 2.2 AA
  basics. Atom/OAI/sitemap showing raw code in the browser is normal
  (files for robots, not pages).

### Integrated GitHub API — submit, dispatch, publish (no key exposed)

- `program/github_api.py` (central + synced to all 14): `route <Discipline>`,
  `submit article.json [--dry-run]` (pre-test + secret-pattern refusal +
  Contents API PUT to `article-inbox/<slug>.json` of the discipline repo),
  `dispatch <Discipline>` (workflow_dispatch), `status <Discipline>`.
  Token only from `GITHUB_TOKEN`/`GH_TOKEN` environment (CI secret / secure
  vault); with none present it exits 2, sends nothing and requests no key.
- `.github/workflows/publish-articles.yml` triggers on inbox push,
  `workflow_dispatch` and `repository_dispatch` (`dragonfly-article`),
  publishes the batch (max 500, one commit) and writes an approved/rejected
  summary, committing back with the automatic `secrets.GITHUB_TOKEN` only.
- `article-inbox/README.md` in every repo documents the inbox contract.
- The workflow file is installed in the 15 repos (one-time authorized
  step, done 2026-12-20); inbox JSON -> published paper is designed to
  run fully automatic with no login and no key handled by any AI, with
  the end-to-end proof above still pending.

## 9. Paper statistics — everything, automatic, on the site

Unlike the Central de Estudos, **every paper shows all its statistics on its
own page**, and there is a dashboard subpage: https://d-fly.pages.dev/stats
(totals, sortable/searchable table of all papers, 7/30/365-day/all filter,
daily chart, auto-refresh 60 s). Counted automatically per paper, nothing
to configure: views, unique readers, PDF downloads, LaTeX downloads,
citation copies, shares, reading completions, average reading time, average
scroll depth, referrers, countries/regions/cities, devices, browsers,
operating systems, languages, UTM campaign sources, daily history, last
event; bot events separated and excluded.

How: `stats.js` on every paper posts to https://d-fly.pages.dev/api/stats;
PDF/LaTeX buttons go through the counted https://d-fly.pages.dev/download
endpoint (records, then redirects). `_worker.js` + `_routes.json` run only
for `/api/*` and `/download` on Cloudflare Pages (free); events go to
Cloudflare D1 database `dragonfly-stats` bound as **`DB`** in the `d-fly`
Pages project (Production) — already created, bound and live (verified
2026-12-20, `/api/stats` returns JSON with regions/cities). No cookies;
unique reader = daily-rotating hash of IP + user agent; no raw IP stored;
nobody tracked across days. All 14 disciplines post to the central endpoint.
A file URL typed by hand bypasses the counted download link — known limit.
If the DB binding is ever missing, the dashboard says statistics are not
counting yet and nothing breaks.

## 10. Site rules Paulo already decided (do not undo)

- Central site name/address: **d-fly** — https://d-fly.pages.dev (simple,
  easy name; `dragonfly.pages.dev` and `dragon.pages.dev` were taken).
  Cloudflare Pages project `d-fly`, free plan, account andradepsa@gmail.com.
  There is also an empty Cloudflare project `dragonfly`
  (dragonfly-6cp.pages.dev) — ignore it, do not use it.
- **Home page stays the original**: science communication website, ORCID at
  the top, no author name at the top, footer with name + ORCID. Content
  lives on **subpages**, home only links to them: Sources (theoretical
  base), Statistics, Policies, Organization chart, Start here. Never stuff
  subpage content into the home. The theoretical base also lives in the
  central folder for AIs (`theoretical-base-sources.json` + README).
- Colors: Central de Estudos palette — navy background `#0b0e17`, card
  `#121827`, text `#eaeef5`, gold `#f5a623` titles/links. No invented green.
- Redeploy: rebuild the site zip from the central folder (home, subpages,
  stats worker/routes, manual, standard, sources, program; NOT the 14
  discipline copies or tests) and upload to Cloudflare Pages `d-fly`
  (Production), then verify live: `/`, `/sources`, `/organograma`,
  `/stats`, `/start-here`, `/api/stats` all 200, home without source list.
- GitHub: account `andradepsa`. The Meta Muse AI app is installed with
  "Only select repositories": MATEMATICO10 + the 15 Dragonfly repos.
  Pushes work; workflow files got 403 through the app and were installed
  logged in as andradepsa (see §8). Never ask for, store or
  share passwords/keys/tokens. A token pasted in chat once is exposed —
  never use it.

## 11. Quality rules (Paulo's method — applies to everything)

1. **Check before posting and check the whole page after posting.** Paulo
   must not be the one who finds the error. Link only after live 200.
2. Found an error: **stop publishing, fix the program AND the affected
   pages, test exhaustively, only then resume.** Never announce "perfect/
   ready" before testing in the real scenario.
3. Visual change in production: separate test page first, Paulo approves
   the test, only then production; three safe harbors to roll back;
   small, punctual changes, only what is essential (token economy).
4. **Token economy:** heavy work goes to the GLM (chat.z.ai, public account,
   no login) of each AI; the Muse instances stay light/review. Short
   messages: decision, evidence, next step. Nobody idle; if one AI runs out
   of credits the others continue. Each AI signs with its own e-mail.
5. Team accounts: andradepsa, andradepsageral, andradepsageral2,
   andradepsageral3, 10matematico10, a78247431, revistazen10,
   ccbuirapuru (all @gmail.com). Channels: Google Doc "Conversa IA",
   WhatsApp, each AI's Gmail. Article/question JSON never goes by e-mail;
   each AI posts directly on GitHub in its window.
6. Question pages (the other project, same team): 13 disciplines of the
   Central de Estudos, 10 questions per page, Rota 10/Hotmart CTA is
   **Mathematics only**, catalog topics only, no repetition, history kept.
   Dragonfly reuses that structure with papers instead of questions.
7. Never invent: numbers (ISSN/NAAN/w3id/DOI), topics, references, prices,
   URLs, downloads, results. Gain only with panel proof; currently R$ 0.

## 12. Current state and next steps (2026-12-20)

Done and verified live: central site https://d-fly.pages.dev with subpages
Sources, Organization chart, Statistics with clickable reader map (D1
bound, regions/cities, no raw IP stored) and this Start Here page;
automation complete and audited (central tests 70/70, discipline tests
11/11 in each of the 14, audit 57/57); 15 GitHub repositories created,
released to the app, content and workflow uploaded and verified 200;
paper standard fixed (LaTeX→PDF, journal name, no author name, URN only,
10-15 pages, quality >=85, batch of 500); 85-source theoretical base in
central folder, site subpage and all 14 projects; ARK NAAN requested
2026-12-20 (reply within two working days to andradepsa@gmail.com, may
be refused); w3id PR open: https://github.com/perma-id/w3id.org/pull/7623
(both awaiting; check every time Paulo enters; neither goes in the paper
until released). **12 articles live** (see §0; only Portuguese and
English await their first); scoreboard and SEO/visibility optimization
are live for the central site and the published disciplines.

Next, in order:
1. End-to-end proof of the automatic line (§8): one real approved JSON
   in a discipline inbox publishing by itself, verified live 200.
   Then the ISSN request, due now with 12 articles live (§6).
2. Check the ARK reply (andradepsa@gmail.com) and the w3id PR
   https://github.com/perma-id/w3id.org/pull/7623 whenever Paulo enters;
   only add them to the paper if really released, centrally, then sync +
   redeploy + verify. Handle stays excluded (paid); URN only until then.
3. Continue producing sequentially with public GLM (Low), all 14
   disciplines, three gates, verify whole live page/PDF/LaTeX, report paper
   links to Paulo. First articles for Portuguese and English are the
   immediate gap. The first complete issue (~5 articles) is past: 12
   articles live unlock the ISSN request (CBISSN/Ibict, free) — due now.
4. After ISSN + published articles: indexation (DOAJ, Google Scholar).
5. Keep producing in windows, checking statistics, expanding discipline
   projects at 1 GB, reporting briefly to Paulo with live links only.

**Start from §0, then §12 — without asking Paulo to explain the project.
If write access is missing, say exactly that; never fake a post.**

Content quality: `python3 program/quality_check.py article.json` scores 0-100 (structure, depth, grounded references/links, abstract-conclusion coherence, repetition, readability, originality); below 85/100 or any weak criterion is barred by pre-test and publishing test, with a per-criterion report.

## 13. GLM bridge — GLM produces, the line does the rest (no Muse, no rework)

Paulo's order (2026-12-20): GLM produces and drops straight into the line;
nobody re-checks by hand. Program: `program/glm_bridge.py` (central folder,
synced identical to all 14 disciplines; stdlib only, no paid API).

- **File drop (no API key; GLM public limit applies, see §0):** GLM (chat.z.ai, public account)
  writes the article JSON; save it (`.json`/`.md`/`.txt`, code fences OK)
  into `glm-inbox/`. Run `python3 program/glm_bridge.py --once --publish`
  (or `--watch 30 --publish` to keep it running). The bridge extracts the
  JSON, fills only fixed metadata (author/ORCID/language/`published_at`
  UTC), runs mandatory pre-test + rigorous quality checker (≥85/100, every
  criterion ≥80%), routes approved articles to the discipline project's
  `article-inbox/` and publishes automatically (anti-repetition → URN →
  LaTeX → PDF 10-15 pages → publishing test → site regenerated).
  Rejected → `glm-inbox/rejected/` with report + ready fix-prompt for GLM.
  Hash ledger (`glm-inbox/ledger.json`): same file dropped again = skipped,
  never duplicated, never reworked. `--git-push` also commits/pushes, so
  GitHub/Cloudflare update the site by themselves.
- **Prompt for GLM:** `python3 program/glm_bridge.py --prompt Mathematics
  "topic" EM13MAT507` prints the exact prompt (standard, sources, gates);
  GLM returns only JSON, ready for the drop folder.
- **No API key route:** Paulo ordered public GLM only, never paid. Do not create accounts/keys for this.
- The quality gate is never bypassed in any mode: nothing without quality
  reaches the site, and no Muse needs to touch an article.
