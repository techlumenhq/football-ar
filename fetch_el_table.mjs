// Europa League table from TheSportsDB free API (key 123), league id 4481.
// NOTE (verified 2026-12-10): lookuptable.php returns an EMPTY body for the
// Europa League on the free tier (the same endpoint returns a table for the
// Premier League, so the endpoint works — EL simply has no table data there).
// This script therefore writes standings.json['EL'] ONLY when the endpoint
// returns a full table (>=30 rows); otherwise it leaves standings.json
// untouched and the EL league page renders without a table section, exactly
// like CAFCL/CAFCC today. Never fails the build.
import fs from 'fs';
const B='https://www.thesportsdb.com/api/v1/json/123';
const LEAGUE='4481', SEASON='2026-2027', MIN_ROWS=30, MAX_AGE_H=6;
let S={};try{S=JSON.parse(fs.readFileSync('standings.json','utf8'))}catch{}
const cur=S['EL'];
if(cur&&cur.src==='tsdb'&&Date.now()-Date.parse(cur.updated)<MAX_AGE_H*3600e3){console.log('EL table fresh');process.exit(0)}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let rows=null;
for(let i=0;i<2;i++){
  try{
    const r=await fetch(`${B}/lookuptable.php?l=${LEAGUE}&s=${SEASON}`);
    const t=await r.text();
    if(r.ok&&t&&t[0]==='{'){const j=JSON.parse(t);if(Array.isArray(j.table))rows=j.table}
  }catch(e){console.log('fetch err',String(e).slice(0,60))}
  if(rows)break;
  await sleep(4000);
}
if(!rows||rows.length<MIN_ROWS){console.log('EL table unavailable, rows:',rows?rows.length:0,'(endpoint returns empty for EL on the free tier); keeping previous standings.json');process.exit(0)}
// Arabic team names: reuse the regex list maintained in fetch_arab.mjs
let AR=[];
try{const src=fs.readFileSync('fetch_arab.mjs','utf8');
  for(const m of src.matchAll(/\[\s*(\/[^\n]*?\/)\s*,\s*'([^']+)'\s*\]/g))AR.push([new RegExp(m[1].slice(1,-1)),m[2]]);
}catch(e){console.log('armap err',String(e).slice(0,60))}
const arName=n=>{const k=String(n||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();for(const[r,a]of AR)if(r.test(k))return a;return null};
const n=v=>parseInt(v||0,10)||0;
S['EL']={season:'2026',updated:new Date().toISOString(),src:'tsdb',
  table:rows.map(r=>({pos:n(r.intRank),team:r.strTeam,teamAr:arName(r.strTeam)||undefined,logo:r.strBadge||'',
    p:n(r.intPlayed),w:n(r.intWin),d:n(r.intDraw),l:n(r.intLoss),
    gf:n(r.intGoalsFor),ga:n(r.intGoalsAgainst),gd:n(r.intGoalDifference),pts:n(r.intPoints),
    form:(r.strForm||'').replace(/[^WDL]/g,'')||''}))};
fs.writeFileSync('standings.json',JSON.stringify(S));
console.log('EL table ok',rows.length,'rows');
