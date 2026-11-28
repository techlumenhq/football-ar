// Highlightly free plan (100 calls/day). Second live source: only called for leagues that have a match in its live window.
// Terms (highlightly.net/terms/) allow storing and displaying the data in our own site. Never fails the build.
import fs from 'fs';
const KEY=process.env.HIGHLIGHTLY_KEY;if(!KEY){console.log('no key');process.exit(0)}
const LGS={CAFCL:'CAF Champions League',CAFCC:'CAF Confederation Cup',MAR:'Botola Pro',PD:'La Liga'};
const DAILY_CAP=80,MIN_GAP=9*60e3,now=Date.now(),day=new Date(now).toISOString().slice(0,10);
let S={day,calls:0,last:{}};try{const o=JSON.parse(fs.readFileSync('hl.json','utf8'));if(o.day===day)S=o}catch{}
const D=JSON.parse(fs.readFileSync('data.json','utf8'));
const inWin=m=>{const e=now-Date.parse(m.date);return e>=-5*60e3&&e<3.3*3600e3&&m.state!=='post'};
const need=Object.keys(LGS).filter(k=>D.matches.some(m=>m.league===k&&inWin(m))&&now-(S.last[k]||0)>=MIN_GAP).sort((a,b)=>(S.last[a]||0)-(S.last[b]||0));
if(!need.length||S.calls>=DAILY_CAP){console.log('hl skip',need.length,S.calls);fs.writeFileSync('hl.json',JSON.stringify(S));process.exit(0)}
const k=need[0];
const nm=t=>String(t||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\b(fc|cf|ac|sc|afc|club|deportivo|real|de|the|renaissance|sportive|sport)\b/g,'').replace(/[^a-z0-9 ]/g,' ').split(/\s+/).filter(w=>w.length>2);
const ov=(a,b)=>{const x=nm(a),y=nm(b);return x.some(w=>y.includes(w))};
try{
  const r=await fetch(`https://soccer.highlightly.net/matches?date=${day}&limit=50&leagueName=${encodeURIComponent(LGS[k])}`,{headers:{'x-rapidapi-key':KEY}});
  S.calls++;S.last[k]=now;S.rem=r.headers.get('x-ratelimit-requests-remaining');
  if(!r.ok)throw new Error('HTTP '+r.status);
  const j=await r.json();let n=0;
  for(const x of j.data||[]){
    const d=(x.state&&x.state.description)||'',sc=x.state&&x.state.score&&x.state.score.current;
    if(/not started|postponed|cancel|abandon/i.test(d)||!sc)continue;
    const m=D.matches.find(m=>m.league===k&&Math.abs(Date.parse(x.date)-Date.parse(m.date))<=3*3600e3&&ov(x.homeTeam.name,m.home)&&ov(x.awayTeam.name,m.away));
    if(!m)continue;
    const [h,a]=sc.split('-').map(s=>s.trim());
    if(/finished|full time|after/i.test(d)){m.state='post';m.homeScore=h;m.awayScore=a;delete m.minute;delete m.ht}
    else if(now-Date.parse(m.date)<3.3*3600e3){m.state='in';m.homeScore=h;m.awayScore=a;m.hl=1;
      if(/half.?time|break/i.test(d)){m.ht=1;delete m.minute}else{delete m.ht;if(x.state.clock!=null)m.minute=String(x.state.clock)}}
    n++;
  }
  S.lastN=n;fs.writeFileSync('data.json',JSON.stringify(D));console.log('hl',k,'applied',n,'rem',S.rem);
}catch(e){S.err=String(e).slice(0,80);console.log('hl error',S.err)}
fs.writeFileSync('hl.json',JSON.stringify(S));
