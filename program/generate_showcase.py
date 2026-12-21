#!/usr/bin/env python3
"""Regenerate showcase to international scholarly-publishing standard.

Emits index.html + scoreboard.html + sources.html (theoretical base subpage) + policies.html + robots.txt + sitemap.xml + oai.xml
(OAI-PMH Identify/ListRecords, Dublin Core) + feed.xml (Atom).
Metadata: Dublin Core, Highwire citation_*, Open Graph, JSON-LD
(schema.org Periodical). No invented registrations: ISSN stays marked pending until really registered.
English only.
"""
import json, html, datetime, re, math, shutil
from common import R, CFG

arts = []
if (R / "articles.json").exists():
    arts = json.loads((R / "articles.json").read_text(encoding="utf-8"))
name = CFG.get("project", "Dragonfly")
base = CFG["site_base"].rstrip("/") + "/"
orcid = CFG["author_orcid"]; orcid_url = CFG["author_orcid_url"]
issn = CFG.get("issn", "PENDING-ISSN-REGISTRATION")
license_url = CFG.get("license_url", "https://creativecommons.org/licenses/by/4.0/")
license_name = CFG.get("license", "CC BY 4.0")
desc = (f"{name}: a science communication website with scientific articles of "
        "10 to 15 pages across 14 disciplines, in English, with URN, "
        "open PDF and LaTeX.")
def _long_date(a):
    v=str(a.get("published_long") or "")
    if v: return v
    iso=str(a.get("published_at") or "")
    try:
        dt=datetime.datetime.fromisoformat(iso.replace("Z","+00:00"))
        return f"{dt.day} {dt.strftime('%B')} {dt.year}, {dt:%H:%M} UTC (GMT)"
    except ValueError:
        return ""
# Central showcase aggregates every discipline project present locally, so the
# static HTML (search robots / no-JavaScript readers) lists the real articles;
# the script below still refreshes it live. A discipline showcase lists only
# its own articles, where "none yet" can be the truth (Portuguese/English).
_is_central = bool(CFG.get("projects"))
_all_arts = [dict(a, _base="") for a in arts]
if _is_central:
    for _p in CFG["projects"]:
        _f = R / "projects" / _p["repository"] / "articles.json"
        if _f.exists():
            try:
                _all_arts += [dict(a, _base=_p["url"]) for a in json.loads(_f.read_text(encoding="utf-8"))]
            except (ValueError, OSError):
                pass
_all_arts.sort(key=lambda a: str(a.get("published_at", "")), reverse=True)
# All-articles listing (Central de Estudos layered-index pattern): light entry
# with counts + paginated per-discipline listing, born ready for 10k/1M papers.
# Static pages of 100 (SEO/no-JS), lightweight index shards of 1000 (no
# abstracts) so home/scoreboard fetch only a manifest + latest, never all.
LIST_PAGE_SIZE = 100
INDEX_SHARD_SIZE = 1000
_listing = _all_arts  # central: every discipline; discipline repo: only its own
_listing_total = len(_listing)
_listing_pages = max(1, math.ceil(_listing_total / LIST_PAGE_SIZE))
_disc_name = CFG.get("discipline") or ""
_listing_title = f"All {_disc_name} articles" if _disc_name else "All articles"
def _light(a):
    return {k: a.get(k, "") for k in
            ("slug","title","discipline","published_at","published_long","urn","article_type")}
cards = "".join(
    f'<li><a href="{a.get("_base","")}articles/{a.get("slug","")}/">{html.escape(a.get("title",""))}</a>'
    f' — Dragonfly {html.escape(a.get("discipline",""))}'
    + (f' · Published <time datetime="{html.escape(str(a.get("published_at","")))}">{html.escape(_long_date(a))}</time>' if a.get("published_at") else "")
    + '</li>' for a in _all_arts[:10]
) or ("<li>Loading articles…</li>" if _is_central else
      "<li>No articles published yet. First batch in preparation.</li>")
disc = "".join(f'<li><a href="{p["url"]}">Dragonfly {html.escape(p["discipline"])}</a></li>'
               for p in CFG.get("projects", [])) or \
       "".join(f"<li>Dragonfly {html.escape(d)}</li>" for d in CFG["disciplines"])

ld = {
    "@context": "https://schema.org", "@type": "Periodical",
    "name": name, "url": base, "description": desc, "inLanguage": "en",
    "isAccessibleForFree": True, "license": license_url,
    "publisher": {"@type": "Person", "@id": orcid_url, "sameAs": orcid_url,
                  "url": "https://www.matematico10.com.br/"},
    "hasPart": [{"@type": "WebSite", "name": p["name"], "url": p["url"]}
                for p in CFG.get("projects", [])],
}
if not issn.startswith("PENDING"):
    ld["issn"] = issn

head_extra = f"""<meta name="robots" content="index,follow">
<meta name="author" content="{orcid_url}">
<link rel="license" href="{license_url}">
<link rel="alternate" type="application/atom+xml" title="{name} articles" href="feed.xml">
<link rel="sitemap" type="application/xml" href="sitemap.xml">
<meta name="DC.title" content="{name} — Science Communication and Scientific Articles">
<meta name="DC.creator" content="{orcid_url}">
<meta name="DC.subject" content="science communication; scientific articles; open access">
<meta name="DC.description" content="{desc}">
<meta name="DC.publisher" content="{orcid_url}">
<meta name="DC.type" content="Periodical">
<meta name="DC.format" content="text/html">
<meta name="DC.identifier" content="{base}">
<meta name="DC.language" content="en">
<meta name="DC.rights" content="{license_name} {license_url}">
<meta name="citation_journal_title" content="{name}">
<meta name="citation_language" content="en">{'' if issn.startswith('PENDING') else chr(10)+f'<meta name="citation_issn" content="{issn}">'}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{name}">
<meta property="og:title" content="{name} — Science Communication and Scientific Articles">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{name}">
<meta name="twitter:description" content="{desc}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>"""

