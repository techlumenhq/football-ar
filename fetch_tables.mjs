// Arab league standings via Highlightly free plan (100 calls/day shared budget; this uses <= 8/day after warmup).
// Terms (highlightly.net/terms/) allow storing and displaying the data on our own site. Never fails the build.
import fs from 'fs';
const KEY=process.env.HIGHLIGHTLY_KEY; if(!KEY){console.log('no key');process.exit(0)}
const WANT={ // code -> [search names], expected country
  SPL:{names:['Saudi Pro League','Saudi Professional League'],country:'Saudi Arabia'},
  MAR:{names:['Botola Pro','Botola'],country:'Morocco'},
  UAE:{names:['UAE Pro League','Arabian Gulf League','Pro League'],country:'United Arab Emirates'},
  EGY:{names:['Egyptian Premier League','Premier League'],country:'Egypt'}};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let S={};try{S=JSON.parse(fs.readFileSync('standings.json','utf8'))}catch{}
let ST={ids:{},calls:0,day:''};try{const o=JSON.parse(fs.readFileSync('hlt.json','utf8'));if(o.day)ST=o}catch{}
const day=new Date().toISOString().slice(0,10);
if(ST.day!==day)ST={ids:ST.ids,calls:0,day};
const get=async u=>{const r=await fetch(u,{headers:{'x-rapidapi-key':KEY}});ST.calls++;if(!r.ok)throw new Error('HTTP '+r.status);return r.json()};
// Arabic team names: reuse the regex list maintained in fetch_arab.mjs
let AR=[];
try{const src=fs.readFileSync('fetch_arab.mjs','utf8');
  for(const m of src.matchAll(/\[\s*(\/[^\n]*?\/)\s*,\s*'([^']+)'\s*\]/g))AR.push([new RegExp(m[1].slice(1,-1)),m[2]]);
}catch(e){console.log('armap err',String(e).slice(0,60))}
const arName=n=>{const k=String(n||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();for(const[r,a]of AR)if(r.test(k))return a;return null};
let changed=false;
for(const [code,cfg] of Object.entries(WANT)){
  const cur=S[code];
  if(cur&&cur.src==='hl'&&Date.now()-Date.parse(cur.updated)<12*3600e3)continue; // fresh enough
  if(ST.calls>=40){console.log('call budget reached');break}
  try{
    let meta=ST.ids[code];
    if(!meta){
      for(const nm of cfg.names){
        const j=await get('https://soccer.highlightly.net/leagues?leagueName='+encodeURIComponent(nm));await sleep(1500);
        const hit=(j.data||[]).find(l=>(l.country?.name||'').toLowerCase()===cfg.country.toLowerCase());
        if(hit){const seasons=(hit.seasons||[]).map(s=>typeof s==='number'?s:s.season).filter(Boolean);
          meta={id:hit.id,season:Math.max(...seasons)};break}
      }
      if(!meta||!meta.id){console.log(code,'league not found');continue}
      ST.ids[code]=meta;
    }
    const j=await get(`https://soccer.highlightly.net/standings?leagueId=${meta.id}&season=${meta.season}`);await sleep(1500);
    const g=(j.groups||[])[0];if(!g){console.log(code,'no groups');continue}
    S[code]={season:String(meta.season),updated:new Date().toISOString(),src:'hl',
      table:g.standings.map(r=>({pos:r.position,team:r.team?.name,teamAr:arName(r.team?.name)||undefined,logo:r.team?.logo||'',
        p:r.total?.games??0,w:r.total?.wins??0,d:r.total?.draws??0,l:r.total?.loses??0,
        gf:r.total?.scoredGoals??0,ga:r.total?.receivedGoals??0,gd:(r.total?.scoredGoals??0)-(r.total?.receivedGoals??0),pts:r.points??0,form:''}))};
    changed=true;console.log(code,'ok',g.standings.length);
  }catch(e){console.log(code,'err',String(e).slice(0,80))}
}
fs.writeFileSync('standings.json',JSON.stringify(S));
fs.writeFileSync('hlt.json',JSON.stringify(ST));
console.log('tables done calls',ST.calls,'changed',changed);
