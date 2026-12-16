fetch('data.json').then(r=>r.json()).then(D=>{const up=D.matches.filter(m=>m.state==='pre').sort((a,b)=>a.date.localeCompare(b.date)).slice(0,6);if(!up.length)return;
const when=m=>(m.tzs&&m.tzs.ma)?m.tzs.ma+' بتوقيت المغرب':m.localTime+' GMT';
document.getElementById('previews').innerHTML='<h2>المباريات القادمة</h2>'+up.map(m=>`<div class="card"><h3>${m.homeAr||m.home} ضد ${m.awayAr||m.away}</h3><div class="m">${m.leagueAr} · ${m.localDay} ${when(m)}${m.tv?' · '+m.tv:''}</div></div>`).join('')});
