// INDICE-MARCAS-INICIO (Paulo, 2026-12-27 09:53 America/Sao_Paulo)
// AUX 93 | dragonfly/reader-map.js | TOP 15 apoio | estado: usado na pagina, falta registro
// Resumo: mapa de leitores na pagina
// Buscar a marca leva do indice direto a parte e da parte ao indice. Parte nova numero novo no fim, nunca trocar.
// INDICE-MARCA dragonfly/reader-map.js#P01-xy | parte xy | linha 0027
//   entrada: dados de leitura | saida: mapa desenhado | quem chama: pagina central
//   erro que pega: divergencia desta parte contra o esperado do TOP 15 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCA dragonfly/reader-map.js#P02-detail | parte detail | linha 0044
//   entrada: dados de leitura | saida: mapa desenhado | quem chama: pagina central
//   erro que pega: divergencia desta parte contra o esperado do TOP 15 apoio, com prova, nunca silencio
//   teste: conferir_indice_marcas.py bom passa ruim barra e rodada do Auditor do TOP
//   dependencia: arquivo pronto no GitHub | proibicao: nao chamar Cloudflare vazio teste ou codigo por codigo, cota 100 mil
//   volta atras: versao anterior no Git, sem apagar relatorio, producao sem parar
// INDICE-MARCAS-FIM
(function(){
var LAND=[[[-168,66],[-140,70],[-125,71],[-110,68],[-95,69],[-85,66],[-80,62],[-78,58],[-65,50],[-55,47],[-65,44],[-70,42],[-74,39],[-76,35],[-80,32],[-81,26],[-84,30],[-89,30],[-94,29],[-97,26],[-97,22],[-94,18],[-87,21],[-88,16],[-83,9],[-79,9],[-83,15],[-90,14],[-95,16],[-97,16],[-102,18],[-105,20],[-110,24],[-114,29],[-117,33],[-122,37],[-124,46],[-130,54],[-145,60],[-158,58],[-165,60]],
[[-79,9],[-72,12],[-64,10],[-52,5],[-44,-3],[-35,-8],[-39,-13],[-40,-21],[-48,-26],[-52,-33],[-58,-39],[-65,-41],[-65,-45],[-67,-50],[-69,-54],[-71,-54],[-74,-50],[-73,-44],[-73,-37],[-71,-30],[-70,-20],[-75,-15],[-79,-8],[-81,-4],[-80,1],[-77,4]],
[[-17,15],[-10,31],[0,36],[10,37],[20,32],[30,31],[35,28],[38,22],[43,12],[51,12],[51,10],[48,5],[42,-2],[40,-10],[36,-20],[33,-26],[28,-33],[20,-35],[17,-32],[15,-27],[12,-18],[13,-10],[9,-1],[9,4],[0,6],[-8,5],[-13,8],[-17,12]],
[[-9,43],[-2,44],[0,46],[-5,48],[0,50],[5,53],[8,55],[8,57],[18,56],[21,60],[25,66],[30,70],[45,68],[60,69],[75,72],[90,75],[105,77],[120,73],[140,72],[160,70],[178,66],[170,60],[158,52],[142,50],[140,40],[135,35],[129,33],[122,31],[120,25],[110,20],[108,12],[104,8],[100,6],[98,10],[94,17],[92,21],[88,22],[80,15],[77,8],[72,20],[66,25],[57,27],[52,29],[48,30],[44,29],[43,12],[39,21],[35,29],[36,36],[30,36],[27,37],[23,36],[19,42],[15,38],[12,44],[7,44],[3,43],[-2,37],[-6,36],[-9,37]],
[[113,-22],[114,-28],[115,-34],[118,-35],[124,-33],[130,-32],[136,-35],[140,-38],[145,-38],[150,-37],[153,-30],[153,-25],[150,-22],[146,-19],[143,-15],[142,-11],[136,-12],[132,-11],[126,-14],[122,-17],[118,-20]],
[[130,31],[133,34],[137,35],[140,36],[141,40],[142,44],[140,42],[139,38],[136,35],[132,33]]];
var CENT={BR:[-14,-52],US:[39,-98],PT:[39,-8],ES:[40,-4],FR:[47,2],DE:[51,10],IT:[43,12],GB:[54,-2],IE:[53,-8],NL:[52,5],BE:[51,4],CH:[47,8],AT:[48,14],PL:[52,19],SE:[62,15],NO:[61,9],DK:[56,10],FI:[64,26],GR:[39,22],TR:[39,35],RU:[60,90],UA:[49,32],CN:[35,105],JP:[37,138],KR:[37,128],IN:[21,78],ID:[-3,120],AU:[-25,134],NZ:[-42,173],CA:[57,-102],MX:[24,-102],AR:[-35,-65],CL:[-33,-71],CO:[4,-73],PE:[-9,-75],VE:[8,-66],UY:[-33,-56],PY:[-23,-58],BO:[-17,-65],EC:[-1,-78],ZA:[-29,25],NG:[10,8],EG:[27,30],MA:[32,-6],AO:[-13,18],MZ:[-18,35],KE:[1,38],IL:[31,35],SA:[24,45],AE:[24,54],IR:[32,53],PK:[30,70],BD:[24,90],TH:[16,101],VN:[16,108],PH:[13,122],MY:[4,102],SG:[1,104],CZ:[50,15],HU:[47,19],RO:[46,25],BG:[43,25],HR:[45,16],RS:[44,21],SK:[49,20],LT:[56,24],LV:[57,25],EE:[59,25],IS:[65,-19],CU:[21,-79],DO:[19,-71],GT:[15,-90],CR:[10,-84],PA:[9,-79],DZ:[28,2],TN:[34,9],GH:[8,-2],ET:[9,40],TZ:[-6,35],UG:[1,32],CM:[6,12],SN:[14,-14]};
// INDICE-MARCA dragonfly/reader-map.js#P01-xy
function xy(lon,lat){return [(lon+180)/360*1000,(90-lat)/180*500]}
window.renderReaderMap=function(DATA,fmt,esc){
var pts=(DATA.locations||[]).filter(function(x){return x.views>0}).map(function(x){
return {lat:+x.latitude,lon:+x.longitude,views:x.views,unique:x.unique_readers||0,city:x.city||'',region:x.region||'',country:x.country||'',
label:[x.city,x.region,x.country].filter(Boolean).join(", ")||x.country||"Unknown"}});
if(!pts.length) pts=(DATA.countries||[]).filter(function(x){return x.views>0&&CENT[x.name]}).map(function(x){
return {lat:CENT[x.name][0],lon:CENT[x.name][1],views:x.views,unique:0,city:'',region:'',country:x.name,label:x.name}});
var g="",i,lon,lat;
for(lon=-150;lon<180;lon+=30){var a=xy(lon,90),b=xy(lon,-90);g+='<line class="grat" x1="'+a[0]+'" y1="0" x2="'+b[0]+'" y2="500"/>'}
for(lat=-60;lat<90;lat+=30){var c=xy(-180,lat);g+='<line class="grat" x1="0" y1="'+c[1]+'" x2="1000" y2="'+c[1]+'"/>'}
LAND.forEach(function(poly){g+='<polygon class="land" points="'+poly.map(function(p){return xy(p[0],p[1]).join(",")}).join(" ")+'"/>'});
var max=Math.max(1,...pts.map(function(p){return p.views}));
var total=pts.reduce(function(a,p){return a+p.views},0)||1;
pts.forEach(function(p,i){var q=xy(p.lon,p.lat),r=4+14*Math.sqrt(p.views/max);
g+='<g class="pin" data-i="'+i+'" tabindex="0" role="button" aria-label="'+esc(p.label)+": "+fmt(p.views)+' views"><circle cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="'+r.toFixed(1)+'"><title>'+esc(p.label)+": "+fmt(p.views)+' views</title></circle></g>'});
document.getElementById("map").innerHTML='<svg viewBox="0 0 1000 500" aria-hidden="true">'+g+'</svg>';
// INDICE-MARCA dragonfly/reader-map.js#P02-detail
function detail(p){
var el=document.getElementById("mapdetail"); if(!el)return;
el.innerHTML="<strong>"+esc(p.label)+"</strong> — "+fmt(p.views)+" views ("+
(100*p.views/total).toFixed(1)+"% of mapped views)"+
(p.unique?" · "+fmt(p.unique)+" unique readers":"")+
(p.city?"<br>City: "+esc(p.city):"")+(p.region?" · Region: "+esc(p.region):"")+
(p.country?" · Country: "+esc(p.country):"")+
"<br>Approximate city-level location only; no IP address is stored.";
}
document.querySelectorAll("#map .pin").forEach(function(el){
var p=pts[+el.dataset.i];
el.addEventListener("click",function(){detail(p)});
el.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();detail(p)}});
});
if(pts.length)detail(pts[0]);
document.getElementById("maplist").innerHTML=pts.slice(0,30).map(function(p){
return "<li>"+esc(p.label)+": <strong>"+fmt(p.views)+"</strong> views</li>"}).join("")
||"<li>No reader locations yet. The map fills in automatically as papers are read.</li>";
}
})();
