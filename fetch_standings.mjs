// League tables from football-data.org free tier (10 calls/min). Keeps previous file if a call fails.
import fs from 'fs';
import { writeCache } from './cache.mjs';
const T=process.env.FOOTBALL_DATA_TOKEN; if(!T){console.log('no token');process.exit(0)}
const codes=['PL','PD','SA','BL1','FL1','CL'];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let out={};try{out=JSON.parse(fs.readFileSync('standings.json','utf8'))}catch{}
const fresh=Object.values(out).length&&Date.now()-Math.min(...Object.values(out).map(v=>Date.parse(v.updated)))<25*60000;
if(fresh){console.log('standings fresh');process.exit(0)}
for(const c of codes){
  try{
    const r=await fetch(`https://api.football-data.org/v4/competitions/${c}/standings`,{headers:{'X-Auth-Token':T}});
    if(!r.ok){console.log(c,r.status);await sleep(6600);continue}
    const j=await r.json();
    const s=(j.standings||[]).find(x=>x.type==='TOTAL')||(j.standings||[])[0];
    if(!s||!(s.table||[]).length){console.log(c,'empty table, keeping cached');await sleep(6600);continue}
    out[c]={season:j.season?.startDate?.slice(0,4),matchday:j.season?.currentMatchday,updated:new Date().toISOString(),
      table:s.table.map(t=>({pos:t.position,team:t.team.shortName||t.team.name,logo:t.team.crest,p:t.playedGames,w:t.won,d:t.draw,l:t.lost,gf:t.goalsFor,ga:t.goalsAgainst,gd:t.goalDifference,pts:t.points,form:t.form||''}))};
  }catch(e){console.log(c,String(e))}
  await sleep(6600);
}
writeCache('standings.json',out);
console.log('standings',Object.keys(out).join(','));
