// Per-match details from football-data.org free tier (rate limit 10 calls/min). Saves details/<id>.json; keeps finished ones.
import fs from 'fs';
const T=process.env.FOOTBALL_DATA_TOKEN; if(!T) throw new Error('token missing');
fs.mkdirSync('details',{recursive:true});
const D=JSON.parse(fs.readFileSync('data.json','utf8'));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const api=async p=>{const r=await fetch('https://api.football-data.org/v4'+p,{headers:{'X-Auth-Token':T}});await sleep(6600);if(!r.ok){console.log(p,r.status);return null}return r.json()};
const ex=id=>{try{return JSON.parse(fs.readFileSync(`details/${id}.json`,'utf8'))}catch{return null}};
const rank={in:0,post:1,pre:2};
const todo=D.matches.filter(m=>{if(String(m.id).startsWith('t'))return false;const e=ex(m.id);if(e&&e.final)return false;if(m.state==='pre')return m.localDay===D.today&&!e;return true}).sort((a,b)=>rank[a.state]-rank[b.state]).slice(0,8);
const probe={};
for(const m of todo){
  const e=ex(m.id)||{};
  const j=await api('/matches/'+m.id);
  if(!j)continue;
  for(const k of Object.keys(j))probe[k]=true;
  for(const k of Object.keys(j.homeTeam||{}))probe['homeTeam.'+k]=true;
  let h=e.h2h;
  if(!h){const x=await api(`/matches/${m.id}/head2head?limit=5`);if(x)h={aggregates:x.aggregates,matches:(x.matches||[]).map(q=>({date:q.utcDate,home:q.homeTeam.shortName||q.homeTeam.name,away:q.awayTeam.shortName||q.awayTeam.name,hs:q.score?.fullTime?.home,as:q.score?.fullTime?.away}))}}
  const T2=t=>({coach:t.coach?.name,formation:t.formation,lineup:(t.lineup||[]).map(p=>({n:p.name,pos:p.position,no:p.shirtNumber})),bench:(t.bench||[]).map(p=>({n:p.name,pos:p.position,no:p.shirtNumber}))});
  const d={fetchedAt:new Date().toISOString(),final:j.status==='FINISHED',status:j.status,summary:{...m,state:j.status==='FINISHED'||j.status==='AWARDED'?'post':(j.status==='IN_PLAY'||j.status==='PAUSED'?'in':m.state),homeScore:j.score?.fullTime?.home!=null?String(j.score.fullTime.home):m.homeScore,awayScore:j.score?.fullTime?.away!=null?String(j.score.fullTime.away):m.awayScore},venue:j.venue,attendance:j.attendance,matchday:j.matchday,stage:j.stage,
    referees:(j.referees||[]).map(r=>r.name),score:j.score,minute:j.minute,injuryTime:j.injuryTime,
    goals:(j.goals||[]).map(g=>({min:g.minute,extra:g.injuryTime,team:g.team?.shortName||g.team?.name,scorer:g.scorer?.name,assist:g.assist?.name,type:g.type})),
    bookings:(j.bookings||[]).map(b=>({min:b.minute,team:b.team?.shortName||b.team?.name,player:b.player?.name,card:b.card})),
    subs:(j.substitutions||[]).map(s=>({min:s.minute,team:s.team?.shortName||s.team?.name,out:s.playerOut?.name,in:s.playerIn?.name})),
    home:T2(j.homeTeam||{}),away:T2(j.awayTeam||{}),h2h:h};
  fs.writeFileSync(`details/${m.id}.json`,JSON.stringify(d));
}
if(todo.length)fs.writeFileSync('details/_probe.json',JSON.stringify({at:new Date().toISOString(),matchKeys:Object.keys(probe)}));
// دمج الدقيقة الحقيقية من details/<id>.json في data.json (بلا دقائق مخترعة)
let _merged=0;
for(const m of D.matches){
  if(String(m.id).startsWith('t'))continue;
  const _d=ex(m.id);if(!_d)continue;
  if(m.state==='in'){
    if(_d.minute!=null&&m.minute!==String(_d.minute)){m.minute=String(_d.minute);_merged++}
    if(_d.status==='PAUSED'){if(!m.ht){m.ht=1;_merged++}}
    else if(m.ht){delete m.ht;_merged++}
  }
  else if(m.state==='post'&&(m.minute||m.ht)){delete m.minute;delete m.ht;_merged++}
}
if(_merged)fs.writeFileSync('data.json',JSON.stringify(D));
console.log('details fetched',todo.length,'minutes merged',_merged);
