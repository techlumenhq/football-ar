// football-data.org adapter (free tier). Needs env FOOTBALL_DATA_TOKEN. UNTESTED: no key yet.
import fs from 'fs';
const T=process.env.FOOTBALL_DATA_TOKEN; if(!T) throw new Error('FOOTBALL_DATA_TOKEN missing');
const COMP={PL:['الدوري الإنجليزي الممتاز','beIN SPORTS'],PD:['الدوري الإسباني','beIN SPORTS'],FL1:['الدوري الفرنسي','beIN SPORTS'],
 BL1:['الدوري الألماني','MBC Action / شاهد'],SA:['الدوري الإيطالي',null],CL:['دوري أبطال أوروبا','beIN SPORTS']};
const iso=d=>d.toISOString().slice(0,10),n=new Date();
const from=iso(new Date(n-864e5)),to=iso(new Date(+n+3*864e5));
// Retry a few times before failing the run. On 28 Dec the provider answered HTTP 500
// three cycles in a row and the whole pipeline died at this first step, so the site
// stopped updating although only one upstream call was down.
let r, lastErr;
for(let attempt=1;attempt<=4;attempt++){
  try{
    r=await fetch(`https://api.football-data.org/v4/matches?dateFrom=${from}&dateTo=${to}&competitions=${Object.keys(COMP).join(',')}`,{headers:{'X-Auth-Token':T}});
    if(r.ok) break;
    lastErr=new Error('HTTP '+r.status);
    if(r.status!==429&&r.status<500) break;
  }catch(e){lastErr=e;}
  console.log('football-data.org attempt '+attempt+' failed: '+(lastErr&&lastErr.message));
  if(attempt<4) await new Promise(res=>setTimeout(res,attempt*4000));
}
if(!r||!r.ok) throw lastErr||new Error('fetch failed');
const j=await r.json();
const st={SCHEDULED:'pre',TIMED:'pre',IN_PLAY:'in',PAUSED:'in',FINISHED:'post'};
let prev={};try{prev=JSON.parse(fs.readFileSync('data.json','utf8'))}catch{}
const prevById=Object.fromEntries((prev.matches||[]).map(x=>[String(x.id),x]));
const matches=j.matches.map(m=>({id:String(m.id),league:m.competition.code,leagueAr:COMP[m.competition.code][0],tv:COMP[m.competition.code][1],
 date:m.utcDate,state:st[m.status]||'post',home:m.homeTeam.shortName||m.homeTeam.name,homeLogo:m.homeTeam.crest,homeScore:String(m.score.fullTime.home??0),
 away:m.awayTeam.shortName||m.awayTeam.name,awayLogo:m.awayTeam.crest,awayScore:String(m.score.fullTime.away??0)}));
let kept=0;
for(const m of matches){const p=prevById[m.id];if(p&&p.state==='post'&&m.state!=='post'){m.state='post';m.homeScore=p.homeScore;m.awayScore=p.awayScore;kept++}}
if(kept)console.log('kept final scores for',kept,'matches the provider reported as not finished');
// Verified finals live in results_ledger.json: a result confirmed from a club or league source
// outranks a provider that still reports the match as scheduled.
let ledger={};try{ledger=JSON.parse(fs.readFileSync('results_ledger.json','utf8'))}catch{}
let fromLedger=0;
for(const m of matches){const L=ledger[m.id];if(L){if(m.state!=='post'||String(m.homeScore)!==String(L.hs)||String(m.awayScore)!==String(L.as)){fromLedger++}m.state='post';m.homeScore=String(L.hs);m.awayScore=String(L.as)}}
if(fromLedger)console.log('applied',fromLedger,'verified results from results_ledger.json');
// Corrected kickoffs (kickoff_overrides.json): when a club or the league moves a
// fixture the provider can keep the original time, so the verified time wins.
let OV={};try{OV=JSON.parse(fs.readFileSync('kickoff_overrides.json','utf8'))}catch{}
for(const m of matches){const o=OV[m.id];if(o&&o.date){if(m.date!==o.date)console.log('kickoff override:',m.id,m.home,'vs',m.away,m.date,'->',o.date,'|',String(o.source||'').slice(0,70));m.date=o.date;if(o.venue)m.venue=o.venue}}
fs.writeFileSync('data.json',JSON.stringify({generated:new Date().toISOString(),matches}));
