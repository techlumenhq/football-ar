// "في الصحافة": headline + source + link only, from the Currents API free plan (commercial use allowed with attribution and link-out).
// Stores only title, source domain and URL (no description, no image, no text), replaced on every refresh (no archive).
// Refreshes at most once an hour; keeps the previous list if the API fails. Never fails the build.
import fs from 'fs';
const KEY=process.env.CURRENTS_KEY;if(!KEY){console.log('no key');process.exit(0)}
let P={updated:0,items:[]};try{P=JSON.parse(fs.readFileSync('press.json','utf8'))}catch{}
if(Date.now()-P.updated<55*60e3){console.log('press fresh');process.exit(0)}
const QS=['كرة القدم','الدوري','المنتخب المغربي','دوري أبطال أفريقيا'];
const BAD=/stream|bet|casino|iptv|kooora|koora|yalla|porn|xxx/i;
const OK=/كرة|دوري|مباراة|منتخب|هدف|الرجاء|الوداد|بركان|الأهلي|الزمالك|ريال|برشلونة|الهلال|النصر|فوز|تعادل|هزيمة|مدرب|لاعب|كأس|أبطال|كاس|الكاف/;
const out=[],seen=new Set();let ok=0,lastErr='';
for(const q of QS){
  try{
    const r=await fetch('https://api.currentsapi.services/v1/search?language=ar&page_size=30&keywords='+encodeURIComponent(q),{headers:{Authorization:'Bearer '+KEY},signal:AbortSignal.timeout(20000)});
    if(!r.ok){lastErr=String(r.status);continue}
    ok++;const j=await r.json();
    for(const a of j.news||[]){
      const title=String(a.title||'').replace(/\s+/g,' ').trim();let dom='';
      try{dom=new URL(a.url).hostname.replace(/^www\./,'')}catch{continue}
      if(title.length<15||!/^https?:\/\//.test(a.url)||BAD.test(dom)||!/[\u0600-\u06FF]/.test(title)||!OK.test(title))continue;
      const key=dom+'|'+title;if(seen.has(key))continue;seen.add(key);
      out.push({t:title.slice(0,140),d:dom,u:a.url,p:a.published||''});
    }
  }catch(e){lastErr=String(e).slice(0,80)}
  await new Promise(r=>setTimeout(r,1500));
}
out.sort((a,b)=>String(b.p).localeCompare(String(a.p)));
if(ok&&out.length)P={updated:Date.now(),items:out.slice(0,24)};else{P.updated=Date.now()-30*60e3;P.err=lastErr}
fs.writeFileSync('press.json',JSON.stringify(P));console.log('press',ok,out.length,lastErr);
