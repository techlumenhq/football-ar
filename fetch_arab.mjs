// Arab leagues from TheSportsDB free API (key 123). Terms (docs_terms_of_use.php) allow public display and ads on the free tier.
// Writes arab.json (cache) and appends matches to data.json. Never fails the build.
import fs from 'fs';
const B='https://www.thesportsdb.com/api/v1/json/123';
const LG={'4668':['SPL','الدوري السعودي للمحترفين'],'4829':['EGY','الدوري المصري الممتاز'],'4678':['UAE','دوري الإمارات للمحترفين'],'4520':['MAR','البطولة الاحترافية المغربية'],'4720':['CAFCL','دوري أبطال إفريقيا'],'5057':['CAFCC','كأس الكونفدرالية الأفريقية'],'4481':['EL','الدوري الأوروبي'],'4329':['CHA','دوري البطولة الإنجليزية'],'4330':['SCO','الدوري الاسكتلندي الممتاز'],'4336':['GRE','الدوري اليوناني الممتاز'],'4337':['ERE','الدوري الهولندي الممتاز'],'4338':['BEL','الدوري البلجيكي للمحترفين'],'4344':['POR','الدوري البرتغالي الممتاز'],'5071':['ECL','دوري المؤتمر الأوروبي']};
const AR=[[/hilal.*(omdurman|sudan)|omdurman/,'الهلال السوداني'],[/merreikh|merrikh/,'المريخ'],[/sundowns/,'صنداونز'],[/orlando pirates/,'أورلاندو بيراتس'],[/kaizer/,'كايزر تشيفز'],[/mazembe/,'مازيمبي'],[/esperance/,'الترجي'],[/etoile.*sahel|sahel/,'النجم الساحلي'],[/belouizdad/,'شباب بلوزداد'],[/kabylie/,'شبيبة القبائل'],[/mc alger|mouloudia.*alger/,'مولودية الجزائر'],[/usm alger/,'اتحاد الجزائر'],[/setif/,'وفاق سطيف'],[/constantine/,'شباب قسنطينة'],[/simba/,'سيمبا'],[/young africans|yanga/,'يانغ أفريكانز'],[/horoya/,'هوروويا'],[/asec/,'أسيك ميموزا'],[/malien/,'ستاد مالي'],[/zesco/,'زيسكو'],[/petrojet/,'بتروجت'],[/asyut/,'بترول أسيوط'],[/petro atletico|petro de luanda|atlético petrolero/,'بترو أتلتيكو'],[/enyimba/,'إنييمبا'],[/stellenbosch/,'ستيلينبوش'],[/^usm( alger| algeria| rabat)?$/,'الاتحاد الرياضي'],[/^(al[- ]?)?hilal( saudi)?$/,'الهلال'],[/^(al[- ]?)?(dhafra|zafra)$/,'الظفرة'],[/tiznit/,'أمل تزنيت'],[/nassr|nasr.*(riyadh|saudi)|^al-?nasr$/,'النصر'],[/ittihad.*alex|alex.*ittihad|etihad.*alex/,'الاتحاد السكندري'],[/^(al[- ]?)?ittihad( fc)?$/,'الاتحاد'],[/ahli.*(dubai|shabab)|shabab.*ahli/,'شباب الأهلي'],[/bank.*ahly|ahly.*bank/,'بنك الأهلي'],[/^(al[- ]?)?(ahly|ahli)( saudi)?$/,'الأهلي'],
[/ettifaq|ittifaq/,'الاتفاق'],[/^(al[- ]?)?(taawoun|taawon)( fc)?$/,'التعاون'],[/^(al[- ]?)?shabab$/,'الشباب'],[/^(al[- ]?)?fateh( sc)?$/,'الفتح'],[/^(al[- ]?)?fayha( fc)?$/,'الفيحاء'],[/^(al[- ]?)?khaleej( saihat)?$/,'الخليج'],[/raed/,'الرائد'],[/^(al[- ]?)?riyadh( fc)?$/,'الرياض'],[/damac/,'ضمك'],[/okhdood|ukhdood/,'الأخدود'],[/^(al[- ]?)?kholood$/,'الخلود'],[/^(al[- ]?)?(qadsiah|qadisiyah)$/,'القادسية'],[/najma/,'النجمة'],[/^neom( sc)?$/,'نيوم'],[/abha/,'أبها'],[/hazem/,'الحزم'],[/orobah|oruba/,'العروبة'],[/jabalain/,'الجبلين'],[/^(al[- ]?)?(wehda|wihda|wahda)( fc)?$/,'الوحدة'],
[/^zamalek( sc)?$/,'الزمالك'],[/pyramids/,'بيراميدز'],[/ceramica|cleopatra/,'سيراميكا كليوباترا'],[/^(al[- ]?)?(masry|misri)( sc)?$/,'المصري البورسعيدي'],[/^enppi$/,'إنبي'],[/^future( fc)?$/,'فيوتشر'],[/^smouha( sc)?$/,'سموحة'],[/gaish|geish|gaysh/,'طلائع الجيش'],[/degla/,'وادي دجلة'],[/^ismaily$|^ismaili$|^al[- ]?ismaily$/,'الإسماعيلي'],[/haras|hodoud/,'حرس الحدود'],[/modern/,'مودرن سبورت'],[/zed/,'زد'],[/pharco/,'فاركو'],[/gouna/,'الجونة'],[/kahrab/,'كهرباء الإسماعيلية'],[/ghazl/,'غزل المحلة'],[/mahalla/,'بلدية المحلة'],[/national bank|nbe/,'البنك الأهلي'],[/talaea|tala'ea/,'طلائع الجيش'],[/mokawloon|arab contractors/,'المقاولون العرب'],[/qanah/,'نادي القناة'],[/\bqena\b/,'قنا'],[/assiouty/,'بيراميدز'],[/qair|semad/,'سماد أبو قير'],[/meknes|codm/,'النادي المكناسي'],[/temara/,'وداد تمارة'],[/dubai united/,'دبي المتحدة'],[/hatta/,'حتا'],[/baniyas/,'بني ياس'],[/^(al[- ]?)?diriyah$/,'الدرعية'],[/faisaly|faysali/,'الفيصلي'],[/^al ain$/,'العين'],[/^(al[- ]?)?jazira$/,'الجزيرة'],[/sharjah/,'الشارقة'],[/wasl/,'الوصل'],[/ajman/,'عجمان'],[/bani yas/,'بني ياس'],[/khor fakkan/,'خورفكان'],[/kalba/,'كلباء'],[/bataeh/,'البطائح'],[/dibba/,'دبا الفجيرة'],[/fujairah/,'الفجيرة'],[/ras al/,'رأس الخيمة'],[/^wydad( ac| casablanca)?$/,'الوداد البيضاوي'],[/^raja( casablanca)?$/,'الرجاء البيضاوي'],[/berkane/,'نهضة بركان'],[/\bfar\b|a\.?s\.? far|army/,'الجيش الملكي'],[/fus|fath.*union/,'الفتح الرياضي'],[/maghreb.*fes|moghreb.*fes|mas fes|fez/,'المغرب الفاسي'],[/hassania|agadir/,'حسنية أكادير'],[/difaa|jadida/,'الدفاع الحسني الجديدي'],[/safi/,'أولمبيك آسفي'],[/tanger|tangier/,'اتحاد طنجة'],[/oujda|mco/,'مولودية وجدة'],[/zemamra/,'نهضة الزمامرة'],[/youssoufia|berrechid/,'يوسفية برشيد'],[/dcheira/,'أولمبيك الدشيرة'],[/kawkab|marrakech/,'الكوكب المراكشي'],[/tetouan|tetuan/,'المغرب التطواني'],[/mohammedia|mohamedia/,'شباب المحمدية'],[/touarga/,'اتحاد تواركة'],[/salmi|salam/,'شباب السوالم'],[/benguerir|ben guerir/,'شباب بن جرير'],[/nasr/,'النصر'],[/^celta( vigo)?$/,'سيلتا فيغو'],[/viktoria/,'فيكتوريا بلزن'],[/saint.gilloise/,'يونيون سانت جيلواز'],
[/lincoln red imps/,'لينكولن ريد إيمبس'],
[/dundee united/,'دندي يونايتد'],[/dundee/,'دندي'],[/celtic/,'سيلتيك'],[/^rangers$/,'رينجرز'],[/hearts|heart of midlothian/,'هارتس'],[/hibernian|hibs/,'هيبرنيان'],[/aberdeen/,'أبردين'],[/st mirren/,'سانت ميرين'],[/st johnstone/,'سانت جونستون'],[/kilmarnock/,'كيلمارنوك'],[/motherwell/,'موذرويل'],[/falkirk/,'فالكيرك'],
[/^ajax$/,'أياكس'],[/^psv( eindhoven)?$/,'بي إس في آيندهوفن'],[/feyenoord/,'فينورد'],[/az alkmaar/,'ألكمار'],[/twente/,'تفينتي'],[/utrecht/,'أوتريخت'],[/heerenveen/,'هيرنفين'],[/sparta rotterdam/,'سبارتا روتردام'],[/groningen/,'غرونينغن'],[/nec nijmegen|nijmegen/,'نيميغن'],[/go ahead eagles/,'غو أهيد إيغلز'],[/fortuna sittard/,'فورتونا سيتارد'],[/pec zwolle|zwolle/,'بي إي سي زفوله'],[/excelsior/,'إكسلسيور'],[/willem/,'فيلم 2 تيلبورخ'],[/cambuur/,'كامبور'],[/telstar/,'تلستار'],[/ado den haag/,'أدو دين هاغ'],
[/anderlecht/,'أندرلخت'],[/club brugge/,'كلوب بروج'],[/cercle brugge/,'سيركل بروج'],[/genk/,'غينك'],[/^gent$/,'غنت'],[/^standard( liege| liège)?$/,'ستاندار لييج'],[/mechelen/,'ميشيلن'],[/charleroi/,'شارلروا'],[/kortrijk/,'كورترييك'],[/westerlo/,'فيسترلو'],[/zulte/,'زولته فاريغيم'],[/beveren/,'بيفيرين'],[/lommel/,'لوميل'],[/leuven/,'لوفين'],
[/olympiacos|olympiakos/,'أولمبياكوس'],[/panathinaikos/,'باناثينايكوس'],[/paok/,'باوك'],[/^aek( athens)?$|^pae aek$/,'أيك أثينا'],[/aris thessaloniki|^aris/,'أريس'],[/atromitos/,'أتروميتوس'],[/volos/,'فولوس'],[/panetolikos/,'بانيتوليكوس'],[/asteras/,'أستيراس تريبوليس'],[/levadiakos/,'ليفادياكوس'],[/kalamata/,'كالاماتا'],[/iraklis/,'هيراكليس'],
[/wolverhampton|wolves/,'ولفرهامبتون'],[/millwall/,'ميلوول'],[/cardiff/,'كارديف سيتي'],[/southampton/,'ساوثهامبتون'],[/west ham/,'وست هام'],[/bristol city/,'بريستول سيتي'],[/^lincoln city$/,'لينكولن سيتي'],[/norwich/,'نورويتش سيتي'],[/leicester/,'ليستر سيتي'],[/sheffield wednesday/,'شيفيلد وينزداي'],[/bolton/,'بولتون'],[/wrexham/,'ريكسهام'],
[/benfica/,'بنفيكا'],[/^porto$/,'بورتو'],[/^sporting( cp| lisbon| lisboa)?$/,'سبورتينغ لشبونة'],[/braga/,'براغا'],[/maritimo/,'ماريتيمو'],[/rio ave/,'ريو أفي'],[/estoril/,'إستوريل'],[/santa clara/,'سانتا كلارا'],[/gil vicente/,'جيل فيسنتي'],[/academico|viseu/,'أكاديميكو فيسيو'],[/arouca/,'أروكا'],
[/monaco/,'موناكو'],[/getafe/,'خيتافي'],[/midtjylland/,'ميتييلاند'],[/hajduk/,'هايدوك سبليت'],[/nordsjaelland|nordsj/,'نورشيلان'],[/kups/,'كوبس'],[/brighton/,'برايتون'],[/freiburg/,'فرايبورغ'],[/borac/,'بوراك بانيا لوكا'],[/mjallby|mjällby/,'ميالبي'],[/pafos/,'بافوس'],[/sint-truiden/,'سانت ترويدن'],[/aarhus|agf/,'آرهوس']];
// Clubs with no defensible Arabic source stay Latin. A loose pattern that maps
// them to a neighbour's name is worse than a Latin name (CR Khemis Zemamra was
// printing as نهضة الزمامرة, a different club from the same town).
const LATIN_ONLY=new Set(['cr khemis zemamra','khemis zemamra']);
const arName=n=>{const k=n.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();if(LATIN_ONLY.has(k))return null;for(const[r,a]of AR)if(r.test(k))return a;return null};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let LASTERR='';const get=async u=>{for(let i=0;i<2;i++){try{const r=await fetch(u);const t=await r.text();if(r.ok&&t[0]==='{')return JSON.parse(t);LASTERR=r.status+' '+t.slice(0,40)}catch(x){LASTERR=String(x).slice(0,60)}await sleep(4000)}return null};
const iso=t=>t.toISOString().slice(0,10),now=Date.now();
const ST=s=>/^(NS|TBD|)$/i.test(s||'')?'pre':/^(FT|AET|PEN|AOT|AWD|WO)$/i.test(s)?'post':/^(PST|CANC|ABD|SUSP|INT)$/i.test(s)?'skip':'in';
let cache={};try{cache=JSON.parse(fs.readFileSync('arab.json','utf8'))}catch{}
const E=cache.events||{};
const L=await get(`${B}/livescore.php?s=Soccer`);await sleep(2500); // live feed first, one call, before any throttling
let ok=0,fail=0,consec=0,lastErr='';
const NEWLG=new Set(['4329','4330','4336','4337','4338','4344','5071']);
outer:for(const k of [0,1,-1,2,3]){
  for(const id of Object.keys(LG)){
    if(NEWLG.has(id)&&(k===2||k===3))continue;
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
const haveKey=new Set(D.matches.map(m=>[m.league,String(m.date).slice(0,19),m.home,m.away].join('|')));
for(const e of Object.values(E)){
  let st=ST(e.status);if(st==='skip'||have.has(e.id))continue;
  const kk=[e.league,e.date.slice(0,19),e.home,e.away].join('|');
  if(haveKey.has(kk))continue;
  haveKey.add(kk);
  if(st==='in'&&now-Date.parse(e.date)>3.3*3600e3)st='post';
  if(st==='pre'&&now-Date.parse(e.date)>3.3*3600e3)continue;
  const live=st==='in';
  D.matches.push({id:e.id,league:e.league,leagueAr:e.leagueAr,tv:null,date:e.date,state:st,home:e.home,homeAr:arName(e.home)||e.home,homeLogo:e.homeLogo,
    homeScore:String(e.homeScore||0),away:e.away,awayAr:arName(e.away)||e.away,awayLogo:e.awayLogo,awayScore:String(e.awayScore||0),
    venue:e.venue||undefined,round:e.round||undefined,
    minute:live&&e.minute?e.minute:undefined,ht:live&&/^HT$/i.test(e.status)?1:undefined,src:'tsdb'});
}

// overlay live feed onto football-data matches that still say "pre" after kickoff (their free feed lags)
{const nm=t=>String(t||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\b(fc|cf|ac|sc|afc|club|deportivo|real|de|the|1\.)\b/g,'').replace(/[^a-z0-9 ]/g,' ').split(/\s+/).filter(w=>w.length>2);
 const ov=(a,b)=>{const x=nm(a),y=nm(b);return x.some(w=>y.includes(w))};
 if(L)for(const m of D.matches){
  if(m.src==='tsdb'||m.state!=='pre'||now<Date.parse(m.date)||now-Date.parse(m.date)>3.3*3600e3)continue;
  const x=(L.livescore||[]).find(z=>z.strTimestamp&&Math.abs(Date.parse(z.strTimestamp+'Z')-Date.parse(m.date))<=3600e3&&ov(z.strHomeTeam,m.home)&&ov(z.strAwayTeam,m.away));
  if(!x)continue;const s=ST(x.strStatus);
  if(s==='in'){m.state='in';m.homeScore=String(x.intHomeScore||0);m.awayScore=String(x.intAwayScore||0);m.minute=x.strProgress||undefined;if(/^HT$/i.test(x.strStatus))m.ht=1}
  else if(s==='post'){m.state='post';m.homeScore=String(x.intHomeScore||0);m.awayScore=String(x.intAwayScore||0)}}}
fs.writeFileSync('data.json',JSON.stringify(D));
console.log('lookups',lk,'arab ok',ok,'fail',fail,'events',Object.keys(E).length,'live',!!L);
