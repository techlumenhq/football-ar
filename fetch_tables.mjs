// Arab league standings via Highlightly free plan (100 calls/day shared budget; this uses <= 8/day after warmup).
// Terms (highlightly.net/terms/) allow storing and displaying the data on our own site. Never fails the build.
import fs from 'fs';
const KEY=process.env.HIGHLIGHTLY_KEY; if(!KEY){console.log('no key');process.exit(0)}
const WANT={ // code -> ISO countryCode + name regex (name spelling on Highlightly varies; countryCode is exact)
  SPL:{cc:'SA',re:/pro|professional|roshn/i},
  MAR:{cc:'MA',re:/botola/i},
  UAE:{cc:'AE',re:/pro|arabian gulf/i},
  EGY:{cc:'EG',re:/premier/i}};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let S={};try{S=JSON.parse(fs.readFileSync('standings.json','utf8'))}catch{}
let ST={ids:{},calls:0,day:''};try{const o=JSON.parse(fs.readFileSync('hlt.json','utf8'));if(o.day)ST=o}catch{}
const day=new Date().toISOString().slice(0,10);
if(ST.day!==day)ST={ids:ST.ids,calls:0,day};
const get=async u=>{const r=await fetch(u,{headers:{'x-rapidapi-key':KEY}});ST.calls++;if(!r.ok)throw new Error('HTTP '+r.status);return r.json()};
// Arabic team names: explicit per-club map, no pattern matching (see arnames.json).
// Each entry carries either a source for the name (verified) or verified:false for names
// not yet checked against the club's own site, its federation, or three independent
// Arabic outlets. A null ar means print the club in Latin until a source is found.
let NAMES={};
try{NAMES=JSON.parse(fs.readFileSync('arnames.json','utf8'))}catch(e){console.log('arnames err',String(e).slice(0,60))}
const arName=n=>{const e=NAMES[n];return e&&e.ar?e.ar:null};
const unverified=()=>Object.entries(NAMES).filter(([,e])=>!e.verified&&e.ar).length;
const latin=()=>Object.entries(NAMES).filter(([,e])=>!e.ar).map(([n])=>n);
// One-off: does Highlightly list the Arab cups? Store the COMPLETE league list for
// the four countries in hlt.json (already committed) so the answer is a record, not a
// claim. Runs once - 4 calls on the first refresh after this ships, none afterwards.
if(!ST.cups){
  ST.cups={};
  for(const [cc,name] of [['SA','Saudi Arabia'],['EG','Egypt'],['MA','Morocco'],['AE','United Arab Emirates']]){
    try{
      const j=await get('https://soccer.highlightly.net/leagues?countryCode='+cc+'&limit=100');await sleep(1500);
      ST.cups[cc]={country:name,count:(j.data||[]).length,
        leagues:(j.data||[]).map(l=>({id:l.id,name:l.name,seasons:(l.seasons||[]).map(x=>typeof x==='number'?x:x.season).filter(Boolean).slice(-3)}))};
      console.log('cups',cc,ST.cups[cc].count);
    }catch(e){ST.cups[cc]={country:name,error:String(e).slice(0,80)}}
  }
}
let changed=false;
for(const [code,cfg] of Object.entries(WANT)){
  const cur=S[code];
  if(cur&&cur.src==='hl'&&Date.now()-Date.parse(cur.updated)<3*3600e3)continue; // fresh enough
  if(ST.calls>=40){console.log('call budget reached');break}
  try{
    let meta=ST.ids[code];
    if(!meta){
      const j=await get('https://soccer.highlightly.net/leagues?countryCode='+cfg.cc+'&limit=100');await sleep(1500);
      const hits=(j.data||[]).filter(l=>cfg.re.test(l.name||''));
      const hit=hits.sort((a,b)=>(a.name||'').length-(b.name||'').length)[0];
      if(hit){const seasons=(hit.seasons||[]).map(s=>typeof s==='number'?s:s.season).filter(Boolean);
        meta={id:hit.id,season:Math.max(...seasons)}}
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
console.log('tables done calls',ST.calls,'changed',changed,'unverified',unverified(),'latin',latin().join(',')||'none');
