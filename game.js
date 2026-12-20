// Dragonfly Game: every article is a mission. Points, progress and badges stay on the device.
const DG_KEY="dragonfly-game";
function dgState(){try{return JSON.parse(localStorage.getItem(DG_KEY))||{read:{},points:0}}catch(e){return{read:{},points:0}}}
function dgSave(e){localStorage.setItem(DG_KEY,JSON.stringify(e))}
function dgComplete(slug,discipline){
  const e=dgState(); if(e.read[slug]){dgShow(e);return}
  e.read[slug]={discipline:discipline,date:new Date().toISOString()}; e.points+=100; dgSave(e); dgShow(e);
}
function dgLevel(p){const n=[0,300,700,1500,3000,6000];let i=0;n.forEach((v,j)=>{if(p>=v)i=j});return i+1}
function dgBadges(e){
  const m=[];const total=Object.keys(e.read).length;
  const discs=new Set(Object.values(e.read).map(x=>x.discipline));
  if(total>=1)m.push("🏅 First Flight"); if(total>=10)m.push("🏅 Reading Dragonfly");
  if(discs.size>=14)m.push("🏆 All Disciplines"); return m;
}
function dgShow(e){
  e=e||dgState();const el=document.getElementById("dg-score");if(!el)return;
  const total=Object.keys(e.read).length;
  el.innerHTML=`🎮 <strong>${e.points} points</strong> · Level ${dgLevel(e.points)} · ${total} article(s) read ${dgBadges(e).join(" ")}`;
  document.querySelectorAll("[data-dg-slug]").forEach(b=>{
    if(e.read[b.dataset.dgSlug]){b.textContent="✅ Mission complete (+100)";b.disabled=true}
  });
}
document.addEventListener("DOMContentLoaded",()=>dgShow());
