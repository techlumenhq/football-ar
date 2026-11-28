import zoneinfo
try:
    import tzdata
    zoneinfo.reset_tzpath(to=[])
except Exception:pass
# Generates league/team/match pages, sitemap.xml, robots.txt, and pre-renders index (run after localize.py).
import json,os,re,html
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import theme
BASE=theme.BASE
Z=ZoneInfo('UTC')
CN={'ma':('المغرب','Africa/Casablanca'),'sa':('السعودية','Asia/Riyadh'),'eg':('مصر','Africa/Cairo'),'dz':('الجزائر','Africa/Algiers'),'ae':('الإمارات','Asia/Dubai')}
D=json.load(open('data.json',encoding='utf-8'));ms=D['matches']
SLUG={'PL':'premier-league','PD':'la-liga','FL1':'ligue-1','BL1':'bundesliga','SA':'serie-a','CL':'champions-league'}
e=html.escape
def slug(t):return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-') or 'team'
CSS=theme.CSS
urls=[]
def write(path,title,desc,body,ld=None,on=''):
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True)
    u=BASE+'/'+path.replace('index.html','')
    urls.append(u)
    j=f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>' if ld else ''
    open(path,'w',encoding='utf-8').write(f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><script async src="https://www.googletagmanager.com/gtag/js?id=G-DTBRQ130KP"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("consent","default",{{analytics_storage:"denied",region:["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"]}});gtag("js",new Date());gtag("config","G-DTBRQ130KP")</script><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | لايف كورة</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{u}"><meta property="og:type" content="website"><meta property="og:locale" content="ar_MA"><meta property="og:site_name" content="لايف كورة"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}">{j}{CSS}</head><body>{theme.header(on)}<main>{body}</main>{theme.FOOT}</body></html>')
def lt(m):return datetime.fromisoformat(m['date'].replace('Z','+00:00')).astimezone(Z)
def sc(m):return '-' if m['state']=='pre' else f"<span class='sc' dir='rtl'><b>{m['homeScore']}</b><i>-</i><b>{m['awayScore']}</b></span>"
def row(m):
    t=lt(m)
    return f'<div class="row"><a href="{BASE}/match/{m["id"]}/">{e(m["homeAr"])} {sc(m)} {e(m["awayAr"])}</a><span class="m">{t:%Y-%m-%d} {t:%H:%M} GMT</span></div>'
def ev(m):
    t=lt(m);st={'pre':'EventScheduled','in':'EventScheduled','post':'EventScheduled'}[m['state']]
    return {'@context':'https://schema.org','@type':'SportsEvent','name':f"{m['home']} vs {m['away']}",'startDate':t.isoformat(),'eventStatus':'https://schema.org/'+st,
      'sport':'Association football','url':f"{BASE}/match/{m['id']}/",'inLanguage':'ar',
      'homeTeam':{'@type':'SportsTeam','name':m['home']},'awayTeam':{'@type':'SportsTeam','name':m['away']},
      'organizer':{'@type':'SportsOrganization','name':m['league']}}
import glob
def rd(i):
    try:return json.load(open(f'details/{i}.json',encoding='utf-8'))
    except Exception:return None
for f in glob.glob('details/*.json'):
    if f.endswith('_probe.json'):continue
    dd=json.load(open(f,encoding='utf-8'))
    if dd['summary']['id'] not in {x['id'] for x in ms}:ms.append(dd['summary'])
def plist(T):
    if not T['lineup']:return ''
    return f"<p class='m'>{e(T.get('formation') or '')} {('· المدرب: '+e(T['coach'])) if T.get('coach') else ''}</p><p>"+'، '.join(f"{p['no'] or ''} {e(p['n'])}" for p in T['lineup'])+'</p>'
def extra(m):
    d=rd(m['id'])
    if not d:return '<p class="m">إحصائيات المباراة تظهر هنا عندما تتوفر من مزود البيانات.</p>'
    o=''
    if d.get('venue') or d.get('attendance') or d.get('referees'):
        o+='<h2>معلومات</h2><p>'+' · '.join(x for x in [('الملعب: '+e(d['venue'])) if d.get('venue') else '',('الحضور: '+str(d['attendance'])) if d.get('attendance') else '',('الحكم: '+e(', '.join(d['referees']))) if d.get('referees') else '',('الجولة: '+str(d['matchday'])) if d.get('matchday') else ''] if x)+'</p>'
    if d.get('goals'):o+='<h2>الأهداف</h2>'+''.join(f"<div class='row'><span>{g['min']}' {e(g['scorer'] or '')}</span><span class='m'>{e(g['team'] or '')}{(' · تمريرة: '+e(g['assist'])) if g.get('assist') else ''}</span></div>" for g in d['goals'])
    if d.get('bookings'):o+='<h2>البطاقات</h2>'+''.join(f"<div class='row'><span>{b['min']}' {e(b['player'] or '')}</span><span class='m'>{'صفراء' if 'YELLOW' in (b['card'] or '') and 'RED' not in (b['card'] or '') else 'حمراء'} · {e(b['team'] or '')}</span></div>" for b in d['bookings'])
    if d['home']['lineup'] or d['away']['lineup']:o+=f"<h2>التشكيلة: {e(m['homeAr'])}</h2>{plist(d['home'])}<h2>التشكيلة: {e(m['awayAr'])}</h2>{plist(d['away'])}"
    if d.get('subs'):o+='<h2>التبديلات</h2>'+''.join(f"<div class='row'><span>{s['min']}' ↓ {e(s['out'] or '')} ↑ {e(s['in'] or '')}</span><span class='m'>{e(s['team'] or '')}</span></div>" for s in d['subs'])
    h=d.get('h2h')
    if h and h.get('matches'):
        o+='<h2>المواجهات السابقة</h2>'+''.join(f"<div class='row'><span>{e(x['home'])} {x['hs'] if x['hs'] is not None else '-'} - {x['as'] if x['as'] is not None else '-'} {e(x['away'])}</span><span class='m'>{x['date'][:10]}</span></div>" for x in h['matches'])
    return o

try:S=json.load(open('standings.json',encoding='utf-8'))
except Exception:S={}
try:AR=json.load(open('ar.json',encoding='utf-8'))
except Exception:AR={}
LN={'PL':'الدوري الإنجليزي الممتاز','PD':'الدوري الإسباني','SA':'الدوري الإيطالي','BL1':'الدوري الألماني','FL1':'الدوري الفرنسي','CL':'دوري أبطال أوروبا'}
DOWN={'PL':3,'PD':3,'SA':3,'BL1':2,'FL1':2}
def tar(n):return AR.get(n,n)
TS={r['team'] for c in S for r in S[c].get('table',[])}
def tl(n,a):return f"<a href='{BASE}/team/{slug(n)}/'>{e(a)}</a>" if n in TS else e(a)
def pts_w(n):
    return 'نقطة واحدة' if n==1 else 'نقطتين' if n==2 else f'{n} نقاط' if 3<=n<=10 else f'{n} نقطة'
def ftag(f):
    return '<span class="f">'+''.join(f'<i class="{c}">{ {"W":"ف","D":"ت","L":"خ"}[c]}</i>' for c in f.replace(',','')[-5:] if c in 'WDL')+'</span>'
def table_html(c,limit=None,full=True):
    full=full and any(r.get('form') for r in S[c]['table'])
    T=S[c]['table'];dn=DOWN.get(c,0);n=len(T)
    rows=''
    for r in (T[:limit] if limit else T):
        cl='z1' if r['pos']<=4 and c!='CL' else ('z1' if c=='CL' and r['pos']<=8 else ('zd' if dn and r['pos']>n-dn else ''))
        rows+=f"<tr class='{cl}'><td class='pos'>{r['pos']}</td><td class='tm'><a href='{BASE}/team/{slug(r['team'])}/'><img src='{e(r['logo'] or '')}' alt='' loading='lazy' width='22' height='22'>{e(tar(r['team']))}</a></td><td>{r['p']}</td><td>{r['w']}</td><td>{r['d']}</td><td>{r['l']}</td><td>{r['gf']}:{r['ga']}</td><td>{r['gd']:+d}</td><td class='pts'>{r['pts']}</td>"+(f"<td>{ftag(r['form'])}</td>" if full else '')+'</tr>'
    return f"<div class='tw'><table><thead><tr><th>#</th><th class='tm'>الفريق</th><th>لعب</th><th>فاز</th><th>تعادل</th><th>خسر</th><th>له:عليه</th><th>فارق</th><th>نقاط</th>"+("<th>آخر 5</th>" if full else '')+f"</tr></thead><tbody>{rows}</tbody></table></div>"
def analysis(c):
    T=S[c]['table']
    if len(T)<4:return ''
    a,b=T[0],T[1];gap=a['pts']-b['pts']
    g=('بفارق '+pts_w(gap)+' عن '+tar(b['team'])) if gap>0 else ('بنفس رصيد '+tar(b['team'])+' من النقاط، ويفصل بينهما فارق الأهداف' if gap==0 else '')
    o=f"يتصدر {tar(a['team'])} ترتيب {LN[c]} برصيد {pts_w(a['pts'])} بعد {a['p']} مباراة، {g}."
    att=max(T,key=lambda r:r['gf']);de=min(T,key=lambda r:r['ga'])
    o+=f" أقوى هجوم لدى {tar(att['team'])} بـ{att['gf']} هدفا، وأفضل دفاع لدى {tar(de['team'])} الذي استقبل {de['ga']} هدفا."
    if c!='CL':
        last=T[-1];o+=f" وفي الأسفل يحتل {tar(last['team'])} المركز الأخير برصيد {pts_w(last['pts'])}."
    return f"<div class='hint'><b>قراءة سريعة من الأرقام:</b> {e(o)}<br><span class='m'>الملخص مكتوب آليا من جدول الترتيب الحالي، وأرقامه تتحدث مع كل تحديث للبيانات.</span></div>"
team_pos={}
for c,v in S.items():
    if c=='CL':continue
    for r in v['table']:team_pos[r['team']]=(c,r)

# match pages
for m in ms:
    t=lt(m);tv=m.get('tv') or 'غير مؤكد'
    ti=f"{m['homeAr']} ضد {m['awayAr']}"
    d=f"موعد مباراة {ti} في {m['leagueAr']} يوم {t:%Y-%m-%d} الساعة {t:%H:%M} بتوقيت غرينتش (GMT)، والقناة الرسمية الناقلة: {tv}."
    body=f"<h1>{e(ti)}</h1><p>{e(m['leagueAr'])} · {t:%Y-%m-%d} · {t:%H:%M} GMT</p><p>{' · '.join(c[0]+' '+t.astimezone(ZoneInfo(c[1])).strftime('%H:%M') for c in CN.values())}</p><h2>النتيجة</h2><p style='font-size:28px'>{e(m['homeAr'])} {sc(m)} {e(m['awayAr'])}</p><h2>أين تشاهد</h2><p>{e(tv)} (القناة الرسمية حسب الإعلانات المنشورة، تأكد من مزودك).</p><p><a href='{BASE}/league/{SLUG.get(m['league'],slug(m['league']))}/'>{e(m['leagueAr'])}</a> · {tl(m['home'],m['homeAr'])} · {tl(m['away'],m['awayAr'])}</p>"+extra(m)
    write(f"match/{m['id']}/index.html",f"{ti} | {t:%Y-%m-%d}",d,body,ev(m))
# league pages
leagues={}
for m in ms:leagues.setdefault(m['league'],[]).append(m)
for c in S:leagues.setdefault(c,[])
for c,L in leagues.items():
    n=LN.get(c) or (L[0]['leagueAr'] if L else c);L.sort(key=lambda x:x['date'])
    tv=L[0].get('tv') if L else None
    st=''
    if c in S:
        st=analysis(c)+f"<h2>جدول الترتيب</h2><p class='m'>موسم <bdi>{S[c]['season']}/{str(int(S[c]['season'])+1)[2:]}</bdi> · الأخضر مراكز التأهل الأعلى والأحمر مراكز الأسفل</p>"+table_html(c)
    write(f"league/{SLUG.get(c,slug(c))}/index.html",f"{n}: الترتيب والمباريات والنتائج",f"ترتيب {n} الحالي ومواعيد ونتائج المباريات بتوقيت غرينتش (GMT)، مع القناة الرسمية الناقلة.",f"<h1>{e(n)}</h1><p class='m'>القناة الناقلة: {e(tv or 'غير مؤكد')}</p>"+st+("<h2>المباريات</h2>"+''.join(row(x) for x in L) if L else ''),on='standings')
# standings hub
if S:
    hub=''.join(f"<h2><a href='{BASE}/league/{SLUG[c]}/'>{e(LN[c])}</a></h2>"+table_html(c,None,False) for c in ['PL','PD','SA','BL1','FL1','CL'] if c in S)
    write("standings/index.html","ترتيب الدوريات الأوروبية الكبرى","ترتيب الدوري الإنجليزي والإسباني والإيطالي والألماني والفرنسي ودوري أبطال أوروبا، يتحدث تلقائيا.",f"<h1>ترتيب الدوريات</h1><p class='m'>الأخضر مراكز التأهل الأعلى والأحمر مراكز الأسفل. اضغط على اسم البطولة لترى الترتيب مع المباريات وآخر 5 نتائج.</p>"+hub,on='standings')
# team pages
teams={}
for m in ms:
    teams.setdefault(m['home'],(m['homeAr'],[]))[1].append(m);teams.setdefault(m['away'],(m['awayAr'],[]))[1].append(m)
for en,(ar,L) in teams.items():
    L.sort(key=lambda x:x['date']);sb=''
    if en in team_pos:
        c,r=team_pos[en]
        sb=f"<div class='hint'>يحتل <b>{e(ar)}</b> المركز <b>{r['pos']}</b> في {e(LN[c])} برصيد {pts_w(r['pts'])} بعد {r['p']} مباراة ({r['w']} فوز، {r['d']} تعادل، {r['l']} خسارة)، وسجل {r['gf']} واستقبل {r['ga']}. {('آخر النتائج: '+ftag(r['form'])) if r.get('form') else ''}<br><a href='{BASE}/league/{SLUG[c]}/'>شاهد ترتيب {e(LN[c])} كاملا</a></div>"
    write(f"team/{slug(en)}/index.html",f"{ar}: المباريات والنتائج والترتيب",f"مواعيد ونتائج مباريات {ar} القادمة والأخيرة وترتيبه في الدوري بتوقيت غرينتش (GMT) وأين تشاهدها.",f"<h1>{e(ar)}</h1>"+sb+"<h2>المباريات</h2>"+''.join(row(x) for x in L),on='teams')
# clubs hub
if S:
    cl=''
    for c in ['PL','PD','SA','BL1','FL1']:
        if c in S:cl+=f"<h2>{e(LN[c])}</h2><div class='grid'>"+''.join(f"<a href='{BASE}/team/{slug(r['team'])}/'><img src='{e(r['logo'] or '')}' alt='' loading='lazy' width='26' height='26'>{e(tar(r['team']))}</a>" for r in sorted(S[c]['table'],key=lambda r:tar(r['team'])))+'</div>'
    write("teams/index.html","الأندية: صفحات الفرق والنتائج","صفحة لكل نادٍ في الدوريات الكبرى مع ترتيبه ومبارياته ونتائجه الأخيرة.","<h1>الأندية</h1><p class='m'>اختر النادي لترى ترتيبه ومبارياته القادمة ونتائجه.</p>"+cl,on='teams')

# ---- news: daily recaps generated from our own data + hub
import glob as _gl
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','غشت','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def dn(day):
    d=datetime.strptime(day,'%Y-%m-%d');return f"{WD[d.weekday()]} {d.day} {MO[d.month-1]} {d.year}"
def gl(n):
    return 'هدف واحد' if n==1 else 'هدفان' if n==2 else f'{n} أهداف' if 3<=n<=10 else f'{n} هدفا'
def mb(n):
    return 'مباراة واحدة' if n==1 else 'مباراتان' if n==2 else f'{n} مباريات' if 3<=n<=10 else f'{n} مباراة'
def gi(m):return int(m['homeScore'] or 0),int(m['awayScore'] or 0)

def scard(m,day):
    h,a=gi(m);hl=e(m.get('homeLogo') or '');al=e(m.get('awayLogo') or '')
    img=lambda u,x:(f'<image href="{u}" x="{x}" y="70" width="90" height="90" preserveAspectRatio="xMidYMid meet"/>' if u else '')
    return (f'<figure class="hero"><svg viewBox="0 0 800 300" role="img" aria-label="بطاقة نتيجة {e(m["homeAr"])} {h}-{a} {e(m["awayAr"])}" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;border-radius:16px;background:#071a12">'
      f'<rect width="800" height="300" fill="#071a12"/><rect x="0" y="0" width="800" height="6" fill="#2fd47a"/>'
      f'<text x="400" y="42" fill="#9fc9b2" font-size="20" text-anchor="middle">{e(m["leagueAr"])} · {day}</text>'
      +img(hl,100)+img(al,610)+
      f'<text x="145" y="195" fill="#e8fff2" font-size="24" text-anchor="middle" font-weight="700">{e(m["homeAr"])}</text><text x="655" y="195" fill="#e8fff2" font-size="24" text-anchor="middle" font-weight="700">{e(m["awayAr"])}</text>'
      f'<text x="400" y="165" fill="#ffffff" font-size="72" text-anchor="middle" font-weight="800" direction="ltr">{h} - {a}</text>'
      f'<text x="400" y="270" fill="#6f9a83" font-size="16" text-anchor="middle">لايف كورة</text></svg>'
      f'<figcaption class="m">بطاقة نتيجة من تصميم لايف كورة. شارات الأندية من واجهة بيانات المصدر وتعود لأصحابها.</figcaption></figure>')
try:NL=json.load(open('news/list.json',encoding='utf-8'))
except Exception:NL={}
bydays={}
for m in ms:bydays.setdefault(m['localDay'],[]).append(m)
for day,L in sorted(bydays.items()):
    if day>D['today'] or any(x['state']!='post' for x in L) or len(L)<3:continue
    L.sort(key=lambda x:x['date'])
    tot=sum(sum(gi(x)) for x in L);hw=sum(1 for x in L if gi(x)[0]>gi(x)[1]);aw=sum(1 for x in L if gi(x)[0]<gi(x)[1]);dr=len(L)-hw-aw
    top=max(L,key=lambda x:(sum(gi(x)),abs(gi(x)[0]-gi(x)[1])));big=max(L,key=lambda x:abs(gi(x)[0]-gi(x)[1]))
    cs=sum(1 for x in L if 0 in gi(x))
    title=f"حصاد مباريات {dn(day)}: {mb(len(L))} و{gl(tot)}"
    intro=f"أقيمت يوم {dn(day)} {mb(len(L))} في الدوريات التي نغطيها، سجلت فيها الفرق {gl(tot)} بمعدل {tot/len(L):.1f} هدف في المباراة. انتهت {mb(hw)} بفوز أصحاب الأرض و{mb(aw)} بفوز الضيوف و{mb(dr)} بالتعادل."
    hi=f"أكثر المباريات تسجيلا كانت مباراة {top['homeAr']} و{top['awayAr']} في {top['leagueAr']}، وانتهت {gi(top)[0]}-{gi(top)[1]} بمجموع {gl(sum(gi(top)))}."
    if abs(gi(big)[0]-gi(big)[1])>=3:hi+=f" وأكبر فارق في النتيجة سجل في مباراة {big['homeAr']} و{big['awayAr']} ({gi(big)[0]}-{gi(big)[1]})."
    hi+=f" وفي {mb(cs).replace('مباراتان','مباراتين')} لم تهتز شباك أحد الفريقين."
    body=f"<h1>{e(title)}</h1><p class='m'>تقرير آلي من نتائج المباريات المنتهية · لايف كورة</p><p>{e(intro)}</p>{scard(top,day)}<p>{e(hi)}</p>"
    gm={}
    for x in L:gm.setdefault(x['leagueAr'],[]).append(x)
    for lg_,xs in gm.items():
        body+=f"<h2>{e(lg_)}</h2>"+''.join(row(x) for x in xs)
    body+=f"<p class='m'>الأرقام من نتائج نهائية منشورة عبر واجهات Football-Data.org وTheSportsDB ويمكن أن تُصحح لاحقا. راجع <a href='{BASE}/standings/'>الترتيب المحدث</a>.</p>"
    ldn={'@context':'https://schema.org','@type':'NewsArticle','headline':title,'inLanguage':'ar','datePublished':day,'author':{'@type':'Organization','name':'لايف كورة'},'publisher':{'@type':'Organization','name':'لايف كورة'},'mainEntityOfPage':f'{BASE}/news/{day}/'}
    write(f"news/{day}/index.html",title,intro,body,ldn,on='news')
    NL[day]={'title':title,'desc':intro}
os.makedirs('news',exist_ok=True)
json.dump(NL,open('news/list.json','w',encoding='utf-8'),ensure_ascii=False)
ART=[('news-offside-rule','قاعدة التسلل في كرة القدم: شرح مبسط بالأمثلة'),('news-var-explained','حكم الفيديو المساعد VAR: ماذا يراجع بالضبط؟'),('news-cards-explained','البطاقة الصفراء والحمراء: متى تُشهر ولماذا؟'),('news-how-leagues-work','كيف يعمل نظام الدوري والكأس؟ الفرق بين البطولتين'),('news-match-time-zones','كيف تعرف موعد المباراة بتوقيت بلدك؟')]
SRC=[('UEFA','https://www.uefa.com'),('FIFA','https://www.fifa.com'),('الاتحاد الأفريقي (CAF)','https://www.cafonline.com'),('الدوري الإنجليزي الممتاز','https://www.premierleague.com'),('الليغا','https://www.laliga.com'),('البوندسليغا','https://www.bundesliga.com'),('الجامعة الملكية المغربية لكرة القدم','https://www.frmf.ma')]
hub='<h1>أخبار الرياضة</h1><p class="m">تقارير أصلية تُكتب من النتائج الرسمية المنشورة، ومقالات شرح كتبناها بأنفسنا. لا ننسخ من المواقع الأخرى.</p>'
if NL:
    hub+='<h2>حصاد المباريات</h2>'+''.join(f"<div class='card'><h3><a href='{BASE}/news/{k}/'>{e(v['title'])}</a></h3><div class='m'>{e(v['desc'])}</div></div>" for k,v in sorted(NL.items(),reverse=True)[:30])
hub+='<h2>مقالات وشروحات</h2>'+''.join(f"<div class='card'><h3><a href='{BASE}/{a}.html'>{e(t)}</a></h3></div>" for a,t in ART)
hub+="<h2>مصادر رسمية للأخبار</h2><p class='m'>للأخبار العاجلة والبيانات الرسمية (انتقالات، عقوبات، تغيير مواعيد) راجع المواقع الرسمية:</p><div class='grid'>"+''.join(f"<a href='{u}' rel='noopener nofollow' target='_blank'>{e(n)} ↗</a>" for n,u in SRC)+'</div>'
write('news/index.html','أخبار كرة القدم: حصاد المباريات وتقارير','حصاد يومي للمباريات والنتائج، شروحات قوانين كرة القدم، وروابط المصادر الرسمية.',hub,on='news')

# index prerender
today=D['today'];tm=[m for m in ms if m['localDay']==today] or ms[:20]
tm.sort(key=lambda x:x['date'])
ssr=''.join(f'<div class="m"><div class="time">{m["localTime"] if m["state"]=="pre" else "انتهت" if m["state"]=="post" else "جارية"}</div><div class="team"><span>{e(m["homeAr"])}</span></div><div class="score">{sc(m)}</div><div class="team"><span>{e(m["awayAr"])}</span></div><div class="tv">أين تشاهد: <b>{e(m.get("tv") or "غير مؤكد، تحقق من مزودك")}</b></div></div>' for m in tm)
ld=''.join(f'<script type="application/ld+json">{json.dumps(ev(m),ensure_ascii=False)}</script>' for m in tm[:20])
links=' · '.join(f'<a href="league/{SLUG.get(c,slug(c))}/">{e(LN.get(c) or L[0]["leagueAr"])}</a>' for c,L in leagues.items())+'<br>'
h=open('index.html',encoding='utf-8').read()
for k,v in (('SSR',ssr),('LD',ld),('LINKS',links)):
    h=re.sub(f'<!--{k}-->.*?<!--/{k}-->',lambda _:f'<!--{k}-->{v}<!--/{k}-->',h,flags=re.S)
open('index.html','w',encoding='utf-8').write(h)
# sitemap, robots
import glob as _g
NEWS=sorted(os.path.basename(x) for x in _g.glob('news-*.html'))
static=['','live/','about.html','contact.html','privacy.html','terms.html','articles.html','legal-watch-morocco.html','how-to-read-standings.html','champions-league-format.html','botola-guide.html']+NEWS
allu=[BASE+'/'+s for s in static]+urls+[BASE+'/news/'+k+'/' for k in NL]
allu=list(dict.fromkeys(allu))
now=datetime.now(timezone.utc).strftime('%Y-%m-%d')
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc><lastmod>{now}</lastmod></url>' for u in allu)+'</urlset>')
open('robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
