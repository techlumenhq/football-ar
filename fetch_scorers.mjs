// Top scorers from football-data.org free tier (10 calls/min). Keeps previous data if a call fails. Never fails the build.
import fs from 'fs';
const T=process.env.FOOTBALL_DATA_TOKEN; if(!T){console.log('no token');process.exit(0)}
const codes=['PL','PD','SA','BL1','FL1','CL'];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let out={};try{out=JSON.parse(fs.readFileSync('scorers.json','utf8'))}catch{}
const vals=Object.values(out).filter(v=>v&&v.updated);
if(vals.length&&Date.now()-Math.min(...vals.map(v=>Date.parse(v.updated)))<25*60000){console.log('scorers fresh');process.exit(0)}
for(const c of codes){
  try{
    const r=await fetch(`https://api.football-data.org/v4/competitions/${c}/scorers?limit=20`,{headers:{'X-Auth-Token':T}});
    if(!r.ok){console.log(c,r.status);await sleep(6600);continue}
    const j=await r.json();
    out[c]={season:j.season?.startDate?.slice(0,4),updated:new Date().toISOString(),
      list:(j.scorers||[]).map(s=>({name:s.player?.name,team:s.team?.shortName||s.team?.name,teamLogo:s.team?.crest,goals:s.goals??0,assists:s.assists??0,pen:s.penalties??0,played:s.playedMatches??0}))};
  }catch(e){console.log(c,String(e))}
  await sleep(6600);
}
fs.writeFileSync('scorers.json',JSON.stringify(out));
console.log('scorers',Object.keys(out).join(','));