CSS = (":root{--bg:#0b0e17;--card:#121827;--text:#eaeef5;--muted:#a8b6cc;--gold:#f5a623;"
       "--gold-d:#c47b10;--gold-hi:#ffc857;--border:rgba(255,255,255,.07);"
       "--shadow:0 8px 24px rgba(0,0,0,.45)}*{box-sizing:border-box}"
       "body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:var(--bg);"
       "color:var(--text);max-width:860px;margin:auto;padding:24px;line-height:1.6}"
       "header,footer{background:var(--card);border:1px solid var(--border);border-radius:16px;"
       "box-shadow:var(--shadow);padding:20px 24px}h1{color:var(--gold);margin-top:0}"
       "h2{color:var(--gold-hi)}a{color:var(--gold)}a:hover{color:var(--gold-hi)}"
       "a:focus-visible{outline:3px solid var(--gold-hi);outline-offset:2px}"
       "footer{color:var(--muted);margin-top:32px}.grid{columns:2;padding-left:20px}"
       ".grid li{margin:6px 0}nav{margin:16px 0}nav a{margin-right:16px}"
       ".skip{position:absolute;left:-9999px}.skip:focus{position:static}"
       "@media(max-width:560px){.grid{columns:1}}"
       "@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}")

# Theoretical base sources, visible to every author/AI entering the project.
# Generated from the registry itself, so page and pre-test never disagree.
_src_file = R / "theoretical-base-sources.json"
if _src_file.exists():
    _reg = json.loads(_src_file.read_text(encoding="utf-8"))
    _general = [s["name"] for s in _reg["sources"] if "*" in s.get("disciplines", [])]
    _by_disc = "".join(
        f"<li><strong>{html.escape(d)}:</strong> {html.escape(', '.join(v))}</li>"
        for d, v in _reg.get("discipline_bases", {}).items())
    sources_html = (
        '<h2 id="theoretical-base-sources">Theoretical base sources</h2>'
        '<p><strong>For authors and AIs entering this project:</strong> these are the '
        'recognized scientific sources available as the theoretical base of every '
        'article, beyond BNCC (BNCC is curricular alignment only and never counts '
        'as theoretical base). Every article needs at least 3 references from these '
        'sources, at least 2 distinct ones, with the Theoretical Background citing '
        'at least 2 distinct ones — the pre-test enforces it. Full registry: '
        f'<a href="theoretical-base-sources.json">theoretical-base-sources.json</a> '
        f'({len(_reg["sources"])} sources).</p>'
        f'<p><strong>General sources (all disciplines):</strong> '
        f'{html.escape(", ".join(_general))}.</p>'
        f'<p><strong>Sources by discipline:</strong></p><ul>{_by_disc}</ul>')
else:
    sources_html = ""

footer = (f"<footer>{name} · Paulo Sérgio de Andrade · ORCID "
          f'<a href="{orcid_url}">{orcid}</a> · '
          f'<a href="https://www.matematico10.com.br/">matematico10.com.br</a></footer>')
