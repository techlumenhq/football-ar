// football-data.org adapter (free tier). Needs env FOOTBALL_DATA_TOKEN. UNTESTED: no key yet.
import fs from 'fs';
const T=process.env.FOOTBALL_DATA_TOKEN; if(!T) throw new Error('FOOTBALL_DATA_TOKEN missing');
const COMP={PL:['الدوري الإنجليزي الممتاز','beIN SPORTS'],PD:['الدوري الإسباني','beIN SPORTS'],FL1:['الدوري الفرنسي','beIN SPORTS'],
 BL1:['الدوري الألماني','MBC Action / شاهد'],SA:['الدوري الإيطالي',null],CL:['دوري أبطال أوروبا','beIN SPORTS']};
const iso=d=>d.toISOString().slice(0,10),n=new Date();
const from=iso(new Date(n-864e5)),to=iso(new Date(+n+3*864e5));
const r=await fetch(`https://api.football-data.org/v4/matches?dateFrom=${from}&dateTo=${to}&competitions=${Object.keys(COMP).join(',')}`,{headers:{'X-Auth-Token':T}});
if(!r.ok) throw new Error('HTTP '+r.status);
const j=await r.json();
const st={SCHEDULED:'pre',TIMED:'pre',IN_PLAY:'in',PAUSED:'in',FINISHED:'post'};
let prev={};try{prev=JSON.parse(fs.readFileSync('data.json','utf8'))}catch{}
const prevById=Object.fromEntries((prev.matches||[]).map(x=>[String(x.id),x]));
const matches=j.matches.map(m=>({id:String(m.id),league:m.competition.code,leagueAr:COMP[m.competition.code][0],tv:COMP[m.competition.code][1],
 date:m.utcDate,state:st[m.status]||'post',home:m.homeTeam.shortName||m.homeTeam.name,homeLogo:m.homeTeam.crest,homeScore:String(m.score.fullTime.home??0),
 away:m.awayTeam.shortName||m.awayTeam.name,awayLogo:m.awayTeam.crest,awayScore:String(m.score.fullTime.away??0)}));
// A match that already had a final score is never downgraded back to scheduled.
// The free tier's status field can lag or reset; trusting it blindly erased four finished results on 14 Dec.
let kept=0;
for(const m of matches){const p=prevById[m.id];if(p&&p.state==='post'&&m.state!=='post'){m.state='post';m.homeScore=p.homeScore;m.awayScore=p.awayScore;kept++}}
if(kept)console.log('kept final scores for',kept,'matches the provider reported as not finished');
fs.writeFileSync('data.json',JSON.stringify({generated:new Date().toISOString(),matches}));
