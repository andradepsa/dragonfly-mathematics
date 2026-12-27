// INDICE-MARCAS-INICIO (Paulo, 2026-12-27 09:53 America/Sao_Paulo)
// AUX 94 | dragonfly/stats.js | TOP 22 apoio | estado: usado, chama Cloudflare, Auditor nao chama
// Resumo: estatistica de leitura da pagina
// Buscar a marca leva do indice direto a parte e da parte ao indice. Parte nova numero novo no fim, nunca trocar.
// INDICE-MARCA dragonfly/stats.js#P01-session | parte session | linha 0047
//   entrada: rolagem e tempo | saida: envio para api stats | quem chama: pagina paper
//   erro que pega: divergencia desta parte contra o esperado do TOP 22 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCA dragonfly/stats.js#P02-payload | parte payload | linha 0055
//   entrada: rolagem e tempo | saida: envio para api stats | quem chama: pagina paper
//   erro que pega: divergencia desta parte contra o esperado do TOP 22 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCA dragonfly/stats.js#P03-send | parte send | linha 0066
//   entrada: rolagem e tempo | saida: envio para api stats | quem chama: pagina paper
//   erro que pega: divergencia desta parte contra o esperado do TOP 22 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCA dragonfly/stats.js#P04-fmt | parte fmt | linha 0072
//   entrada: rolagem e tempo | saida: envio para api stats | quem chama: pagina paper
//   erro que pega: divergencia desta parte contra o esperado do TOP 22 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCA dragonfly/stats.js#P05-show | parte show | linha 0074
//   entrada: rolagem e tempo | saida: envio para api stats | quem chama: pagina paper
//   erro que pega: divergencia desta parte contra o esperado do TOP 22 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCA dragonfly/stats.js#P06-reading | parte reading | linha 0114
//   entrada: rolagem e tempo | saida: envio para api stats | quem chama: pagina paper
//   erro que pega: divergencia desta parte contra o esperado do TOP 22 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCAS-FIM
(function () {
var ENDPOINT = location.hostname === "d-fly.pages.dev"
? "/api/stats" : "https://d-fly.pages.dev/api/stats";
var started = Date.now(), maxScroll = 0, sentReading = false;
// INDICE-MARCA dragonfly/stats.js#P01-session
function session() {
try {
var s = sessionStorage.getItem("dg-session");
if (!s) { s = Math.random().toString(36).slice(2) + Date.now().toString(36); sessionStorage.setItem("dg-session", s); }
return s;
} catch (e) { return ""; }
}
// INDICE-MARCA dragonfly/stats.js#P02-payload
function payload(slug, discipline, event, value) {
var q = new URLSearchParams(location.search), ref = "";
try { ref = document.referrer ? new URL(document.referrer).hostname : ""; } catch (e) {}
return JSON.stringify({
slug: slug, discipline: discipline || "", event: event, value: value || 0,
session: session(), referrer_host: ref,
utm_source: q.get("utm_source") || "", utm_medium: q.get("utm_medium") || "",
utm_campaign: q.get("utm_campaign") || ""
});
}
// INDICE-MARCA dragonfly/stats.js#P03-send
function send(slug, discipline, event, value) {
var body = payload(slug, discipline, event, value);
if (navigator.sendBeacon && navigator.sendBeacon(ENDPOINT, new Blob([body], { type: "text/plain" }))) return;
fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: body, keepalive: true }).catch(function () {});
}
// INDICE-MARCA dragonfly/stats.js#P04-fmt
function fmt(n) { return Number(n || 0).toLocaleString("en-US"); }
// INDICE-MARCA dragonfly/stats.js#P05-show
function show(el, t) {
if (!el || !t) return;
el.innerHTML =
"<strong>📊 Paper statistics</strong><br>" +
"Views: <strong>" + fmt(t.views) + "</strong> · Unique readers: <strong>" + fmt(t.unique_readers) + "</strong><br>" +
"PDF downloads: <strong>" + fmt(t.pdf_downloads) + "</strong> · LaTeX downloads: <strong>" + fmt(t.tex_downloads) + "</strong><br>" +
"Citation copies: <strong>" + fmt(t.citation_copies) + "</strong> · Shares: <strong>" + fmt(t.shares) + "</strong> · " +
"Reading completions: <strong>" + fmt(t.reading_completions) + "</strong><br>" +
"Average reading time: <strong>" + fmt(t.avg_reading_seconds) + "s</strong> · Average scroll: <strong>" + fmt(t.avg_scroll_percent) + "%</strong><br>" +
"Total events: <strong>" + fmt(t.total_events) + "</strong> · Bot events (excluded): <strong>" + fmt(t.bot_events) + "</strong>" +
(t.last_event_at ? "<br>Last event: <strong>" + new Date(t.last_event_at).toISOString().replace("T", " ").slice(0, 16) + " UTC</strong>" : "") +
"<br><a href=\"https://d-fly.pages.dev/stats.html\">Full statistics: daily, referrers, countries, regions, cities, devices, browsers, systems, languages and UTM</a>";
}
window.dgStatsEvent = send;
window.dgCopyCitation = function (slug, discipline, text) {
send(slug, discipline, "citation_copy");
if (navigator.clipboard) navigator.clipboard.writeText(text);
};
window.dgShare = function (slug, discipline, title) {
send(slug, discipline, "share");
if (navigator.share) navigator.share({ title: title, url: location.href }).catch(function () {});
else if (navigator.clipboard) navigator.clipboard.writeText(location.href);
};
document.addEventListener("DOMContentLoaded", function () {
var el = document.getElementById("dg-stats");
if (!el) return;
var slug = el.dataset.slug, discipline = el.dataset.discipline || "";
send(slug, discipline, "view");
fetch(ENDPOINT + "?slug=" + encodeURIComponent(slug) +
(discipline ? "&discipline=" + encodeURIComponent(discipline) : ""))
.then(function (r) { return r.ok ? r.json() : null; })
.then(function (d) { if (d) show(el, d.totals); })
.catch(function () {});
addEventListener("scroll", function () {
var h = document.documentElement;
var pct = h.scrollHeight > innerHeight
? Math.round(100 * (scrollY + innerHeight) / h.scrollHeight) : 100;
if (pct > maxScroll) maxScroll = Math.min(100, pct);
}, { passive: true });
// INDICE-MARCA dragonfly/stats.js#P06-reading
function reading() {
if (sentReading) return; sentReading = true;
var secs = Math.round((Date.now() - started) / 1000);
if (secs >= 5) { send(slug, discipline, "reading_time", secs); send(slug, discipline, "scroll_depth", maxScroll); }
}
document.addEventListener("visibilitychange", function () { if (document.hidden) reading(); });
addEventListener("pagehide", reading);
});
})();