nav = ('<nav aria-label="Site"><a href="./">Home</a><a href="articles/">All articles</a><a href="scoreboard.html" aria-label="Scoreboard" title="Scoreboard">🏆</a><a href="start-here.html">Start here</a><a href="sources.html">Sources</a><a href="stats.html">Statistics</a><a href="policies.html">Policies</a><a href="organograma.html">Organization chart</a>'
       '<a href="feed.xml">Atom feed</a><a href="oai.xml">OAI-PMH</a>'
       '<a href="sitemap.xml">Sitemap</a></nav>')

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} — Science Communication and Scientific Articles</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}">
<meta name="theme-color" content="#0b0e17">
{head_extra}
<style>{CSS}</style></head>
<body><a class="skip" href="#main">Skip to main content</a><header><h1>🪰 {name}</h1><p><strong>A science communication website</strong> with scientific articles of 10 to 15 pages, across 14 disciplines, in English (ORCID <a href="{orcid_url}">{orcid}</a>). Every article carries one persistent identifier — <strong>URN</strong> — with open PDF and LaTeX files.</p></header>
{nav}<main id="main">
<div id="dg-score" aria-live="polite"></div><script src="game.js"></script>
<h2>🎮 Game</h2><p>Every article you read is a mission: <strong>+100 points</strong>, level up and earn badges — first article, 10 articles and all 14 disciplines.</p>
<h2>Disciplines</h2><ul class="grid">{disc}</ul>
<h2>Latest articles</h2><ul id="dg-articles">{cards}</ul><p><a href="articles/">All articles ({_listing_total}) →</a></p><script>function dgEsc(s){{return String(s||"").replace(/[&<>"]/g,function(c){{return{{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]}})}}fetch("projects.json").then(r=>r.json()).then(ps=>Promise.all(ps.map(p=>fetch(p.articles_index||(p.url+"articles-index.json")).then(r=>r.ok?r.json():null).catch(()=>null).then(m=>m&&m.latest?m.latest.map(a=>({{...a,base:p.url}})):fetch(p.articles_json).then(r=>r.ok?r.json():[]).catch(()=>[]).then(as=>as.slice(0,10).map(a=>({{...a,base:p.url}}))))))).then(all=>{{const l=all.flat().sort((a,b)=>String(b.published_at||"").localeCompare(String(a.published_at||""))).slice(0,10);if(l.length)document.getElementById("dg-articles").innerHTML=l.map(a=>`<li><a href="${{a.base}}articles/${{encodeURIComponent(a.slug)}}/">${{dgEsc(a.title)}}</a> — Dragonfly ${{dgEsc(a.discipline)}}${{a.published_long?` · Published ${{dgEsc(a.published_long)}}`:""}}</li>`).join("")}}).catch(()=>{{}})</script>
<h2>How to cite</h2><p>Cite the URN printed at the top of each article. The identifier always leads to the same article, even if the address changes.</p>
<h2>Open access</h2><p>All articles are free to read, with open PDF and LaTeX, under <a href="{license_url}">{license_name}</a>. ISSN: {issn}. See <a href="policies.html">editorial policies, ethics and licensing</a>.</p>
</main>
{footer}</body></html>"""
(R / "index.html").write_text(page, encoding="utf-8")

policies = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} — Editorial Policies, Ethics and Licensing</title>
<meta name="description" content="{name} editorial policy, peer review, publication ethics, licensing, archiving, corrections and accessibility.">
<link rel="canonical" href="{base}policies.html">
<meta name="theme-color" content="#0b0e17">
{head_extra}
<style>{CSS}</style></head>
<body><a class="skip" href="#main">Skip to main content</a><header><h1>🪰 {name} — Policies</h1><p><strong>A science communication website</strong> (ORCID <a href="{orcid_url}">{orcid}</a>).</p></header>
{nav}<main id="main">
<h2>About and scope</h2><p>{name} publishes scientific articles of 10 to 15 pages, in English, across 14 disciplines, each with URN persistent identifiers and open PDF and LaTeX files. ISSN: {issn} (registration pending; no ISSN is claimed until issued).</p>
<h2>Editorial policy and peer review</h2><p>Every article passes an automated pre-test (format, length, language, references with a theoretical base from recognized scientific sources beyond BNCC, identifiers, anti-duplication) and editorial review before publication. Review is editorial; no double-blind external peer review is claimed. Articles that fail the pre-test are not published.</p>
<h2>Publication ethics</h2><p>Following COPE guidance: no plagiarism, no duplicate publication, no fabricated data or references, conflicts of interest must be declared, and authorship follows contribution. Suspected misconduct is investigated and, if confirmed, the article is corrected or retracted with a public notice.</p>
<h2>Corrections and retractions</h2><p>Errors are corrected in place with a dated correction note; the persistent identifiers never change. Retracted articles keep their landing page, marked as retracted, so citations remain resolvable.</p>
<h2>Licensing and copyright</h2><p>Articles are open access under <a href="{license_url}">Creative Commons Attribution 4.0 ({license_name})</a>. Copyright stays with the author; reuse is allowed with attribution.</p>
<h2>Archiving and preservation</h2><p>Each article is preserved as HTML, PDF and LaTeX in a public Git repository, listed in the sitemap, Atom feed and OAI-PMH endpoint, with an append-only identifier registry. Identifier: URN (own namespace, active).</p>
<h2>Indexing and metadata</h2><p>Pages carry Dublin Core, Highwire citation_* and schema.org JSON-LD metadata, plus sitemap.xml, robots.txt, feed.xml and oai.xml for harvesters. No indexing service listing is claimed until confirmed.</p>
<h2>Accessibility</h2><p>This site aims at WCAG 2.2 AA: semantic landmarks, skip link, visible focus, sufficient contrast, reduced-motion support and full keyboard access.</p>
<h2>Privacy and paper statistics</h2><p>No tracking cookies and no reader accounts. Each paper shows aggregate statistics (views, unique readers, PDF and LaTeX downloads, citation copies, shares, reading completions, average reading time and scroll depth, referrers, countries, approximate city-level reader locations for the map above (coordinates rounded to about 11 km), devices, browsers, operating systems, languages and campaign sources) on its page and on the <a href="stats.html">statistics dashboard</a>. Unique readers use a daily-rotating hash of IP address and user agent; no raw IP address is stored and nobody is tracked across days. Game progress is stored only in the reader's own browser.</p>
<h2>Contact</h2><p>Editorial contact via <a href="https://www.matematico10.com.br/">matematico10.com.br</a> · ORCID <a href="{orcid_url}">{orcid}</a>.</p>
</main>
{footer}</body></html>"""
(R / "policies.html").write_text(policies, encoding="utf-8")

# Theoretical base lives on its OWN subpage (sources.html), linked from home;
# the home page itself stays as originally approved, without this section.
sources_page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} — Theoretical Base Sources</title>
<meta name="description" content="Recognized scientific sources available as the theoretical base of every {name} article, general and by discipline.">
<link rel="canonical" href="{base}sources.html">
<meta name="theme-color" content="#0b0e17">
{head_extra}
<style>{CSS}</style></head>
<body><a class="skip" href="#main">Skip to main content</a><header><h1>🪰 {name} — Theoretical Base Sources</h1><p><strong>A science communication website</strong> (ORCID <a href="{orcid_url}">{orcid}</a>).</p></header>
{nav}<main id="main">
{sources_html}
<p><a href="./">← Home</a></p>
</main>
{footer}</body></html>"""
(R / "sources.html").write_text(sources_page, encoding="utf-8")


# Statistics dashboard: own subpage, linked from home (home itself only gains the link).
stats_page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} — Paper Statistics</title>
<meta name="description" content="Views, unique readers, PDF and LaTeX downloads and every other statistic for every {name} paper.">
<link rel="canonical" href="{base}stats.html">
<meta name="theme-color" content="#0b0e17">
{head_extra}
<style>{CSS}table{{border-collapse:collapse;width:100%;font-size:.92em}}th,td{{border:1px solid var(--border);padding:6px 8px;text-align:right}}th:first-child,td:first-child{{text-align:left}}th{{color:var(--gold-hi);cursor:pointer}}.cards{{display:flex;flex-wrap:wrap;gap:12px}}.card{{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:14px 18px;min-width:140px}}.card b{{font-size:1.5em;color:var(--gold);display:block}}input,select,button{{background:var(--card);color:var(--text);border:1px solid var(--border);border-radius:8px;padding:8px}}.bar{{background:var(--gold);height:14px;border-radius:4px;min-width:2px}}.mapwrap{{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:12px}}.mapwrap svg{{width:100%;height:auto;display:block}}.land{{fill:#1d2a44;stroke:#35507c;stroke-width:1}}.grat{{stroke:rgba(255,255,255,.07);stroke-width:1}}.pin{{cursor:pointer}}.pin circle{{fill:var(--gold);fill-opacity:.75;stroke:var(--gold-hi);stroke-width:1.5}}.pin:hover circle,.pin:focus circle{{fill-opacity:1;stroke-width:3}}.maplist{{columns:2;padding-left:20px}}</style></head>
<body><a class="skip" href="#main">Skip to main content</a><header><h1>🪰 {name} — Paper Statistics</h1><p>Views, unique readers, downloads and everything measurable, per paper, updated automatically.</p></header>
{nav}<main id="main">
<p><label>Period <select id="days"><option value="0">All time</option><option value="7">Last 7 days</option><option value="30">Last 30 days</option><option value="365">Last year</option></select></label>
<label>Search paper <input id="q" type="search" placeholder="title, slug or discipline"></label>
<button id="refresh">Refresh</button> <span id="updated" aria-live="polite"></span></p>
<div id="cards" class="cards"></div>
<h2>Every paper</h2><div style="overflow-x:auto"><table id="papers"><thead><tr>
<th data-k="slug">Paper</th><th data-k="discipline">Discipline</th><th data-k="views">Views</th>
<th data-k="unique_readers">Unique readers</th><th data-k="pdf_downloads">PDF downloads</th>
<th data-k="tex_downloads">LaTeX downloads</th><th data-k="citation_copies">Citation copies</th>
<th data-k="shares">Shares</th><th data-k="reading_completions">Completions</th>
<th data-k="avg_reading_seconds">Avg reading (s)</th><th data-k="avg_scroll_percent">Avg scroll %</th>
<th data-k="bot_events">Bot events</th><th data-k="last_event_at">Last event</th>
</tr></thead><tbody></tbody></table></div>
<h2>Daily views and downloads</h2><div id="daily"></div>
<h2>Reader map — views by location</h2><div class="mapwrap"><div id="map" role="img" aria-label="World map with one point per reader location; larger points mean more views"></div><p>Each point is a reader location (city level, approximate); larger points mean more views. Click a point for that region: views, share and unique readers.</p><p id="mapdetail" aria-live="polite"></p><ul id="maplist" class="maplist"></ul></div>
<h2>Where readers come from</h2><div id="dims"></div>
<p>Counting is automatic for every published paper: page views, unique readers (daily-rotating hash, no cookies, no raw IP stored), PDF and LaTeX downloads through the counted download endpoint, citation copies, shares, reading completions, reading time, scroll depth, referrers, countries, devices, browsers, operating systems, languages and campaign (UTM) sources. Bot events are separated and excluded from these numbers. Unique readers are counted per day (daily-rotating hash), so a multi-day total is the sum of daily unique readers.</p>
<p><a href="./">← Home</a></p>
</main>
{footer}
<script src="reader-map.js"></script><script>
var ENDPOINT=location.hostname==="d-fly.pages.dev"?"/api/stats":"https://d-fly.pages.dev/api/stats";
var DATA=null,sortK="views",sortDir=-1;
function fmt(n){{return Number(n||0).toLocaleString("en-US")}}
function esc(s){{return String(s||"").replace(/[&<>"]/g,function(c){{return{{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]}})}}
function render(){{
  if(!DATA)return; var t=DATA.totals||{{}};
  document.getElementById("cards").innerHTML=[["Views",t.views],["Unique readers",t.unique_readers],
    ["PDF downloads",t.pdf_downloads],["LaTeX downloads",t.tex_downloads],["Citation copies",t.citation_copies],
    ["Shares",t.shares],["Reading completions",t.reading_completions],["Papers",(DATA.papers||[]).length]]
    .map(function(x){{return '<div class="card"><b>'+fmt(x[1])+'</b>'+x[0]+'</div>'}}).join("");
  var q=document.getElementById("q").value.toLowerCase();
  var rows=(DATA.papers||[]).filter(function(p){{return !q||(p.slug+" "+p.discipline).toLowerCase().includes(q)}})
    .sort(function(a,b){{var x=a[sortK],y=b[sortK];return (typeof x==="string"?x.localeCompare(y):(x||0)-(y||0))*sortDir}});
  document.querySelector("#papers tbody").innerHTML=rows.map(function(p){{return "<tr><td>"+esc(p.slug)+"</td><td>"+esc(p.discipline)+"</td><td>"+fmt(p.views)+"</td><td>"+fmt(p.unique_readers)+"</td><td>"+fmt(p.pdf_downloads)+"</td><td>"+fmt(p.tex_downloads)+"</td><td>"+fmt(p.citation_copies)+"</td><td>"+fmt(p.shares)+"</td><td>"+fmt(p.reading_completions)+"</td><td>"+fmt(p.avg_reading_seconds)+"</td><td>"+fmt(p.avg_scroll_percent)+"</td><td>"+fmt(p.bot_events)+"</td><td>"+(p.last_event_at?new Date(p.last_event_at).toLocaleString("en-GB"):"—")+"</td></tr>"}}).join("")
    ||'<tr><td colspan="13">No paper statistics yet. The first published paper starts counting automatically.</td></tr>';
  var daily=DATA.daily||[],max=Math.max(1,...daily.map(function(d){{return d.views||0}}));
  document.getElementById("daily").innerHTML=daily.slice(-30).map(function(d){{return '<p>'+esc(d.day)+' — '+fmt(d.views)+' views, '+fmt(d.unique_readers)+' unique readers, '+fmt(d.pdf_downloads)+' PDF, '+fmt(d.tex_downloads)+' LaTeX</p><div class="bar" style="width:'+Math.round(100*(d.views||0)/max)+'%"></div>'}}).join("")||"<p>No daily data yet.</p>";
  var labels={{referrers:"Referrers",countries:"Countries",regions:"Regions",cities:"Cities",devices:"Devices",browsers:"Browsers",operating_systems:"Operating systems",languages:"Languages",utm_sources:"Campaign sources",utm_mediums:"Campaign mediums",utm_campaigns:"Campaigns",disciplines:"Disciplines"}};
  if(window.renderReaderMap)renderReaderMap(DATA,fmt,esc);
  document.getElementById("dims").innerHTML=Object.keys(labels).map(function(k){{
    var v=(DATA[k]||[]).map(function(x){{return esc(x.name)+": "+fmt(x.views)+" views"}}).join(" · ");
    return "<p><strong>"+labels[k]+":</strong> "+(v||"—")+"</p>"}}).join("");
}}
function load(){{
  var days=document.getElementById("days").value;
  fetch(ENDPOINT+"?days="+days).then(function(r){{return r.json().then(function(d){{return{{ok:r.ok,d:d}}}})}})
   .then(function(x){{ if(!x.ok) throw new Error(x.d.error||"statistics unavailable");
     DATA=x.d; render();
     document.getElementById("updated").textContent="Updated "+new Date().toLocaleTimeString("en-GB");
   }}).catch(function(e){{document.getElementById("updated").textContent="Statistics not counting yet: "+e.message;}});
}}
document.getElementById("days").onchange=load;
document.getElementById("refresh").onclick=load;
document.getElementById("q").oninput=render;
document.querySelectorAll("#papers th").forEach(function(th){{th.onclick=function(){{var k=th.dataset.k;sortDir=sortK===k?-sortDir:-1;sortK=k;render()}}}});
load(); setInterval(load,60000);
</script></body></html>"""
(R / "stats.html").write_text(stats_page, encoding="utf-8")


# Scoreboard: own subpage, discreet trophy icon in menu (like Central).
_disc_all = ["Mathematics","Portuguese","English","Chemistry","Physics","History","Geography","Biology","Philosophy","Sociology","Literature","General Knowledge","Computer Science","Game"]
# Static scoreboard mirrors the JS result at generation time (central: all
# disciplines aggregated above); JS refreshes today/total/latest live, so the
# static HTML never claims 0 / "no articles" when articles exist. In a
# discipline repo the other disciplines are not local: neutral loading text.
_today_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
if _is_central and _all_arts:
    _sb_rows = "".join(
        f"<tr><td>{d}</td><td>{sum(1 for a in _all_arts if a.get('discipline')==d and str(a.get('published_at',''))[:10]==_today_utc)}</td>"
        f"<td>{sum(1 for a in _all_arts if a.get('discipline')==d)}</td></tr>" for d in _disc_all)
    _sb_today = str(sum(1 for a in _all_arts if str(a.get("published_at", ""))[:10] == _today_utc))
    _sb_total = str(len(_all_arts))
    _sb_latest = "".join(
        f'<li><a href="{a.get("_base","")}articles/{a.get("slug","")}/">{html.escape(a.get("title",""))}</a>'
        f' — {html.escape(a.get("discipline",""))}'
        + (f' · {html.escape(_long_date(a))}' if _long_date(a) else "") + "</li>"
        for a in _all_arts[:10])
else:
    _sb_rows = "".join(f"<tr><td>{d}</td><td>—</td><td>—</td></tr>" for d in _disc_all)
    _sb_today = _sb_total = "—"
    _sb_latest = "<li>Loading articles…</li>"
scoreboard_page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} — Scoreboard</title>
<meta name="description" content="Articles published today and in total, by discipline, with the 10 latest articles.">
<link rel="canonical" href="{base}scoreboard.html">
<meta name="theme-color" content="#0b0e17">
{head_extra}
<style>{CSS}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid var(--border);padding:8px 10px;text-align:right}}th:first-child,td:first-child{{text-align:left}}th{{color:var(--gold-hi)}}tfoot td{{font-weight:700;color:var(--gold)}}button{{background:var(--card);color:var(--text);border:1px solid var(--border);border-radius:8px;padding:8px 14px;cursor:pointer}}button:hover{{border-color:var(--gold)}}</style></head>
<body><a class="skip" href="#main">Skip to main content</a><header><h1>🏆 {name} — Scoreboard</h1><p>Articles published today (UTC) and in total, by discipline. Updates automatically.</p></header>
{nav}<main id="main">
<p><button id="refresh" type="button">Refresh</button> <span id="updated" aria-live="polite"></span></p>
<table><thead><tr><th>Discipline</th><th>Today (UTC)</th><th>Total</th></tr></thead>
<tbody id="rows">{_sb_rows}</tbody><tfoot><tr><td>All disciplines</td><td id="today-total">{_sb_today}</td><td id="grand-total">{_sb_total}</td></tr></tfoot></table>
<h2>Latest 10 articles</h2><ol id="latest">{_sb_latest}</ol><p><a href="articles/">All articles →</a></p>
<p><a href="./">← Home</a></p>
</main>
{footer}
<script>
var DISCIPLINES={json.dumps(_disc_all)};
function esc(s){{return String(s||"").replace(/[&<>"]/g,function(c){{return{{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]}})}}
function bust(u){{return u+(u.includes("?")?"&":"?")+"t="+Date.now()}}
async function getJSON(u){{try{{var r=await fetch(bust(u),{{cache:"no-store"}});return r.ok?await r.json():null}}catch(e){{return null}}}}
async function load(){{
  var projects=await getJSON("projects.json")||await getJSON("https://d-fly.pages.dev/projects.json")||[];
  var today=new Date().toISOString().slice(0,10),tt=0,grand=0,latestAll=[];
  var perDisc={{}}; DISCIPLINES.forEach(function(d){{perDisc[d]={{today:0,total:0}}}});
  await Promise.all(projects.map(async function(p){{
    var m=await getJSON(p.articles_index||(p.url+"articles-index.json"));
    if(m&&typeof m.total==="number"){{
      var d=p.discipline; if(perDisc[d]){{perDisc[d].total+=m.total;perDisc[d].today+=(m.by_day||{{}})[today]||0}}
      (m.latest||[]).forEach(function(a){{latestAll.push(Object.assign({{}},a,{{discipline:a.discipline||d,base:p.url}}))}});
      return;
    }}
    var as=await getJSON(p.articles_json)||[];
    as.forEach(function(a){{var d=a.discipline||p.discipline;
      if(perDisc[d]){{perDisc[d].total++;if(String(a.published_at||"").slice(0,10)===today)perDisc[d].today++}}
      latestAll.push(Object.assign({{}},a,{{discipline:d,base:p.url}}));}});
  }}));
  if(!projects.length){{var local=await getJSON("articles.json")||[];
    local.forEach(function(a){{if(perDisc[a.discipline]){{perDisc[a.discipline].total++;
      if(String(a.published_at||"").slice(0,10)===today)perDisc[a.discipline].today++}}
      latestAll.push(Object.assign({{}},a,{{base:""}}));}});}}
  document.getElementById("rows").innerHTML=DISCIPLINES.map(function(d){{
    tt+=perDisc[d].today; grand+=perDisc[d].total;
    return "<tr><td>"+esc(d)+"</td><td>"+perDisc[d].today+"</td><td>"+perDisc[d].total+"</td></tr>";
  }}).join("");
  document.getElementById("today-total").textContent=tt;
  document.getElementById("grand-total").textContent=grand;
  var latest=latestAll.sort(function(a,b){{return String(b.published_at||"").localeCompare(String(a.published_at||""))}}).slice(0,10);
  document.getElementById("latest").innerHTML=latest.length?latest.map(function(a){{
    var when=a.published_long||a.published_at||"";
    return '<li><a href="'+esc(a.base||"")+'articles/'+encodeURIComponent(a.slug||"")+'/">'+esc(a.title)+'</a> — '+esc(a.discipline)+(when?' · '+esc(when):"")+'</li>';
  }}).join(""):"<li>No articles published yet.</li>";
  document.getElementById("updated").textContent="Updated "+new Date().toUTCString();
}}
document.getElementById("refresh").onclick=load;
load(); setInterval(load,60000);
</script></body></html>"""
(R / "scoreboard.html").write_text(scoreboard_page, encoding="utf-8")


# Start Here: complete handover so any AI given only this site URL can take
# over from zero. Rendered from START-HERE.md (single source, central folder).
def _md_inline(t):
    t = html.escape(t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w/=])(https://[^\s<)]+)", r'<a href="\1">\1</a>', t)
    return t
def _md_to_html(md):
    out, in_list, in_code, para = [], False, False, []
    def flush():
        if para: out.append("<p>" + _md_inline(" ".join(para)) + "</p>"); para.clear()
    for line in md.splitlines():
        if line.strip().startswith("```"):
            flush()
            if in_list: out.append("</ul>"); in_list = False
            out.append("</code></pre>" if in_code else "<pre><code>"); in_code = not in_code; continue
        if in_code: out.append(html.escape(line)); continue
        m = re.match(r"(#{1,3})\s+(.*)", line)
        if m:
            flush()
            if in_list: out.append("</ul>"); in_list = False
            lvl = len(m.group(1)); out.append(f"<h{lvl}>{_md_inline(m.group(2))}</h{lvl}>"); continue
        if line.strip() == "---":
            flush()
            if in_list: out.append("</ul>"); in_list = False
            out.append("<hr>"); continue
        m = re.match(r"\s*[-*]\s+(.*)", line) or re.match(r"\s*\d+\.\s+(.*)", line)
        if m:
            flush()
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{_md_inline(m.group(1))}</li>"); continue
        if not line.strip():
            flush()
            if in_list: out.append("</ul>"); in_list = False
            continue
        para.append(line.strip())
    flush()
    if in_list: out.append("</ul>")
    if in_code: out.append("</code></pre>")
    return "\n".join(out)
_sh = R / "START-HERE.md"
if _sh.exists():
    _body = _md_to_html(_sh.read_text(encoding="utf-8"))
    (R / "start-here.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Start Here — {name}: complete handover for any AI</title>
<meta name="description" content="Complete Dragonfly handover: any AI given only this URL can take over the whole project from zero.">
<link rel="canonical" href="{base}start-here.html">
<meta name="theme-color" content="#0b0e17">
<style>{CSS}code{{background:var(--card);padding:1px 5px;border-radius:5px}}pre{{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px;overflow-x:auto}}pre code{{background:none;padding:0}}hr{{border-color:var(--border)}}</style></head>
<body><a class="skip" href="#main">Skip to main content</a><header><h1>🪰 {name} — Start Here</h1><p>Complete handover for any AI taking over from zero. Source: <a href="START-HERE.md">START-HERE.md</a></p></header>
{nav}<main id="main">
{_body}
</main>{footer}</body></html>""", encoding="utf-8")


# --- All-articles listing pages + lightweight index (scalable by design) ---
# Formula (Central de Estudos): total = links across listing pages =
# manifest total = entries across index shards; orphans = 0. Audit/tests check.
_by_day = {}
for _a in _listing:
    _d = str(_a.get("published_at", ""))[:10]
    if _d: _by_day[_d] = _by_day.get(_d, 0) + 1
_shards = []
_idx_dir = R / "articles-index"; _idx_dir.mkdir(exist_ok=True)
for _i in range(0, max(1, _listing_total), INDEX_SHARD_SIZE):
    _chunk = [_light(a) for a in _listing[_i:_i + INDEX_SHARD_SIZE]]
    _fn = f"{_i // INDEX_SHARD_SIZE + 1:04d}.json"
    (_idx_dir / _fn).write_text(json.dumps(_chunk, ensure_ascii=False), encoding="utf-8")
    _shards.append(f"articles-index/{_fn}")
for _old in _idx_dir.glob("*.json"):
    if f"articles-index/{_old.name}" not in _shards: _old.unlink()
(R / "articles-index.json").write_text(json.dumps({
    "total": _listing_total, "page_size": LIST_PAGE_SIZE,
    "shard_size": INDEX_SHARD_SIZE, "pages": _listing_pages,
    "shards": _shards, "by_day": _by_day,
    "latest": [_light(a) for a in _listing[:10]],
}, ensure_ascii=False), encoding="utf-8")

def _page_url(n):  # clean address, no .html (Central pattern)
    return base + "articles/" if n == 1 else f"{base}articles/page/{n}/"
def _page_href(n, cur):
    if n == cur: return None
    if cur == 1: return "./" if n == 1 else f"page/{n}/"
    return "../../" if n == 1 else f"../{n}/"
def _pagination(cur):
    if _listing_pages <= 1: return ""
    win = sorted({1, 2, cur - 2, cur - 1, cur, cur + 1, cur + 2,
                  _listing_pages - 1, _listing_pages} & set(range(1, _listing_pages + 1)))
    out, prev = [], 0
    def link(n, label):
        h = _page_href(n, cur)
        return (f'<strong aria-current="page">{label}</strong>' if h is None
                else f'<a href="{h}">{label}</a>')
    if cur > 1: out.append(link(1, "« First")); out.append(link(cur - 1, "‹ Previous"))
    for n in win:
        if prev and n > prev + 1: out.append("<span>…</span>")
        out.append(link(n, str(n))); prev = n
    if cur < _listing_pages:
        out.append(link(cur + 1, "Next ›")); out.append(link(_listing_pages, "Last »"))
    return ('<nav aria-label="Article list pages" class="pages">'
            + " ".join(out) + "</nav>")
_search = ""
if _listing_total:
    _search = ('<p><label>Search all articles <input id="q" type="search" '
               'placeholder="title, discipline or URN"></label> '
               '<button id="go" type="button">Search</button> '
               '<span id="qstat" aria-live="polite"></span></p><ul id="results"></ul>'
               '<script>var SHARDS=' + json.dumps(_shards) + ';'
               'function esc2(s){return String(s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}'
               'async function dgSearch(){var q=document.getElementById("q").value.trim().toLowerCase();'
               'var st=document.getElementById("qstat"),ul=document.getElementById("results");'
               'if(!q){ul.innerHTML="";st.textContent="";return}'
               'var prefix=location.pathname.includes("/articles/page/")?"../../../":"../";'
               'var found=[],loaded=0;st.textContent="Searching…";'
               'for(var i=0;i<SHARDS.length&&found.length<100;i++){'
               'try{var r=await fetch(prefix+SHARDS[i]);var as=r.ok?await r.json():[];loaded++;'
               'as.forEach(function(a){if(found.length<100&&(a.title+" "+a.discipline+" "+(a.urn||"")).toLowerCase().includes(q))found.push(a)});'
               'st.textContent="Searching… "+loaded+"/"+SHARDS.length+" index parts, "+found.length+" found";}catch(e){}}'
               'ul.innerHTML=found.map(function(a){return "<li><a href=\""+prefix+"articles/"+encodeURIComponent(a.slug)+"/\">"+esc2(a.title)+"</a> — Dragonfly "+esc2(a.discipline)+(a.published_long?" · Published "+esc2(a.published_long):"")+"</li>"}).join("");'
               'st.textContent=found.length+(found.length>=100?" (first 100)":"")+" result(s)";}'
               'document.getElementById("go").onclick=dgSearch;'
               'document.getElementById("q").addEventListener("keydown",function(e){if(e.key==="Enter")dgSearch()});</script>')
# NOTE: search links assume discipline site (own articles). Central listing
# entries live on discipline sites; central search is replaced below.
if _is_central:
    _search = ('<p>Browse by discipline from the <a href="../">home page</a>, '
               'or open a discipline to search all of its articles.</p>')
for _n in range(1, _listing_pages + 1):
    _chunk = _listing[(_n - 1) * LIST_PAGE_SIZE:_n * LIST_PAGE_SIZE]
    _prefix = "../" if _n == 1 else "../../../"
    _items = "".join(
        f'<li><a href="{a.get("_base","") + "articles/" + a.get("slug","") + "/" if a.get("_base") else _prefix + "articles/" + a.get("slug","") + "/"}">'
        f'{html.escape(a.get("title",""))}</a> — Dragonfly {html.escape(a.get("discipline",""))}'
        + (f' · Published <time datetime="{html.escape(str(a.get("published_at","")))}">{html.escape(_long_date(a))}</time>' if a.get("published_at") else "")
        + (f' · {html.escape(a["urn"])}' if a.get("urn") else "") + "</li>"
        for a in _chunk) or "<li>No articles published yet. First batch in preparation.</li>"
    _ld = {"@context": "https://schema.org", "@type": "ItemList",
           "name": _listing_title, "numberOfItems": _listing_total,
           "itemListElement": [{"@type": "ListItem",
               "position": (_n - 1) * LIST_PAGE_SIZE + i + 1,
               "url": (a.get("_base") or base) + "articles/" + a.get("slug", "") + "/",
               "name": a.get("title", "")} for i, a in enumerate(_chunk)]}
    _rel = (f'<link rel="prev" href="{_page_url(_n-1)}">' if _n > 1 else "") + \
           (f'<link rel="next" href="{_page_url(_n+1)}">' if _n < _listing_pages else "")
    _nav = nav.replace('href="', f'href="{_prefix}').replace(f'href="{_prefix}./"', f'href="{_prefix}"')
    _foot = footer.replace('href="https://orcid.org', 'href="https://orcid.org')
    _pg = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_listing_title} — {name} (page {_n} of {_listing_pages})</title>
<meta name="description" content="Every published article in {name}: {_listing_total} article(s), newest first, page {_n} of {_listing_pages}.">
<link rel="canonical" href="{_page_url(_n)}">
<meta name="theme-color" content="#0b0e17">
<meta name="robots" content="index,follow">
<meta property="og:type" content="website"><meta property="og:site_name" content="{name}">
<meta property="og:title" content="{_listing_title} — {name}">
<meta property="og:description" content="Every published article: {_listing_total} article(s), newest first.">
<meta property="og:url" content="{_page_url(_n)}">
{_rel}
<script type="application/ld+json">{json.dumps(_ld, ensure_ascii=False)}</script>
<style>{CSS}.pages a,.pages strong{{margin-right:10px}}input,button{{background:var(--card);color:var(--text);border:1px solid var(--border);border-radius:8px;padding:8px}}</style></head>
<body><a class="skip" href="#main">Skip to main content</a><header><h1>🪰 {_listing_title}</h1><p>{_listing_total} article(s) published, newest first. Page {_n} of {_listing_pages} ({LIST_PAGE_SIZE} per page).</p></header>
{_nav}<main id="main">
{_search if _n == 1 else ""}
<ol start="{(_n - 1) * LIST_PAGE_SIZE + 1}">{_items}</ol>
{_pagination(_n)}
<p><a href="{_prefix}">← Home</a></p>
</main>
{_foot}</body></html>"""
    _dir = R / "articles" if _n == 1 else R / "articles" / "page" / str(_n)
    _dir.mkdir(parents=True, exist_ok=True)
    (_dir / "index.html").write_text(_pg, encoding="utf-8")
_page_root = R / "articles" / "page"
if _page_root.exists():
    for _old in _page_root.iterdir():
        if _old.is_dir() and _old.name.isdigit() and int(_old.name) > _listing_pages:
            shutil.rmtree(_old)

(R / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n", encoding="utf-8")
urls = [base, base + "articles/", base + "scoreboard.html", base + "start-here.html", base + "sources.html", base + "stats.html", base + "policies.html", base + "organograma.html"]
urls += [_page_url(n) for n in range(2, _listing_pages + 1)]
_art_urls = [(base + "articles/" + a.get("slug", "") + "/", str(a.get("published_at", "")))
             for a in arts]
_SITEMAP_MAX = 40000
_sm_files = []
def _write_sitemap(fn, pairs):
    body = "".join(f"<url><loc>{html.escape(u)}</loc>"
                   + (f"<lastmod>{html.escape(d)}</lastmod>" if d else "")
                   + "</url>\n" for u, d in pairs)
    (R / fn).write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + body + "</urlset>\n", encoding="utf-8")
    _sm_files.append(fn)
_write_sitemap("sitemap-pages.xml", [(u, "") for u in urls])
for _i in range(0, max(1, len(_art_urls)), _SITEMAP_MAX):
    _write_sitemap(f"sitemap-articles-{_i // _SITEMAP_MAX + 1:04d}.xml",
                   _art_urls[_i:_i + _SITEMAP_MAX])
for _old in R.glob("sitemap-articles-*.xml"):
    if _old.name not in _sm_files: _old.unlink()
(R / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<sitemap><loc>{base}{f}</loc></sitemap>\n" for f in _sm_files)
    + "</sitemapindex>\n", encoding="utf-8")
_arts_desc = sorted(arts, key=lambda a: str(a.get("published_at","")), reverse=True)
records = "".join(
    "<record><header><identifier>oai:dragonfly:" + html.escape(a.get("slug", "")) +
    "</identifier>" + (f"<datestamp>{html.escape(str(a.get('published_at',''))[:10])}</datestamp>" if a.get("published_at") else "") +
    "</header><metadata><oai_dc:dc "
    'xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/">'
    f"<dc:title>{html.escape(a.get('title',''))}</dc:title>"
    f"<dc:creator>{html.escape(a.get('author',''))}</dc:creator>"
    + "".join(f"<dc:subject>{html.escape(str(k))}</dc:subject>" for k in a.get("keywords",[]) or [])
    + (f"<dc:description>{html.escape(str(a.get('abstract','')))}</dc:description>" if a.get("abstract") else "")
    + f"<dc:publisher>{html.escape(name)}</dc:publisher><dc:language>en</dc:language>"
    f"<dc:type>Text</dc:type><dc:identifier>{base}articles/{a.get('slug','')}/</dc:identifier>" +
    (f"<dc:date>{html.escape(str(a.get('published_at','')))}</dc:date>" if a.get("published_at") else "") +
    f"<dc:rights>{license_name}</dc:rights></oai_dc:dc></metadata></record>"
    for a in _arts_desc[:1000])
(R / "oai.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
    f"<responseDate>{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}</responseDate>"
    f'<request verb="Identify">{base}oai.xml</request>'
    f"<Identify><repositoryName>{name}</repositoryName><baseURL>{base}oai.xml</baseURL>"
    "<protocolVersion>2.0</protocolVersion>"
    f"<adminEmail>{CFG.get('team_email','')}</adminEmail>"
    "<deletedRecord>persistent</deletedRecord><granularity>YYYY-MM-DD</granularity></Identify>"
    f"<ListRecords>{records}</ListRecords></OAI-PMH>\n", encoding="utf-8")
entries = "".join(
    f"<entry><title>{html.escape(a.get('title',''))}</title>"
    f'<link href="{base}articles/{a.get("slug","")}/"/>'
    f'<link rel="alternate" type="application/pdf" href="{base}articles/{a.get("slug","")}/article.pdf"/>'
    f"<id>{base}articles/{a.get('slug','')}/</id>"
    + (f"<author><name>{html.escape(str(a.get('author','')))}</name></author>" if a.get("author") else "")
    + "".join(f'<category term="{html.escape(str(k))}"/>' for k in a.get("keywords",[]) or [])
    + (f"<summary>{html.escape(str(a.get('abstract','')))}</summary>" if a.get("abstract") else "")
    + (f"<published>{html.escape(str(a.get('published_at','')))}</published><updated>{html.escape(str(a.get('published_at','')))}</updated>" if a.get("published_at") else "")
    + f"<rights>{license_name}</rights></entry>" for a in _arts_desc[:100])
(R / "feed.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
    f"<title>{name}</title><link href=\"{base}\"/><id>{base}</id>"
    f"<updated>{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}</updated>"
    f"<rights>{license_name}</rights>{entries}</feed>\n", encoding="utf-8")
print("index.html", len(page), f"all-articles listing {_listing_total} in {_listing_pages} page(s), index shards {len(_shards)}, scoreboard/sources/policies/robots/sitemap-index/oai/feed ok")
