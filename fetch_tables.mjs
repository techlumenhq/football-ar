// Arab league standings via Highlightly free plan (100 calls/day shared budget; this uses <= 8/day after warmup).
// Terms (highlightly.net/terms/) allow storing and displaying the data on our own site. Never fails the build.
import fs from 'fs';
import { keepGood, writeCache } from './cache.mjs';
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
// Resolve by provider team id first, then by league + club name. Name alone is not
// enough: two different clubs can carry one English name (CR Khemis Zemamra in the
// Botola and CR Khemis Zemamra in the Coupe du Trone are not the same club).
const IDX={},BYID={};
for(const [k,e] of Object.entries(NAMES)){if(!e||typeof e!=='object')continue;IDX[(e.league?e.league+'|':'')+k]=e;if(e.id!=null)BYID[String(e.id)]=e}
let namesDirty=false;
const arName=(code,tid,n)=>{if(tid!=null&&BYID[String(tid)])return BYID[String(tid)].ar||null;const e=IDX[code+'|'+n];return e&&e.ar?e.ar:null};
const learnId=(code,tid,n)=>{if(tid==null)return;const e=IDX[code+'|'+n];if(e&&e.id!==tid){e.id=tid;namesDirty=true}};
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
// One-off: do the Highlightly cup competitions carry fixtures? hlt.json holds the
// league ids from the listing probe; this asks each one for its latest season's
// matches. 4 calls once, then never again (ST.cupfx exists).
if(ST.cups&&!ST.cupfx){
  ST.cupfx={};
  for(const [cc,id,season] of [['MA','700306',2025],['EG','608398',2026],['AE','477344',2022],['SA','429688',2024]]){
    try{
      const j=await get(`https://soccer.highlightly.net/matches?leagueId=${id}&season=${season}&limit=100`);await sleep(1500);
      const arr=(j&&j.data)||[];
      ST.cupfx[id]={country:cc,season,count:arr.length,first:arr.length?arr[0].date:null,last:arr.length?arr[arr.length-1].date:null,
        sample:arr.slice(0,3).map(x=>({d:x.date,h:x.homeTeam&&x.homeTeam.name,a:x.awayTeam&&x.awayTeam.name,st:x.state&&x.state.description}))};
      console.log('cupfx',cc,id,arr.length);
    }catch(e){ST.cupfx[id]={country:cc,season,error:String(e).slice(0,80)}}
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
    const rows=g.standings||[];
    if(!rows.length){console.log(code,'empty table, keeping cached rows');continue}
    S[code]={season:String(meta.season),updated:new Date().toISOString(),src:'hl',
      table:rows.map(r=>(learnId(code,r.team?.id,r.team?.name),{pos:r.position,team:r.team?.name,teamAr:arName(code,r.team?.id,r.team?.name)||undefined,logo:r.team?.logo||'',
        p:r.total?.games??0,w:r.total?.wins??0,d:r.total?.draws??0,l:r.total?.loses??0,
        gf:r.total?.scoredGoals??0,ga:r.total?.receivedGoals??0,gd:(r.total?.scoredGoals??0)-(r.total?.receivedGoals??0),pts:r.points??0,form:''}))};
    changed=true;console.log(code,'ok',g.standings.length);
  }catch(e){console.log(code,'err',String(e).slice(0,80))}
}
writeCache('standings.json',S);
writeCache('hlt.json',ST);
if(namesDirty){fs.writeFileSync('arnames.json',JSON.stringify(NAMES,null,1));console.log('arnames.json updated with provider team ids')}
console.log('tables done calls',ST.calls,'changed',changed,'unverified',unverified(),'latin',latin().join(',')||'none');
