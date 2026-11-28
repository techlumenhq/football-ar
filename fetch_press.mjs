// "في الصحافة": headline + source + link only, from the GDELT DOC API (free, open metadata). No article text, no images.
// Refreshes at most once an hour; keeps the last good list if GDELT refuses. Never fails the build.
import fs from 'fs';
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let P={updated:0,items:[]};try{P=JSON.parse(fs.readFileSync('press.json','utf8'))}catch{}
if(Date.now()-P.updated<55*60e3){console.log('press fresh');process.exit(0)}
const QS=['(كرة القدم OR الدوري OR المنتخب) sourcelang:arabic','(الرجاء OR الوداد OR بركان OR الجيش الملكي OR الأسود) sourcelang:arabic'];
const BAD=/stream|bet|casino|iptv|mobdro|kooora|koora|yalla|live|watch|porn|xxx|tv\b|hd\b|sex|1x/i;
const out=[],seen=new Set();let ok=0,lastErr='';
for(const q of QS){
  try{
    const r=await fetch('https://api.gdeltproject.org/api/v2/doc/doc?mode=artlist&format=json&maxrecords=40&timespan=1d&sort=datedesc&query='+encodeURIComponent(q),{signal:AbortSignal.timeout(20000)});
    const t=await r.text();if(!r.ok||t[0]!=='{'){lastErr=r.status+' '+t.slice(0,40);await sleep(7000);continue}
    ok++;const j=JSON.parse(t);
    for(const a of j.articles||[]){
      const title=String(a.title||'').replace(/\s+/g,' ').trim(),dom=String(a.domain||'');
      if(!title||title.length<15||!/^https?:\/\//.test(a.url||'')||BAD.test(dom)||!/[\u0600-\u06FF]/.test(title))continue;
      if(!/كرة|دوري|مباراة|منتخب|هدف|الرجاء|الوداد|بركان|الأهلي|الزمالك|ريال|برشلونة|الهلال|النصر|فوز|تعادل|هزيمة|مدرب|لاعب|كأس|أبطال/.test(title))continue;
      const key=dom+'|'+title;if(seen.has(key))continue;seen.add(key);
      out.push({t:title.slice(0,140),d:dom,u:a.url,s:a.seendate||''});
    }
  }catch(e){lastErr=(String(e)+' '+String(e.cause&&(e.cause.code||e.cause.message||e.cause))).slice(0,120)}
  await sleep(7000);
}
if(ok&&out.length){P={updated:Date.now(),items:out.slice(0,30)}}else{P.updated=Date.now()-30*60e3;P.err=lastErr}
fs.writeFileSync('press.json',JSON.stringify(P));console.log('press',ok,out.length,lastErr);
