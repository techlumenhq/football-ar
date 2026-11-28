// Arab leagues from TheSportsDB free API (key 123). Terms (docs_terms_of_use.php) allow public display and ads on the free tier.
// Writes arab.json (cache) and appends matches to data.json. Never fails the build.
import fs from 'fs';
const B='https://www.thesportsdb.com/api/v1/json/123';
const LG={'4668':['SPL','الدوري السعودي للمحترفين'],'4829':['EGY','الدوري المصري الممتاز'],'4678':['UAE','دوري الإمارات للمحترفين'],'4520':['MAR','البطولة الاحترافية المغربية'],'4720':['CAFCL','دوري أبطال إفريقيا'],'5057':['CAFCC','كأس الكونفدرالية الأفريقية']};
const AR=[[/hilal.*(omdurman|sudan)|omdurman/,'الهلال السوداني'],[/merreikh|merrikh/,'المريخ'],[/sundowns/,'صنداونز'],[/orlando pirates/,'أورلاندو بيراتس'],[/kaizer/,'كايزر تشيفز'],[/mazembe/,'مازيمبي'],[/esperance/,'الترجي'],[/etoile.*sahel|sahel/,'النجم الساحلي'],[/belouizdad/,'شباب بلوزداد'],[/kabylie/,'شبيبة القبائل'],[/mc alger|mouloudia.*alger/,'مولودية الجزائر'],[/usm alger/,'اتحاد الجزائر'],[/setif/,'وفاق سطيف'],[/constantine/,'شباب قسنطينة'],[/simba/,'سيمبا'],[/young africans|yanga/,'يانغ أفريكانز'],[/horoya/,'هوروويا'],[/asec/,'أسيك ميموزا'],[/malien/,'ستاد مالي'],[/zesco/,'زيسكو'],[/petro/,'بترو أتلتيكو'],[/enyimba/,'إنييمبا'],[/stellenbosch/,'ستيلينبوش'],[/usm|union sportive/,'الاتحاد الرياضي'],[/hilal/,'الهلال'],[/dhafra|zafra/,'الظفرة'],[/tiznit/,'أمل تزنيت'],[/nassr|nasr.*(riyadh|saudi)|^al-?nasr$/,'النصر'],[/ittihad.*alex|alex.*ittihad|etihad.*alex/,'الاتحاد السكندري'],[/ittihad|etihad/,'الاتحاد'],[/ahli.*(dubai|shabab)|shabab.*ahli/,'شباب الأهلي'],[/bank.*ahly|ahly.*bank/,'بنك الأهلي'],[/ahly|ahli/,'الأهلي'],
[/ettifaq|ittifaq/,'الاتفاق'],[/taawoun|taawon/,'التعاون'],[/shabab/,'الشباب'],[/fateh/,'الفتح'],[/fayha/,'الفيحاء'],[/khaleej/,'الخليج'],[/raed/,'الرائد'],[/riyadh/,'الرياض'],[/damac/,'ضمك'],[/okhdood|ukhdood/,'الأخدود'],[/kholood/,'الخلود'],[/qadsiah|qadisiyah/,'القادسية'],[/najma/,'النجمة'],[/neom/,'نيوم'],[/abha/,'أبها'],[/hazem/,'الحزم'],[/orobah|oruba/,'العروبة'],[/jabalain/,'الجبلين'],[/wehda|wihda|wahda/,'الوحدة'],
[/zamalek/,'الزمالك'],[/pyramids/,'بيراميدز'],[/ceramica|cleopatra/,'سيراميكا كليوباترا'],[/masry|misri/,'المصري البورسعيدي'],[/enppi/,'إنبي'],[/future/,'فيوتشر'],[/smouha/,'سموحة'],[/gaish|geish|gaysh/,'طلائع الجيش'],[/degla/,'وادي دجلة'],[/ismaily|ismaili/,'الإسماعيلي'],[/haras|hodoud/,'حرس الحدود'],[/modern/,'مودرن سبورت'],[/zed/,'زد'],[/pharco/,'فاركو'],[/gouna/,'الجونة'],[/kahrab/,'كهرباء الإسماعيلية'],[/mahalla/,'بلدية المحلة'],[/national bank|nbe/,'البنك الأهلي'],[/talaea|tala'ea/,'طلائع الجيش'],[/mokawloon|arab contractors/,'المقاولون العرب'],[/ain\b/,'العين'],[/jazira/,'الجزيرة'],[/sharjah/,'الشارقة'],[/wasl/,'الوصل'],[/ajman/,'عجمان'],[/bani yas/,'بني ياس'],[/khor fakkan/,'خورفكان'],[/kalba/,'كلباء'],[/bataeh/,'البطائح'],[/dibba/,'دبا الفجيرة'],[/fujairah/,'الفجيرة'],[/ras al/,'رأس الخيمة'],[/wydad/,'الوداد البيضاوي'],[/raja/,'الرجاء البيضاوي'],[/berkane/,'نهضة بركان'],[/\bfar\b|a\.?s\.? far|army/,'الجيش الملكي'],[/fus|fath.*union|rabat/,'الفتح الرياضي'],[/maghreb.*fes|moghreb.*fes|mas fes|fez/,'المغرب الفاسي'],[/hassania|agadir/,'حسنية أكادير'],[/difaa|jadida/,'الدفاع الحسني الجديدي'],[/safi/,'أولمبيك آسفي'],[/tanger|tangier/,'اتحاد طنجة'],[/oujda|mco/,'مولودية وجدة'],[/zemamra/,'نهضة الزمامرة'],[/youssoufia|berrechid/,'يوسفية برشيد'],[/dcheira/,'أولمبيك الدشيرة'],[/kawkab|marrakech/,'الكوكب المراكشي'],[/tetouan|tetuan/,'المغرب التطواني'],[/mohammedia|mohamedia/,'شباب المحمدية'],[/touarga/,'اتحاد تواركة'],[/salmi|salam/,'شباب السوالم'],[/benguerir|ben guerir/,'شباب بن جرير'],[/ain/,'العين'],[/nasr/,'النصر']];
const arName=n=>{const k=n.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();for(const[r,a]of AR)if(r.test(k))return a;return null};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let LASTERR='';const get=async u=>{for(let i=0;i<2;i++){try{const r=await fetch(u);const t=await r.text();if(r.ok&&t[0]==='{')return JSON.parse(t);LASTERR=r.status+' '+t.slice(0,40)}catch(x){LASTERR=String(x).slice(0,60)}await sleep(4000)}return null};
const iso=t=>t.toISOString().slice(0,10),now=Date.now();
const ST=s=>/^(NS|TBD|)$/i.test(s||'')?'pre':/^(FT|AET|PEN|AOT|AWD|WO)$/i.test(s)?'post':/^(PST|CANC|ABD|SUSP|INT)$/i.test(s)?'skip':'in';
let cache={};try{cache=JSON.parse(fs.readFileSync('arab.json','utf8'))}catch{}
const E=cache.events||{};
let ok=0,fail=0,consec=0,lastErr='';
outer:for(const k of [0,1,-1,2]){
  for(const id of Object.keys(LG)){
    const j=await get(`${B}/eventsday.php?d=${iso(new Date(now+k*864e5))}&l=${id}`);await sleep(2500);
    if(!j){fail++;consec++;if(consec>=4)break outer;continue}
    consec=0;ok++;
    for(const e of j.events||[]){
      if(!e.strTimestamp||!e.strHomeTeam)continue;
      E[e.idEvent]={id:'t'+e.idEvent,league:LG[id][0],leagueAr:LG[id][1],date:e.strTimestamp.slice(0,19)+'Z',status:e.strStatus||'',
        home:e.strHomeTeam,away:e.strAwayTeam,homeLogo:e.strHomeTeamBadge||'',awayLogo:e.strAwayTeamBadge||'',
        homeScore:e.intHomeScore??'',awayScore:e.intAwayScore??'',venue:e.strVenue||'',round:e.intRound||''};
    }
  }
}
// live scores (current minute): used when the free endpoint answers
const L=await get(`${B}/livescore.php?s=Soccer`);
if(L)for(const x of L.livescore||[]){const e=E[x.idEvent];if(!e)continue;
  e.status=x.strStatus||e.status;e.homeScore=x.intHomeScore??e.homeScore;e.awayScore=x.intAwayScore??e.awayScore;e.minute=x.strProgress||'';e.liveAt=new Date().toISOString()}
// fallback for started matches the live feed did not refresh: single-event lookup (max 6 per run)
let lk=0;
for(const e of Object.values(E)){
  if(lk>=6)break;
  const el=now-Date.parse(e.date);
  if(el<0||el>5*3600e3||ST(e.status)==='post'||(e.liveAt&&now-Date.parse(e.liveAt)<4*60e3))continue;
  const j=await get(`${B}/lookupevent.php?id=${e.id.slice(1)}`);lk++;await sleep(2300);
  const x=j&&j.events&&j.events[0];if(!x)continue;
  e.status=x.strStatus||e.status;e.homeScore=x.intHomeScore??e.homeScore;e.awayScore=x.intAwayScore??e.awayScore;
}
for(const [k,e] of Object.entries(E)){if(now-Date.parse(e.date)>4*864e5)delete E[k]}
fs.writeFileSync('arab.json',JSON.stringify({updated:new Date().toISOString(),stats:{ok,fail,err:LASTERR},events:E}));
const D=JSON.parse(fs.readFileSync('data.json','utf8'));
const have=new Set(D.matches.map(m=>m.id));
for(const e of Object.values(E)){
  let st=ST(e.status);if(st==='skip'||have.has(e.id))continue;
  if(st==='in'&&now-Date.parse(e.date)>3.3*3600e3)st='post';
  if(st==='pre'&&now-Date.parse(e.date)>3.3*3600e3)continue;
  const live=st==='in';
  D.matches.push({id:e.id,league:e.league,leagueAr:e.leagueAr,tv:null,date:e.date,state:st,home:e.home,homeAr:arName(e.home)||e.home,homeLogo:e.homeLogo,
    homeScore:String(e.homeScore||0),away:e.away,awayAr:arName(e.away)||e.away,awayLogo:e.awayLogo,awayScore:String(e.awayScore||0),
    minute:live&&e.minute?e.minute:undefined,ht:live&&/^HT$/i.test(e.status)?1:undefined,src:'tsdb'});
}
fs.writeFileSync('data.json',JSON.stringify(D));
console.log('lookups',lk,'arab ok',ok,'fail',fail,'events',Object.keys(E).length,'live',!!L);
