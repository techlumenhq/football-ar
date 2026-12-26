import tzutil
tzutil.check()   # fail loudly if this machine's tz rules are stale
# Generates league/team/match pages, sitemap.xml, robots.txt, and pre-renders index (run after localize.py).
import json,os,re,html,unicodedata
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import theme
BASE=theme.BASE
Z=ZoneInfo('UTC')
CN=tzutil.CN
D=json.load(open('data.json',encoding='utf-8'));ms=D['matches']
SLUG={'PL':'premier-league','PD':'la-liga','FL1':'ligue-1','BL1':'bundesliga','SA':'serie-a','CL':'champions-league','SPL':'saudi-pro-league','EGY':'egyptian-league','UAE':'uae-pro-league','MAR':'botola-pro','CAFCL':'caf-champions-league','CAFCC':'caf-confederation-cup','EL':'europa-league','CHA':'championship','SCO':'scottish-premiership','GRE':'greek-super-league','ERE':'eredivisie','BEL':'belgian-pro-league','POR':'primeira-liga','ECL':'europa-conference-league'}
e=html.escape
def _deacc(t):return unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode('ascii')
SLUGMAP={'barca':'barcelona','fenerbahce':'fenerbahce','esperance de tunis':'esperance-de-tunis','1 fc koln':'1-fc-koln','bodo glimt':'bodo-glimt','talaea el gaish':'talaea-el-gaish','codm de meknes':'codm-de-meknes'}
def slug(t):
    s=unicodedata.normalize('NFKD',str(t)).replace('ß','ss').replace('ø','o').replace('đ','d').replace('ł','l').replace('æ','ae')
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-') or 'team'
    return SLUGMAP.get(s,s)
def slug_legacy(t):return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-') or 'team'
CSS=theme.CSS
urls=[]
FMAP={}
GATAG='<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5666061164447231" crossorigin="anonymous"></script><script async src="https://www.googletagmanager.com/gtag/js?id=G-DTBRQ130KP"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("consent","default",{analytics_storage:"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",region:["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"]});gtag("js",new Date());gtag("config","G-DTBRQ130KP")</script>'
_INLINE_AD='<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-5666061164447231" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({})</script>'
def write(path,title,desc,body,ld=None,on='',kw=None,img='',typ='website',pub='',ads=False,idx=True):
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True)
    u=BASE+'/'+path.replace('index.html','')
    if idx:urls.append(u);FMAP[u]=path
    j=(ld if isinstance(ld,str) else f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>') if ld else ''
    k=f'<meta name="keywords" content="{e(", ".join(kw))}">' if kw else ''
    oi=img or BASE+'/img/og.png'
    im=f'<meta property="og:image" content="{e(oi)}"><meta name="twitter:card" content="summary_large_image">'
    pb=f'<meta property="article:published_time" content="{pub}">' if pub else ''
    _ad=_INLINE_AD if ads else ''
    _rb='' if idx else '<meta name="robots" content="noindex,follow">'
    open(path,'w',encoding='utf-8').write(f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'+(GATAG if ads else '')+f'{_rb}<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | لايف كورة</title><meta name="description" content="{e(desc)}">{k}<link rel="canonical" href="{u}"><meta property="og:type" content="{typ}"><meta property="og:locale" content="ar_MA"><meta property="og:site_name" content="لايف كورة"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}">{im}{pb}{j}{CSS}</head><body>{theme.header(on)}<main>{body}{_ad}</main>{theme.FOOT}</body></html>')
def lt(m):return datetime.fromisoformat(m['date'].replace('Z','+00:00')).astimezone(Z)
def sc(m):return '-' if m['state']=='pre' else f"<span class='sc' dir='rtl'><b>{m['homeScore']}</b><i>-</i><b>{m['awayScore']}</b></span>"
def row(m):
    t=lt(m)
    return f'<div class="row"><a href="{BASE}/match/{m["id"]}/">{e(m["homeAr"])} {sc(m)} {e(m["awayAr"])}</a><span class="m">{t:%Y-%m-%d} {t:%H:%M} GMT</span></div>'
def ev(m):
    t=lt(m);st={'pre':'EventScheduled','in':'EventScheduled','post':'EventCompleted'}[m['state']]
    vn=''
    try:
        dd=rd(m['id'])
        if dd and dd.get('venue'):vn=dd['venue']
    except Exception:pass
    if not vn:vn=m.get('venue') or ''
    if not vn and str(m['id']).startswith('t'):
        try:
            _ae=ARABEV.get(str(m['id'])[1:]) or next((v for v in ARABEV.values() if v.get('id')==m['id']),None)
            if _ae and _ae.get('venue'):vn=_ae['venue']
        except Exception:pass
    if not vn:return None
    lg=m.get('leagueAr') or LN.get(m['league']) or m['league']
    ht={'@type':'SportsTeam','name':m['home']};at={'@type':'SportsTeam','name':m['away']}
    o={'@context':'https://schema.org','@type':'SportsEvent','name':f"{m['home']} vs {m['away']}",'startDate':t.isoformat(),'eventStatus':'https://schema.org/'+st,
      'sport':'Association football','url':f"{BASE}/match/{m['id']}/",'inLanguage':'ar',
      'description':f"{m['homeAr']} ضد {m['awayAr']} في {lg}، {t:%Y-%m-%d} الساعة {t:%H:%M} بتوقيت غرينتش",
      'image':BASE+'/img/og.png','homeTeam':ht,'awayTeam':at,'performer':[ht,at],
      'organizer':{'@type':'SportsOrganization','name':lg,'url':BASE+'/'}}
    _cc={'PL':'GB','CHA':'GB','SCO':'GB','PD':'ES','SA':'IT','BL1':'DE','FL1':'FR','SPL':'SA','EGY':'EG','UAE':'AE','MAR':'MA','POR':'PT','ERE':'NL','BEL':'BE','GRE':'GR'}.get(m.get('league'))
    _addr={'@type':'PostalAddress'}
    if _cc:_addr['addressCountry']=_cc
    o['location']={'@type':'Place','name':vn,'address':_addr}
    return o
import glob
def rd(i):
    try:return json.load(open(f'details/{i}.json',encoding='utf-8'))
    except Exception:return None
for f in glob.glob('details/*.json'):
    if f.endswith('_probe.json'):continue
    dd=json.load(open(f,encoding='utf-8'))
    if dd['summary']['id'] not in {x['id'] for x in ms}:
        _s=dict(dd['summary'])
        if dd.get('final') or dd.get('status') in ('FINISHED','AWARDED'):
            _s['state']='post';_s.pop('minute',None);_s.pop('ht',None)
            _ft=(dd.get('score') or {}).get('fullTime') or {}
            if _ft.get('home') is not None:_s['homeScore']=str(_ft['home'])
            if _ft.get('away') is not None:_s['awayScore']=str(_ft['away'])
        elif dd.get('status') in ('IN_PLAY','PAUSED'):
            _s['state']='in'
        ms.append(_s)
def plist(T):
    if not T['lineup']:return ''
    return f"<p class='m'>{e(T.get('formation') or '')} {('· المدرب: '+e(T['coach'])) if T.get('coach') else ''}</p><p>"+'، '.join(f"{p['no'] or ''} {e(p['n'])}" for p in T['lineup'])+'</p>'
def extra(m):
    d=rd(m['id']) or {}
    o=''
    _vn=d.get('venue') or m.get('venue') or ''
    _md=d.get('matchday') or m.get('round') or ''
    if (not _vn or not _md) and str(m['id']).startswith('t'):
        try:
            _ae=ARABEV.get(str(m['id'])[1:]) or next((v for v in ARABEV.values() if v.get('id')==m['id']),None)
            if _ae:
                if not _vn and _ae.get('venue'):_vn=_ae['venue']
                if not _md and _ae.get('round'):_md=_ae['round']
        except Exception:pass
    _refs=d.get('referees') or []
    _parts=[('الملعب: '+e(_vn)) if _vn else '',('الحضور: '+str(d['attendance'])) if d.get('attendance') else '',('الحكم: '+e(', '.join(_refs))) if _refs else '',('الجولة: '+e(str(_md))) if _md else '']
    _parts=[x for x in _parts if x]
    if _parts:o+='<h2>معلومات</h2><p>'+' · '.join(_parts)+'</p>'
    if not d:return o or '<p class="m">إحصائيات المباراة تظهر هنا عندما تتوفر من مزود البيانات.</p>'
    if d.get('goals'):o+='<h2>الأهداف</h2>'+''.join(f"<div class='row'><span>⚽ {g['min']}' {e(g['scorer'] or '')}</span><span class='m'>{e(g['team'] or '')}{(' · تمريرة: '+e(g['assist'])) if g.get('assist') else ''}</span></div>" for g in d['goals'])
    if d.get('bookings'):o+='<h2>البطاقات</h2>'+''.join(f"<div class='row'><span>{'🟥' if 'RED' in (b['card'] or '') else '🟨'} {b['min']}' {e(b['player'] or '')}</span><span class='m'>{'صفراء' if 'YELLOW' in (b['card'] or '') and 'RED' not in (b['card'] or '') else 'حمراء'} · {e(b['team'] or '')}</span></div>" for b in d['bookings'])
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
# The sourced map (arnames.json) is the source of truth for a club name at render
# time; ar.json is a fallback mirror. A name added to arnames then shows up on the
# next build even when a stored snapshot (standings.json, cups.json) still carries
# an older or wrong one.
try:ARN=json.load(open('arnames.json',encoding='utf-8'))
except Exception:ARN={}
try:ARABEV=(json.load(open('arab.json',encoding='utf-8')) or {}).get('events') or {}
except Exception:ARABEV={}
LN={'PL':'الدوري الإنجليزي الممتاز','PD':'الدوري الإسباني','SA':'الدوري الإيطالي','BL1':'الدوري الألماني','FL1':'الدوري الفرنسي','CL':'دوري أبطال أوروبا','SPL':'الدوري السعودي للمحترفين','MAR':'البطولة الاحترافية المغربية','UAE':'دوري الإمارات للمحترفين','EGY':'الدوري المصري الممتاز','EL':'الدوري الأوروبي','CHA':'دوري البطولة الإنجليزية','SCO':'الدوري الاسكتلندي الممتاز','GRE':'الدوري اليوناني الممتاز','ERE':'الدوري الهولندي الممتاز','BEL':'الدوري البلجيكي للمحترفين','POR':'الدوري البرتغالي الممتاز','ECL':'دوري المؤتمر الأوروبي'}
HLN=['SPL','MAR','UAE','EGY']
DOWN={'PL':3,'PD':3,'SA':3,'BL1':2,'FL1':2}
def tar(n):return ((ARN.get(n) or {}).get('ar')) or AR.get(n,n)
# A standings row stores the Arabic name it was fetched with. Resolve it from the
# sourced map by the English club name first, so a name corrected in arnames.json
# shows up even when the stored snapshot still carries the old one.
def trow(r):return ((ARN.get(r['team']) or {}).get('ar')) or r.get('teamAr') or AR.get(r['team'],r['team'])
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
        cl='z1' if r['pos']<=4 and c not in ('CL','EL') else ('z1' if c in ('CL','EL') and r['pos']<=8 else ('zd' if dn and r['pos']>n-dn else ''))
        rows+=f"<tr class='{cl}'><td class='pos'>{r['pos']}</td><td class='tm'><a href='{BASE}/team/{slug(r['team'])}/'><img src='{e(r['logo'] or '')}' alt='' loading='lazy' width='22' height='22'>{e(trow(r))}</a></td><td>{r['p']}</td><td>{r['w']}</td><td>{r['d']}</td><td>{r['l']}</td><td class='hx'>{r['gf']}:{r['ga']}</td><td class='hx'><bdi>{r['gd']:+d}</bdi></td><td class='pts'>{r['pts']}</td>"+(f"<td>{ftag(r['form'])}</td>" if full else '')+'</tr>'
    return f"<div class='tw'><table><thead><tr><th>#</th><th class='tm'>الفريق</th><th>لعب</th><th>فاز</th><th>تعادل</th><th>خسر</th><th class='hx'>له:عليه</th><th class='hx'>فارق</th><th>نقاط</th>"+("<th>آخر 5</th>" if full else '')+f"</tr></thead><tbody>{rows}</tbody></table></div>"
def analysis(c):
    T=S[c]['table']
    if len(T)<4:return ''
    a,b=T[0],T[1];gap=a['pts']-b['pts']
    g=('بفارق '+pts_w(gap)+' عن '+trow(b)) if gap>0 else ('بنفس رصيد '+trow(b)+' من النقاط، ويفصل بينهما فارق الأهداف' if gap==0 else '')
    o=f"يتصدر {trow(a)} ترتيب {LN[c]} برصيد {pts_w(a['pts'])} بعد {a['p']} مباراة، {g}."
    att=max(T,key=lambda r:r['gf']);de=min(T,key=lambda r:r['ga'])
    o+=f" أقوى هجوم لدى {trow(att)} بـ{att['gf']} هدفا، وأفضل دفاع لدى {trow(de)} الذي استقبل {de['ga']} هدفا."
    if c not in ('CL','EL'):
        last=T[-1];o+=f" وفي الأسفل يحتل {trow(last)} المركز الأخير برصيد {pts_w(last['pts'])}."
    return f"<div class='hint'><b>قراءة سريعة من الأرقام:</b> {e(o)}<br><span class='m'>الملخص مكتوب آليا من جدول الترتيب الحالي، وأرقامه تتحدث مع كل تحديث للبيانات.</span></div>"
team_pos={}
for c,v in S.items():
    if c in ('CL','EL'):continue
    for r in v['table']:team_pos[r['team']]=(c,r)

def _form_ar(f):
    d={'W':'فوز','D':'تعادل','L':'خسارة'}
    return '، '.join(d[c] for c in (f or '').replace(',','')[-5:] if c in d)
def mnote(m):
    h,a=m['home'],m['away'];out=[]
    hp_,ap_=team_pos.get(h),team_pos.get(a)
    if hp_ and ap_:
        (c1,r1),(c2,r2)=hp_,ap_
        if c1==c2:
            out.append(f"يدخل {m['homeAr']} المباراة في المركز {r1['pos']} في {LN.get(c1,c1)} برصيد {pts_w(r1['pts'])} من {r1['p']} مباراة، ويحل {m['awayAr']} في المركز {r2['pos']} برصيد {pts_w(r2['pts'])} من {r2['p']} مباراة.")
        else:
            out.append(f"يلعب {m['homeAr']} في {LN.get(c1,c1)} و{m['awayAr']} في {LN.get(c2,c2)}، وهذه مواجهة بين بطولتين مختلفتين.")
        out.append(f"سجل {m['homeAr']} {r1['gf']} هدفا واستقبل {r1['ga']}، مقابل {r2['gf']} هدفا مسجلا و{r2['ga']} مستقبلا ل{m['awayAr']} في الدوري هذا الموسم.")
        f1,f2=_form_ar(r1.get('form')),_form_ar(r2.get('form'))
        if f1 and f2:out.append(f"آخر نتائج {m['homeAr']}: {f1}. وآخر نتائج {m['awayAr']}: {f2}.")
    t=lt(m)
    out.append(f"تُلعب المباراة يوم {t:%Y-%m-%d} الساعة {t:%H:%M} بتوقيت غرينتش ({tzutil.fmt(t,'ma')} بتوقيت المغرب) في إطار {m['leagueAr']}.")
    if not out:return ''
    return "<h2>لمحة عن المباراة</h2><p>"+e(' '.join(out))+"</p><p class='m'>الأرقام محدثة من جدول الترتيب الحالي، والنتيجة والدقيقة في هذه الصفحة تُحدَّثان تلقائيا من مزود بيانات مرخص، ووقت آخر تحديث فعلي يظهر في صفحة المباريات. للنتيجة اللحظية الدقيقة تابع القناة الناقلة.</p>"
# match pages
for m in ms:
    t=lt(m);tv=m.get('tv') or 'غير مؤكد'
    ti=f"{m['homeAr']} ضد {m['awayAr']}"
    d=f"موعد مباراة {ti} في {m['leagueAr']} يوم {t:%Y-%m-%d} الساعة {t:%H:%M} بتوقيت غرينتش (GMT)، والقناة الرسمية الناقلة: {tv}."
    lg_url=f"{BASE}/league/{SLUG.get(m['league'],slug(m['league']))}/"
    stl,stc={'pre':('قادمة',''),'in':('جارية 🔴','live'),'post':('انتهت','post')}[m['state']]
    hl,al=e(m.get('homeLogo') or ''),e(m.get('awayLogo') or '')
    him=f"<img src='{hl}' alt='' loading='lazy'>" if hl else ''
    aim=f"<img src='{al}' alt='' loading='lazy'>" if al else ''
    if m['state']=='pre':
        mid=f"<div class='bigsc'>{t:%H:%M}</div><div class='m'>بتوقيت غرينتش · المغرب {tzutil.fmt(t,'ma')}</div>"
    else:
        mid=f"<div class='bigsc'>{sc(m)}</div>"
        if m['state']=='in':
            _mi=str(m.get('minute') or (rd(m['id']) or {}).get('minute') or '').strip()
            if _mi:mid+=f"<div class='m'>الدقيقة {e(_mi)} حسب مزود البيانات</div>"
    chips='<span>غرينتش <b>'+f"{t:%H:%M}"+'</b></span>'+''.join(f"<span>{c[0]} <b>{tzutil.fmt(t,_k)}</b></span>" for _k,c in CN.items())
    body=(f"<h1>{e(ti)}</h1>"
      f"<div class='mhero'><div class='side'>{him}<div>{e(m['homeAr'])}</div></div>"
      f"<div class='mid'><span class='pill {stc}'>{stl}</span>{mid}<div class='m'>{e(m['leagueAr'])} · {t:%Y-%m-%d}</div></div>"
      f"<div class='side'>{aim}<div>{e(m['awayAr'])}</div></div></div>"
      f"<div class='card'>📺 <b>{e(tv)}</b> — القناة الرسمية حسب الإعلانات المنشورة، تأكد من مزودك.</div>"+
      f"<h2>التوقيت</h2><div class='chips'>{chips}</div>"+mnote(m)+extra(m)+f"<p><a href='{lg_url}'>{e(m['leagueAr'])}</a> · {tl(m['home'],m['homeAr'])} · {tl(m['away'],m['awayAr'])}</p>")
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
        st=analysis(c)+f"<h2>جدول الترتيب</h2><p class='m'>موسم <bdi>{S[c]['season']}/{str(int(S[c]['season'])+1)[2:]}</bdi></p>"+table_html(c)+"<div class='lg'><span><i style='background:var(--g)'></i>مراكز التأهل الأعلى</span><span><i style='background:var(--red)'></i>مراكز الأسفل</span></div>"

    write(f"league/{SLUG.get(c,slug(c))}/index.html",f"{n}: الترتيب والمباريات والنتائج",f"ترتيب {n} الحالي ومواعيد ونتائج المباريات بتوقيت غرينتش (GMT)، مع القناة الرسمية الناقلة.",f"<h1>{e(n)}</h1><p class='m'>القناة الناقلة: {e(tv or 'غير مؤكد')}</p>"+st+("<h2>المباريات</h2>"+''.join(row(x) for x in L) if L else ''),on='standings')
# cup pages: a knockout gets a round list, never a standings table
CUPS={}
try:CUPS=json.load(open('cups.json',encoding='utf-8')).get('cups',{})
except Exception:pass
# Cup rows resolve their club name at render time through the sourced map, so a name
# added to arnames.json shows up without waiting for a cup cache refresh, and a
# sourced name beats a stale value stored in the cup snapshot.
def _cupnm(en,ar):
    ent=ARN.get(en or '')
    if ent and ent.get('ar'):return e(ent['ar'])
    if ar:return e(ar)
    return e(AR.get(en or '',en or ''))
cuplinks=''
def _cuprow(x):
    try:t=datetime.fromisoformat(str(x['date']).replace('Z','+00:00')).astimezone(Z)
    except Exception:return ''
    h=_cupnm(x.get('home'),x.get('homeAr'));a=_cupnm(x.get('away'),x.get('awayAr'))
    sc_=(f"{x['hs']} - {x['as']}" if x.get('hs') is not None and x.get('as') is not None else 'ضد')
    return f"<div class='row'><span>{h} <b>{sc_}</b> {a}</span><span class='m'>{t:%Y-%m-%d} {t:%H:%M} GMT</span></div>"
for _code,_c in CUPS.items():
    _rs=[r for r in (_c.get('rounds') or []) if r.get('events')]
    _played=[r for r in _rs if all(x.get('hs') is not None for x in r['events'])]
    _next=[r for r in _rs if any(x.get('hs') is None for x in r['events'])]
    if not _played or not _next:continue  # a knockout needs a round played and a round to come
    _ko=_c.get('shape','ko')!='league'
    _intro=("مسابقة بخروج المغلوب: هنا قائمة الجولات ونتائجها ومبارياتها القادمة، وليس جدول ترتيب. الترتيب لا معنى له في كأس يُقصي فيه الخاسر."
            if _ko else
            "المرحلة الأولى من هذه المسابقة تُلعب بنظام الدوري من 36 فريقا، ثم تتحول إلى خروج المغلوب. هنا الجولات بنتائجها ومبارياتها القادمة جولة بجولة، لأن جدول الترتيب غير متاح من مصدر البيانات المجاني الذي نستخدمه.")
    _body=f"<h1>{e(_c['ar'])}</h1><p>{_intro}</p>"
    for _r in sorted(_rs,key=lambda r:-r['round']):
        _n=len(_r['events']);_done=all(x.get('hs') is not None for x in _r['events'])
        _body+=f"<h2>{_r.get('label') or ('الجولة '+str(_r['round']))} - {'النتائج' if _done else 'المباريات'} ({_n})</h2>"+''.join(_cuprow(x) for x in _r['events'])
    write(f"cup/{_c['slug']}/index.html",f"{_c['ar']}: الجولات والنتائج والمباريات","مواعيد ونتائج مباريات "+_c['ar']+" جولة بجولة بتوقيت غرينتش (GMT).",_body,on='standings',idx=True)
    cuplinks+=f"<a href='{BASE}/cup/{_c['slug']}/'>{e(_c['ar'])}</a>"
# standings hub
if S:
    hub=''.join(f"<h2><a href='{BASE}/league/{SLUG[c]}/'>{e(LN[c])}</a></h2>"+table_html(c,None,False)+"<div class='lg'><span><i style='background:var(--g)'></i>مراكز التأهل الأعلى</span><span><i style='background:var(--red)'></i>مراكز الأسفل</span></div>" for c in ['PL','PD','SA','BL1','FL1','CL','EL'] if c in S)
    arhub=''.join(f"<h2><a href='{BASE}/league/{SLUG[c]}/'>{e(LN[c])}</a></h2>"+table_html(c,None,False) for c in HLN if c in S)
    if arhub:hub+="<h2>الدوريات العربية</h2>"+arhub
    write("standings/index.html","ترتيب الدوريات: الأوروبية والعربية","ترتيب الدوري الإنجليزي والإسباني والإيطالي والألماني والفرنسي ودوري أبطال أوروبا والدوري الأوروبي، وترتيب الدوري المغربي والسعودي والإماراتي والمصري، يتحدث تلقائيا.",f"<h1>ترتيب الدوريات</h1><p>هذه الصفحة تجمع جداول الترتيب الحالية للدوريات الكبرى في أوروبا والعالم العربي: الدوري الإنجليزي الممتاز، الليغا الإسبانية، السيري آ الإيطالي، البوندسليغا الألمانية، الليغ 1 الفرنسية، دوري أبطال أوروبا والدوري الأوروبي، إلى جانب البطولة الاحترافية المغربية والدوري السعودي والإماراتي والمصري. الجداول تُحدَّث آليا بعد كل جولة من مزود بيانات مرخص.</p>"
      f"<h2>كيف تقرأ الجدول؟</h2><p>لكل فريق عدد المباريات التي لعبها، ثم الفوز والتعادل والخسارة، ثم الأهداف المسجلة والمستقبلة وفارق الأهداف، وأخيرا النقاط: ثلاث نقاط للفوز ونقطة للتعادل. عند تساوي النقاط يفصل بين الفرق غالبا فارق الأهداف، وبعض الدوريات تعتمد المواجهات المباشرة أولا. العمود الأخير يعرض آخر خمس نتائج على شكل فوز وتعادل وخسارة.</p>"
      f"<p>اضغط على اسم البطولة لترى جدولها كاملا مع مبارياتها القادمة ونتائجها الأخيرة، أو على اسم أي فريق لتفتح صفحته بترتيبه ومبارياته. اللون الأخضر في الجدول يعني مراكز التأهل إلى المسابقات الأوروبية، والأحمر يعني مراكز الهبوط حسب قواعد كل بطولة.</p>"+hub+(f"<h2>الكؤوس</h2><div class='grid'>{cuplinks}</div>" if cuplinks else ''),on='standings')
# team pages
teams={}
for m in ms:
    teams.setdefault(m['home'],(m['homeAr'],[]))[1].append(m);teams.setdefault(m['away'],(m['awayAr'],[]))[1].append(m)
# clubs that appear only in a standings table still get a page: every table row links to one
for _c,_v in S.items():
    for _r in _v.get('table',[]):
        _en=_r['team']
        if _en not in teams:teams[_en]=(_r.get('teamAr') or _en,[])
for en,(ar,L) in teams.items():
    L.sort(key=lambda x:x['date']);sb=''
    tlogo=(team_pos[en][1].get('logo') or '') if en in team_pos else ''
    if not tlogo:
        for x in L:
            if x['home']==en and x.get('homeLogo'):tlogo=x['homeLogo'];break
            if x['away']==en and x.get('awayLogo'):tlogo=x['awayLogo'];break
    if en in team_pos:
        c,r=team_pos[en]
        sb=f"<div class='hint'>يحتل <b>{e(ar)}</b> المركز <b>{r['pos']}</b> في {e(LN[c])} برصيد {pts_w(r['pts'])} بعد {r['p']} مباراة ({r['w']} فوز، {r['d']} تعادل، {r['l']} خسارة)، وسجل {r['gf']} واستقبل {r['ga']}. {('آخر النتائج: '+ftag(r['form'])) if r.get('form') else ''}<br><a href='{BASE}/league/{SLUG[c]}/'>شاهد ترتيب {e(LN[c])} كاملا</a></div>"
    hero=(f"<div class='mhero thero'><img src='{e(tlogo)}' alt=''><div><h1 style='margin:0'>{e(ar)}</h1><div class='m'>المباريات والنتائج والترتيب</div></div></div>" if tlogo else f"<h1>{e(ar)}</h1>")
    _ns=slug(en)
    _prev=re.sub(r'[^a-z0-9]+','-',_deacc(en).lower()).strip('-') or 'team'
    for _os in {slug_legacy(en),_prev}:
        if _os and _os!=_ns:
            os.makedirs(f"team/{_os}",exist_ok=True)
            open(f"team/{_os}/index.html","w",encoding="utf-8").write(f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="{BASE}/team/{_ns}/"><meta http-equiv="refresh" content="0;url={BASE}/team/{_ns}/"><title>{e(ar)}</title></head><body><p><a href="{BASE}/team/{_ns}/">{e(ar)}</a></p></body></html>')
    write(f"team/{slug(en)}/index.html",f"{ar}: المباريات والنتائج والترتيب",f"مواعيد ونتائج مباريات {ar} القادمة والأخيرة وترتيبه في الدوري بتوقيت غرينتش (GMT) وأين تشاهدها.",hero+sb+("<h2>المباريات</h2>"+''.join(row(x) for x in L) if L else ("<div class='hint'>لا توجد مباريات مجدولة لهذا النادي في بياناتنا الآن. "+((f"<a href='{BASE}/league/{SLUG[team_pos[en][0]]}/'>ترتيب {e(LN[team_pos[en][0]])}</a>") if en in team_pos else '')+"</div>")),on='teams',idx=False)
# clubs hub
if S:
    cl=''
    for c in ['PL','PD','SA','BL1','FL1']+HLN:
        if c in S:cl+=f"<h2>{e(LN[c])}</h2><div class='grid'>"+''.join(f"<a href='{BASE}/team/{slug(r['team'])}/'><img src='{e(r['logo'] or '')}' alt='' loading='lazy' width='26' height='26'>{e(tar(r['team']))}</a>" for r in sorted(S[c]['table'],key=lambda r:tar(r['team'])))+'</div>'
    write("teams/index.html","الأندية: صفحات الفرق والنتائج","صفحة لكل نادٍ في الدوريات الكبرى مع ترتيبه ومبارياته ونتائجه الأخيرة.","<h1>الأندية</h1><p class='m'>اختر النادي لترى ترتيبه ومبارياته القادمة ونتائجه.</p>"+cl,on='teams')

# ---- news: automated original reports from our own data + hub
import glob as _gl
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','غشت','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def dn(day):
    d=datetime.strptime(day,'%Y-%m-%d');return f"{WD[d.weekday()]} {d.day} {MO[d.month-1]} {d.year}"
CATC={'دوري أبطال أوروبا':'#22d36b','سوق الانتقالات':'#ffc83d','الدوري الإنجليزي الممتاز':'#c084fc','الدوري الإسباني':'#f97316','الدوري الإيطالي':'#38bdf8','الدوري الألماني':'#f472b6','الدوري الفرنسي':'#a3e635','الدوري السعودي للمحترفين':'#34d399','الدوري المصري الممتاز':'#fbbf24','البطولة الاحترافية المغربية':'#ef4444','دوري أبطال إفريقيا':'#facc15','كأس الكونفدرالية الأفريقية':'#fb923c','الدوري الأوروبي':'#ff7a1a','دوري البطولة الإنجليزية':'#e879f9','الدوري الاسكتلندي الممتاز':'#fda4af','الدوري اليوناني الممتاز':'#86efac','الدوري الهولندي الممتاز':'#c4b5fd','الدوري البلجيكي للمحترفين':'#fcd34d','الدوري البرتغالي الممتاز':'#67e8f9','دوري المؤتمر الأوروبي':'#7dd3fc'}
def catchip(c):
    col=CATC.get(c or '','#22d36b')
    return f"<span class='catchip' style='color:{col};border-color:{col}66;background:{col}1f'>{e(c or 'أخبار')}</span>"
def _relkind(u):return kindname.get((NL.get(u) or {}).get('kind',''),'تقرير')
def gl(n):
    return 'هدف واحد' if n==1 else 'هدفان' if n==2 else f'{n} أهداف' if 3<=n<=10 else f'{n} هدفا'
def mb(n):
    return 'مباراة واحدة' if n==1 else 'مباراتان' if n==2 else f'{n} مباريات' if 3<=n<=10 else f'{n} مباراة'
def gi(m):return int(m['homeScore'] or 0),int(m['awayScore'] or 0)

import re as _re,zlib as _zl
try:PH=json.load(open('photos.json',encoding='utf-8'))
except Exception:PH={}
def _aslist(v):return v if isinstance(v,list) else [v]
def pickph(path,seed=''):
    for k in ['premier-league','la-liga','serie-a','bundesliga','ligue-1','champions-league','spl','egy','uae','mar','cafcl','cafcc']:
        if k in PH and _re.search(r'(?:^|[-/])'+k+r'(?:/|$)',path):
            L=_aslist(PH[k]);return L[_zl.crc32((path+seed).encode())%len(L)]
    g=[]
    for k in ('g0','g1','g2','g3'):
        if k in PH:g.extend(_aslist(PH[k]))
    return g[_zl.crc32((path+seed).encode())%len(g)] if g else None
try:TPH=json.load(open('teamph.json',encoding='utf-8'))
except Exception:TPH={}
TOPPH=TPH.pop('_topic',{})
# team-aware photo: the stadium of a team in the article, else its league pool
TEAM_PH={'man united':('premier-league',0),'manchester united':('premier-league',0),
'liverpool':('premier-league',1),'arsenal':('premier-league',2),'chelsea':('premier-league',3),
'barça':('la-liga',2),'barcelona':('la-liga',2),
'atleti':('la-liga',1),'atletico madrid':('la-liga',1),'atlético madrid':('la-liga',1),'real madrid':('la-liga',0),
'bayern':('bundesliga',0),'bayern munich':('bundesliga',0),'dortmund':('bundesliga',1),'borussia dortmund':('bundesliga',1),
'psg':('ligue-1',0),'paris saint-germain':('ligue-1',0),'paris sg':('ligue-1',0),
'milan':('serie-a',0),'ac milan':('serie-a',0),'inter':('serie-a',0),'inter milan':('serie-a',0),'internazionale':('serie-a',0)}
def matchph(m,path,seed=''):
    for _n in (m.get('home',''),m.get('away','')):
        if _n in TPH:return TPH[_n]
    for name in (str(m.get('home','')).lower(),str(m.get('away','')).lower()):
        if name in TEAM_PH:
            k,i=TEAM_PH[name];L=_aslist(PH.get(k,[]))
            if len(L)>i:return L[i]
    lg=SLUG.get(m.get('league',''),'')
    if lg and lg in PH:
        L=_aslist(PH[lg]);return L[_zl.crc32((path+seed).encode())%len(L)]
    return pickph(path,seed)
def phfig(p,alt):
    if not p:return ''
    cr=f"صورة: {e(p['author'])} · الترخيص {e(p['license'])} · <a href='{p['page']}' rel='noopener nofollow' target='_blank'>Wikimedia Commons</a>"
    return f"<figure class='hero'><img class='artimg' src='{p['thumb']}' alt='{e(alt)}'><figcaption class='m'>{cr}</figcaption></figure>"
def svgcard(m,sub,badges):
    h,a=gi(m);pre=m['state']=='pre'
    hl=e(m.get('homeLogo') or '');al=e(m.get('awayLogo') or '')
    img=lambda u,x:(f'<image href="{u}" x="{x}" y="70" width="90" height="90" preserveAspectRatio="xMidYMid meet"/>' if (u and badges) else '')
    mid='vs' if pre else f'{h} - {a}'
    return (f'<svg viewBox="0 0 800 300" role="img" aria-label="{e(m["homeAr"])} {mid} {e(m["awayAr"])}" xmlns="http://www.w3.org/2000/svg">'
      f'<rect width="800" height="300" fill="#071a12"/><rect width="800" height="6" fill="#2fd47a"/>'
      f'<text x="400" y="42" fill="#9fc9b2" font-size="20" text-anchor="middle">{e(m["leagueAr"])} · {e(sub)}</text>'
      +img(hl,100)+img(al,610)+
      f'<text x="{145 if badges else 170}" y="{195 if badges else 150}" fill="#e8fff2" font-size="26" text-anchor="middle" font-weight="700">{e(m["homeAr"])}</text><text x="{655 if badges else 630}" y="{195 if badges else 150}" fill="#e8fff2" font-size="26" text-anchor="middle" font-weight="700">{e(m["awayAr"])}</text>'
      f'<text x="400" y="{165 if badges else 175}" fill="#ffffff" font-size="{72 if not pre else 56}" text-anchor="middle" font-weight="800" direction="ltr">{mid}</text>'
      f'<text x="400" y="272" fill="#6f9a83" font-size="16" text-anchor="middle">لايف كورة</text></svg>')
def save(path,txt):
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True);open(path,'w',encoding='utf-8').write(txt)
NS_NOTE="الأرقام من بيانات منشورة عبر واجهات Football-Data.org وTheSportsDB، وقد تُصحح لاحقا. التقرير مكتوب آليا من بياناتنا ولا ننسخ من المواقع الأخرى."
try:NL=json.load(open('news/list.json',encoding='utf-8'))
except Exception:NL={}
for k in list(NL):
    if '/' not in k:NL['news/'+k+'/']=dict(NL.pop(k),date=k,kind='recap')
for _v in NL.values():
    if _v.get('rumor') and not _v['title'].startswith(('تقارير','يُقال','إشاعة')):_v['title']='تقارير: '+_v['title']
def newspage(path,title,desc,main,day,kind,kws,m=None,sub='',related=()):
    url=f"{BASE}/{path}"
    img=''
    ldimg=[]
    if m is not None:
        save(path+'card.svg','<?xml version="1.0" encoding="UTF-8"?>'+svgcard(m,sub or day,False))
        ldimg=[url+'card.svg']
        img=f'<figure class="hero">{svgcard(m,sub or day,True)}<figcaption class="m">بطاقة من تصميم لايف كورة. شارات الأندية من واجهة بيانات المصدر وتعود لأصحابها.</figcaption></figure>'
    ph=(matchph(m,path,day) if m is not None else (TOPPH.get(path.replace('news/topic-','').strip('/')) or pickph(path,day)))
    if ph:img=phfig(ph,title)+img;ldimg=[ph['thumb']]+ldimg
    rel=''.join(f"<a class='rcard' href='{BASE}/{u}'>{catchip(_relkind(u))}<h3>{e(t)}</h3></a>" for u,t in related)
    body=(f"<nav class='m' aria-label='مسار التصفح'><a href='{BASE}/'>الرئيسية</a> › <a href='{BASE}/news/'>الأخبار</a> › {e(kindname.get(kind,'تقرير'))}</nav>"
          f"<h1>{e(title)}</h1><div class='ameta'>{catchip(kindname.get(kind,'تقرير'))}<time datetime='{day}'>{e(dn(day))}</time><span>· قراءة ~{max(1,round(len(re.sub('<[^>]+>',' ',main).split())/200))} دقيقة</span></div><p class='lead'><strong>{e(desc)}</strong></p>{img}{main}"
          +(f"<h2 class='nsec'>مزيد من الأخبار</h2><div class='ngrid'>{rel}</div>" if rel else '')
          +f"<p class='m'>{e(NS_NOTE)}</p>")
    now_iso=day+'T00:00:00+00:00'  # stable: keeps the page (and its sitemap lastmod) unchanged between runs
    ld=[{'@context':'https://schema.org','@type':'NewsArticle','headline':title[:110],'description':desc,'inLanguage':'ar','datePublished':day+'T00:00:00+00:00','dateModified':now_iso,
         'articleSection':kindname.get(kind,'تقرير'),'keywords':', '.join(kws),'image':ldimg,'author':{'@type':'Organization','name':'لايف كورة','url':BASE+'/'},
         'publisher':{'@type':'Organization','name':'لايف كورة','url':BASE+'/'},'mainEntityOfPage':{'@type':'WebPage','@id':url}},
        {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'الرئيسية','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'الأخبار','item':BASE+'/news/'},{'@type':'ListItem','position':3,'name':title,'item':url}]}]
    write(path+'index.html',title,desc,body,ld,on='news',kw=kws,img=(ldimg[0] if ldimg else ''),typ='article',pub=day+'T00:00:00+00:00')
    NL[path]={'title':title,'desc':desc,'date':day,'kind':kind,'img':(path+'card.svg' if m is not None else ''),'photo':(ph['thumb'] if ph else ''),'photod':(ph if ph else None),'kw':kws,'alt':(f"{m['homeAr']} {m['awayAr']}" if m is not None else '')}
kindname={'recap':'حصاد يومي','league-recap':'نتائج الدوري','preview':'مباريات الغد','league-preview':'معاينة الدوري','leader':'الترتيب','change':'تغيير في الصدارة','article':'مقال شرح','daily':'أخبار اليوم','match-preview':'معاينة مباراة','match-report':'تقرير مباراة'}
bydays={}
for m in ms:bydays.setdefault(m['localDay'],[]).append(m)
today_=D['today']
def lgslug(m):return SLUG.get(m['league'],slug(m['league']))
for day,L in sorted(bydays.items()):
    L.sort(key=lambda x:x['date'])
    done=[x for x in L if x['state']=='post']
    # day recap: whole day finished
    if day<=today_ and len(L)>=3 and len(done)==len(L):
        tot=sum(sum(gi(x)) for x in L);hw=sum(1 for x in L if gi(x)[0]>gi(x)[1]);aw=sum(1 for x in L if gi(x)[0]<gi(x)[1]);dr=len(L)-hw-aw
        top=max(L,key=lambda x:(sum(gi(x)),abs(gi(x)[0]-gi(x)[1])));big=max(L,key=lambda x:abs(gi(x)[0]-gi(x)[1]))
        cs=sum(1 for x in L if 0 in gi(x))
        title=f"حصاد مباريات {dn(day)}: {mb(len(L))} و{gl(tot)}"
        intro=f"أقيمت يوم {dn(day)} {mb(len(L))} في الدوريات التي نغطيها، سجلت فيها الفرق {gl(tot)} بمعدل {tot/len(L):.1f} هدف في المباراة. انتهت {mb(hw)} بفوز أصحاب الأرض و{mb(aw)} بفوز الضيوف و{mb(dr)} بالتعادل."
        hi=f"أكثر المباريات تسجيلا كانت مباراة {top['homeAr']} و{top['awayAr']} في {top['leagueAr']}، وانتهت {gi(top)[0]}-{gi(top)[1]} بمجموع {gl(sum(gi(top)))}."
        if abs(gi(big)[0]-gi(big)[1])>=3:hi+=f" وأكبر فارق في النتيجة سجل في مباراة {big['homeAr']} و{big['awayAr']} ({gi(big)[0]}-{gi(big)[1]})."
        hi+=f" وفي {mb(cs).replace('مباراتان','مباراتين')} لم تهتز شباك أحد الفريقين."
        main=f"<p>{e(hi)}</p>"
        gm={}
        for x in L:gm.setdefault(x['leagueAr'],[]).append(x)
        for lg_,xs in gm.items():
            main+=f"<h2>{e(lg_)}</h2>"+''.join(row(x) for x in xs)
        main+=f"<p>راجع <a href='{BASE}/standings/'>الترتيب المحدث</a> و<a href='{BASE}/live/'>المباريات الجارية</a>.</p>"
        rel=[(f'news/{day}/{lgslug(xs[0])}/',f"نتائج {lg_} ليوم {dn(day)}") for lg_,xs in gm.items() if all(y['state']=='post' for y in xs)]
        newspage(f'news/{day}/',title,intro,main,day,'recap',['نتائج المباريات','حصاد اليوم','كرة القدم']+list(gm),top,dn(day),rel)
    # per-league recaps
    gm={}
    for x in L:gm.setdefault((x['league'],x['leagueAr']),[]).append(x)
    for (c,lg_),xs in gm.items():
        if day>today_:continue
        if c not in ('PL','PD','SA','BL1','FL1','CL'):continue
        fin=[x for x in xs if x['state']=='post']
        if not xs or len(fin)!=len(xs):continue
        tot=sum(sum(gi(x)) for x in xs);top=max(xs,key=lambda x:(sum(gi(x)),abs(gi(x)[0]-gi(x)[1])))
        title=f"نتائج {lg_} ليوم {dn(day)}"
        intro=f"انتهت {mb(len(xs))} في {lg_} يوم {dn(day)} وسجلت الفرق {gl(tot)}. أبرز نتيجة: {top['homeAr']} {gi(top)[0]}-{gi(top)[1]} {top['awayAr']}."
        win=[x for x in xs if gi(x)[0]!=gi(x)[1]]
        main="<h2>النتائج</h2>"+''.join(row(x) for x in xs)
        main+=f"<p>{e(intro)}</p>"
        if win:
            bw=max(win,key=lambda x:abs(gi(x)[0]-gi(x)[1]));wn=bw['homeAr'] if gi(bw)[0]>gi(bw)[1] else bw['awayAr']
            main+=f"<p>أوسع فوز كان لـ{e(wn)} بنتيجة {gi(bw)[0]}-{gi(bw)[1]} في مباراة {e(bw['homeAr'])} و{e(bw['awayAr'])}.</p>"
        sl=lgslug(top)
        main+=f"<p><a href='{BASE}/league/{sl}/'>صفحة {e(lg_)}: الترتيب والمباريات</a></p>"
        newspage(f'news/{day}/{sl}/',title,intro,main,day,'league-recap',['نتائج '+lg_,lg_,'كرة القدم'],top,dn(day),[(f'news/{day}/','حصاد مباريات '+dn(day))] if f'news/{day}/' in NL else [])
    # daily preview: tomorrow's matches (trending piece, regenerated every run)
    pre=[x for x in L if x['state']=='pre']
    tmr_=(datetime.strptime(today_,'%Y-%m-%d')+__import__('datetime').timedelta(days=1)).strftime('%Y-%m-%d')
    if day==tmr_ and pre:
        BIGLG={'CL':4,'PD':3,'PL':3,'SA':2,'BL1':2,'FL1':1,'SPL':1,'MAR':1}
        BIGTEAMS=['ريال مدريد','برشلونة','أتلتيكو','مانشستر','ليفربول','أرسنال','تشيلسي','توتنهام','نيوكاسل','بايرن','دورتموند','يوفنتوس','ميلان','إنتر','باريس','نابولي','الهلال','النصر','الرجاء','الوداد']
        def hot(x):return BIGLG.get(x['league'],0)+sum(1 for t in BIGTEAMS if t in x['homeAr'] or t in x['awayAr'])
        top=max(pre,key=hot)
        WD2=['الإثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
        MO2=['يناير','فبراير','مارس','أبريل','ماي','يونيو','يوليوز','غشت','شتنبر','أكتوبر','نونبر','دجنبر']
        d2=datetime.strptime(day,'%Y-%m-%d')
        dname=f"{WD2[d2.weekday()]} {d2.day} {MO2[d2.month-1]} {d2.year}"
        def mtime(x):
            t=datetime.fromisoformat(str(x['date']).replace('Z','+00:00')).astimezone(Z)
            return f"{x['localTime']} غرينتش ({tzutil.fmt(t,'ma')} المغرب)"
        gmp={}
        for x in pre:gmp.setdefault(x['leagueAr'],[]).append(x)
        title=f"مباريات الغد: المواعيد والقنوات الناقلة ({dname})"
        desc=f"دليل مباريات {dname}: {mb(len(pre))} في {len(gmp)} بطولة، بموعد كل مباراة بتوقيت غرينتش والمغرب وقناتها الرسمية الناقلة، وعلى رأسها {top['homeAr']} × {top['awayAr']}."
        main=f"<h2>⭐ مباراة الغد: {e(top['homeAr'])} × {e(top['awayAr'])}</h2><div class='card'><div class='m'>🏆 {e(top['leagueAr'])}</div><div class='m'>🕐 {e(mtime(top))}</div><div class='m'>📺 <b>{e(top.get('tv') or 'تتحدد القناة قريبا')}</b></div></div>"
        for lg_,xs in gmp.items():
            main+=f"<h2>{e(lg_)}</h2><ul>"+''.join(f"<li><b>{e(x['homeAr'])} × {e(x['awayAr'])}</b> — {e(mtime(x))} · {e(x.get('tv') or 'القناة غير مؤكدة')}</li>" for x in xs)+'</ul>'
        main+=f"<p>يتجدد هذا الدليل يوميا: <a href='{BASE}/tomorrow/'>مباريات الغد</a> · <a href='{BASE}/standings/'>ترتيب الدوريات</a> · <a href='{BASE}/'>مباريات اليوم</a></p>"
        newspage(f'news/preview-{day}/',title,desc,main,day,'preview',['مباريات الغد','القنوات الناقلة','مواعيد المباريات','الدوريات الأوروبية']+list(gmp),top,'GMT '+top['localTime'],[])
# (leader/leader-change pages removed: mechanical filler; old URLs redirect to the hub below)
os.makedirs('news',exist_ok=True)
kindname['topic']='قسم'
# topic sections: evergreen explainers with links to official sources (no third-party text or photos)
TOP=[('national-teams','المنتخبات الوطنية','أخبار المنتخبات: المغرب أولا ثم المنتخبات العربية والإفريقية والأوروبية. نتائج المنتخبات تظهر في صفحات المباريات عند توفرها، وللأخبار الرسمية (القوائم، التشكيلات، العقوبات) نحيلك على مصدرها.',[('الجامعة الملكية المغربية لكرة القدم','https://www.frmf.ma'),('الاتحاد الأفريقي CAF','https://www.cafonline.com'),('فيفا','https://www.fifa.com')]),
('transfers','الانتقالات','الانتقالات تعلنها الأندية رسميا على مواقعها وحساباتها. لا ننشر إشاعات، وكل خبر انتقال عندنا يرتبط بمصدر رسمي ويُكتب بصياغتنا.',[('فيفا: نظام الانتقالات','https://www.fifa.com'),('الاتحاد الأوروبي UEFA','https://www.uefa.com')]),
('injuries','الإصابات والغيابات','إصابات اللاعبين وغياباتهم تعلنها الأندية. نرجع إلى البيانات الرسمية للنادي أو الاتحاد ولا نخمن مدة الغياب.',[('الاتحاد الأوروبي UEFA','https://www.uefa.com'),('الدوري الإنجليزي الممتاز','https://www.premierleague.com')]),
('coaches','المدربون','تعيينات المدربين وإقالاتهم تصدر في بيانات رسمية للأندية والاتحادات. نلخصها بكلماتنا ونضع رابط البيان.',[('الليغا','https://www.laliga.com'),('البوندسليغا','https://www.bundesliga.com')]),
('referees','التحكيم','قرارات الحكام تُفهم من قوانين اللعبة. اقرأ شرحنا لقاعدة التسلل وVAR والبطاقات، والنص الرسمي للقوانين عند الهيئة المنظمة.',[('IFAB: قوانين اللعبة','https://www.theifab.com'),('فيفا','https://www.fifa.com')]),
('rules','القوانين والقواعد','شروحات مبسطة لقوانين كرة القدم بأمثلة، كتبناها بأنفسنا، مع رابط النص الرسمي للقوانين.',[('IFAB: قوانين اللعبة','https://www.theifab.com')]),
('history','تاريخ كرة القدم','محطات من تاريخ البطولات والأندية والمنتخبات بصياغة أصلية، مع إحالة إلى سجلات الاتحادات الرسمية.',[('فيفا','https://www.fifa.com'),('CAF','https://www.cafonline.com')]),
('womens-football','كرة القدم النسائية','تغطية البطولات النسائية ومنتخبات السيدات، من النتائج المتاحة في بياناتنا ومن مصادر الاتحادات الرسمية.',[('فيفا','https://www.fifa.com'),('CAF','https://www.cafonline.com')]),
('youth','الناشئون والشباب','بطولات الفئات السنية ومواهب الأكاديميات، نكتبها من بيانات الاتحادات الرسمية.',[('فيفا','https://www.fifa.com'),('UEFA','https://www.uefa.com')]),
('awards','الجوائز','الجوائز الفردية والجماعية تعلنها الجهات المنظمة. نكتب الخبر بصياغتنا ونضع رابط الإعلان الرسمي.',[('فيفا','https://www.fifa.com'),('UEFA','https://www.uefa.com'),('CAF','https://www.cafonline.com')]),
('tournaments','البطولات','دوري أبطال أوروبا ودوري أبطال إفريقيا وكأس الكونفدرالية والدوريات المحلية: مواعيدها ونتائجها في صفحات المباريات والترتيب عندنا.',[('UEFA','https://www.uefa.com'),('CAF','https://www.cafonline.com')]),
('tactics','التكتيك','قراءة مبسطة للخطط وطرق اللعب (مثل الضغط العالي والدفاع المنخفض) بأمثلة عامة، بدون نسخ من تحليلات الآخرين.',[('UEFA: التحليل الفني','https://www.uefa.com')])]
for sl,name,txt,srcs in TOP:
    links=''.join(f"<li><a href='{u}' rel='noopener nofollow' target='_blank'>{e(n)} ↗</a></li>" for n,u in srcs)
    main=f"<p>{e(txt)}</p><h2>مصادر رسمية</h2><ul>{links}</ul><h2>مقالات ذات صلة</h2><p><a href='{BASE}/articles.html'>شروحات وأدلة لايف كورة</a> · <a href='{BASE}/news/'>آخر الأخبار</a> · <a href='{BASE}/standings/'>الترتيب</a></p>"
    newspage(f'news/topic-{sl}/',f'{name}: أخبار وشروحات | لايف كورة',txt[:150],main,today_,'topic',[name,'كرة القدم','أخبار'],None,'',[])
for _k,_v in list(NL.items()):
    if _v.get('kind') in ('leader','change','story') or (_v.get('kind') in ('preview','league-preview') and str(_v.get('date',''))<today_):
        save(_k+'index.html',f"<!doctype html><html lang='ar'><head><meta charset='utf-8'><meta name='robots' content='noindex'><link rel='canonical' href='{BASE}/news/'><meta http-equiv='refresh' content='0;url={BASE}/news/'><title>انتقلت الصفحة</title></head><body><a href='{BASE}/news/'>الأخبار</a></body></html>")
        del NL[_k]
json.dump(NL,open('news/list.json','w',encoding='utf-8'),ensure_ascii=False)
ART=[(a,t) for a,t in [('news-offside-rule','قاعدة التسلل في كرة القدم: شرح مبسط بالأمثلة'),('news-var-explained','حكم الفيديو المساعد VAR: ماذا يراجع بالضبط؟'),('news-cards-explained','البطاقة الصفراء والحمراء: متى تُشهر ولماذا؟'),('news-how-leagues-work','كيف يعمل نظام الدوري والكأس؟ الفرق بين البطولتين'),('news-match-time-zones','كيف نعرض أوقات المباريات بتوقيت غرينتش وبلدان المنطقة'),('news-penalty-kick','ركلة الجزاء: متى تُحتسب وكيف تُنفذ؟'),('news-stoppage-time','الوقت بدل الضائع: كيف يُحدد ولماذا يختلف؟')] if os.path.exists(a+'.html')]
SRCX=[('UEFA','https://www.uefa.com'),('FIFA','https://www.fifa.com'),('الاتحاد الأفريقي (CAF)','https://www.cafonline.com'),('الدوري الإنجليزي الممتاز','https://www.premierleague.com'),('الليغا','https://www.laliga.com'),('البوندسليغا','https://www.bundesliga.com'),('الجامعة الملكية المغربية لكرة القدم','https://www.frmf.ma')]
hub='<h1>أخبار كرة القدم العالمية</h1><p class="m">مقالات يومية متجددة عن الكرة العالمية: مباريات الغد والقنوات الناقلة، أبرز النتائج، والمواضيع الساخنة في الدوريات الكبرى. كل تقرير يُكتب من بياناتنا ولا ننسخ من المواقع الأخرى.</p>'
def ncard2(k,v):
    _src=((v.get('photod') or {}).get('thumb')) or v.get('photo') or ((BASE+'/'+v['img']) if v.get('img') else '')
    im=f"<img src='{_src}' alt='{e(v.get('alt') or v['title'])}' loading='lazy'>" if _src else ''
    return (f"<a class='ncard2' href='{BASE}/{k}'>{im}<span class='tx'>{catchip(kindname.get(v.get('kind'),''))}"
            f"<h3>{e(v['title'])}</h3><span class='ex'>{e(v.get('desc') or '')}</span>"
            f"<span class='nmeta'>{e(dn(v['date']))}</span></span></a>")
latest=sorted([kv for kv in NL.items() if kv[1]['kind']!='topic' and not (kv[1]['kind']=='daily' and kv[1].get('date')==today_)],key=lambda kv:(kv[1]['date'],kv[0]),reverse=True)
DAILY=sorted([(k,v) for k,v in NL.items() if v.get('kind')=='daily' and v.get('date')==today_],key=lambda kv:-kv[1].get('ord',0))
if DAILY:
    def _dtag(v):
        r="<span class='tag'>"+e(v.get('cat','أخبار'))+"</span>"
        if v.get('rumor'):r+=" <span class='tag tag2'>تقارير غير مؤكدة</span>"
        return r
    def _dmeta(v):return "<span class='nmeta'>"+e(dn(v['date']))+" · "+e(v.get('time',''))+" GMT</span>"
    _k0,_v0=DAILY[0];_p0=_v0.get('photod') or {}
    hub+=("<h2>أخبار اليوم</h2><a class='hcard' href='"+BASE+'/'+_k0+"'><img src='"+_p0.get('thumb','')+"' alt='"+e(_v0.get('alt') or _v0['title'])+"'><span class='ov'>"+_dtag(_v0)+"<h2>"+e(_v0['title'])+"</h2>"+_dmeta(_v0)+"</span></a>")
    for _k,_v in DAILY[1:5]:
        _ph=(_v.get('photod') or {}).get('thumb','')
        hub+=("<a class='ncard' href='"+BASE+'/'+_k+"'><span class='tx'>"+catchip(_v.get('cat','أخبار'))+(" <span class='tag tag2'>تقارير</span>" if _v.get('rumor') else '')+"<h3>"+e(_v['title'])+"</h3>"+_dmeta(_v)+"</span>"+("<img src='"+_ph+"' alt='"+e(_v.get('alt') or _v['title'])+"' loading='lazy'>" if _ph else '')+"</a>")
_tk=DAILY[:8] if DAILY else latest[:8]
if _tk:
    def _tkitem(kv):
        _k,_v=kv
        return f"<a class='tk' href='{BASE}/{_k}'>{catchip(_v.get('cat') or kindname.get(_v.get('kind'),''))}<span>{e(_v['title'])}</span></a>"
    hub+=("<div class='ticker' role='region' aria-label='أبرز الأخبار'><span class='tklab'>الأبرز</span><div class='tkitems'>"+''.join(_tkitem(kv) for kv in _tk)+"</div></div>")
_f=next(((k,v) for k,v in latest if v.get('photo')),None)
_fkey=None
if not DAILY and _f:
    _ph0=(_f[1].get('photod') or {}).get('thumb','') or (_f[1].get('photo') or '')
    hub+=("<h2 class='nsec'>الخبر الأبرز</h2><a class='hcard' href='"+BASE+'/'+_f[0]+"'><img src='"+_ph0+"' alt='"+e(_f[1].get('alt') or _f[1]['title'])+"'><span class='ov'>"+catchip(kindname.get(_f[1].get('kind'),''))+"<h2>"+e(_f[1]['title'])+"</h2><span class='nmeta'>"+e(dn(_f[1]['date']))+"</span></span></a>")
    _fkey=_f[0]
_grid=[kv for kv in latest[:40] if kv[0]!=_fkey]
hub+='<h2 class="nsec">آخر الأخبار</h2><div class="ngrid">'+''.join(ncard2(k,v) for k,v in _grid)+'</div>'
hub+='<h2 class="nsec">أقسام الأخبار</h2><div class="grid">'+''.join(f"<a href='{BASE}/news/topic-{t[0]}/'>{e(t[1])}</a>" for t in TOP)+'</div>'
try:PRS=json.load(open('press.json',encoding='utf-8'))
except Exception:PRS={'items':[]}
if PRS.get('items'):
    hub+="<h2 class='nsec'>في الصحافة</h2><p class='m'>عناوين من مواقع إخبارية عربية، تُجمع آليا. نعرض العنوان واسم المصدر فقط والحقوق لأصحابها. الرابط يفتح الموقع الأصلي. لا نملك هذه المقالات ولا نعدل عليها. <a href='https://currentsapi.services/' rel='noopener nofollow' target='_blank'>Powered by Currents API</a></p><ul class='press'>"+''.join(f"<li><a href='{e(p['u'])}' rel='noopener nofollow ugc' target='_blank'>{e(p['t'])}</a><span class='src'>{e(p['d'])}</span></li>" for p in PRS['items'][:20])+'</ul>'
hub+='<h2 class="nsec">مقالات وشروحات</h2><div class="grid">'+''.join(f"<a href='{BASE}/{a}.html'>{e(t)}</a>" for a,t in ART)+'</div>'
hub+="<h2 class='nsec'>مصادر رسمية للأخبار</h2><p class='m'>للأخبار العاجلة والبيانات الرسمية (انتقالات، عقوبات، تغيير مواعيد) راجع المواقع الرسمية:</p><div class='grid'>"+''.join(f"<a href='{u}' rel='noopener nofollow' target='_blank'>{e(n)} ↗</a>" for n,u in SRCX)+'</div>'
hubld=[{'@context':'https://schema.org','@type':'CollectionPage','name':'أخبار كرة القدم | لايف كورة','inLanguage':'ar','url':BASE+'/news/'},{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'الرئيسية','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'الأخبار','item':BASE+'/news/'}]}]
write('news/index.html','أخبار كرة القدم: نتائج ومواعيد وتقارير يومية','نتائج ومواعيد ومعاينات ومتصدري الدوريات يوميا بتوقيت غرينتش، مع مقالات شرح لقوانين كرة القدم وروابط المصادر الرسمية.',hub,hubld,on='news',kw=['أخبار كرة القدم','نتائج المباريات','مواعيد المباريات','ترتيب الدوريات'])
# Patch hero images + sync stale baked-in CSS + AdSense + theme toggle on already-published article pages.
# Daily articles carry a stale CSS snapshot; swap the whole <style> block for the current
# theme CSS. Idempotent: pages carrying the '/*lk3*/' version marker (v3 theme: light/dark
# toggle) are skipped, so all pages get re-synced exactly once after the v3 merge.
# Also inject the early theme script (follows the visitor's saved/system theme) before
# </head>, swaps the old emoji logo for the new SVG tile mark, and adds the toggle
# button right after the new logo anchor (header markup is identical on all sampled
# article pages). External articles have NO AdSense script/unit at all
# (unlike write() pages, which carry GATAG in <head>): inject GATAG (AdSense + GA) before
# </head> and one Display unit before </main>.
# External articles also have NO AdSense script/unit at all (unlike write() pages,
# which carry GATAG in <head>): inject GATAG (AdSense + GA, same snippet as the
# rest of the site) before </head> and one Display unit before </main>.
_AD_UNIT='<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-5666061164447231" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({})</script>'
_ART_CSS=".artimg{width:100%;aspect-ratio:16/9;max-height:420px;object-fit:cover;border-radius:14px;display:block}@media(max-width:560px){.artimg{max-height:320px}}"
_CUR_STYLE=CSS[CSS.find('<style>'):]
_THEME_SCRIPT_OLDER="<script id='lk-theme-init'>(function(){var d=document.documentElement;function tc(t){var m=document.querySelector('meta[name='theme-color']');if(!m){m=document.createElement('meta');m.setAttribute('name','theme-color');document.head.appendChild(m)}m.content=t==='light'?'#f4f7f5':'#060a08'}try{if(!d.hasAttribute('data-theme')){var s=null;try{s=localStorage.getItem('lk-theme')}catch(e){}if(s!=='light'&&s!=='dark')s=window.matchMedia&&matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';d.setAttribute('data-theme',s)}}catch(e){d.setAttribute('data-theme','dark')}tc(d.getAttribute('data-theme')||'dark');document.addEventListener('DOMContentLoaded',function(){function sync(){var l=d.getAttribute('data-theme')==='light';var b=document.querySelectorAll('[data-theme-toggle]');for(var i=0;i<b.length;i++){b[i].setAttribute('aria-pressed',l?'true':'false')}}var b=document.querySelectorAll('[data-theme-toggle]');for(var i=0;i<b.length;i++){b[i].addEventListener('click',function(){var n=d.getAttribute('data-theme')==='light'?'dark':'light';d.setAttribute('data-theme',n);try{localStorage.setItem('lk-theme',n)}catch(e){}tc(n);sync()})}sync()})})();</script>"
_THEME_SCRIPT_OLD="<script id='lk-theme-init'>(function(){var d=document.documentElement;function tc(t){var m=document.querySelector('meta[name='theme-color']');if(!m){m=document.createElement('meta');m.setAttribute('name','theme-color');document.head.appendChild(m)}m.content=t==='light'?'#f4f7f5':'#060a08'}try{if(!d.hasAttribute('data-theme')){var s=null;try{s=localStorage.getItem('lk-theme')}catch(e){}if(s!=='light'&&s!=='dark')s='light';d.setAttribute('data-theme',s)}}catch(e){d.setAttribute('data-theme','light')}tc(d.getAttribute('data-theme')||'light');document.addEventListener('DOMContentLoaded',function(){function sync(){var l=d.getAttribute('data-theme')==='light';var b=document.querySelectorAll('[data-theme-toggle]');for(var i=0;i<b.length;i++){b[i].setAttribute('aria-pressed',l?'true':'false')}}var b=document.querySelectorAll('[data-theme-toggle]');for(var i=0;i<b.length;i++){b[i].addEventListener('click',function(){var n=d.getAttribute('data-theme')==='light'?'dark':'light';d.setAttribute('data-theme',n);try{localStorage.setItem('lk-theme',n)}catch(e){}tc(n);sync()})}sync()})})();</script>"
_THEME_SCRIPT='<script id=\'lk-theme-init\'>(function(){var d=document.documentElement;function tc(t){var m=document.querySelector(\'meta[name="theme-color"]\');if(!m){m=document.createElement(\'meta\');m.setAttribute(\'name\',\'theme-color\');document.head.appendChild(m)}m.content=t===\'light\'?\'#f4f7f5\':\'#060a08\'}try{if(!d.hasAttribute(\'data-theme\')){var s=null;try{s=localStorage.getItem(\'lk-theme\')}catch(e){}if(s!==\'light\'&&s!==\'dark\')s=\'light\';d.setAttribute(\'data-theme\',s)}}catch(e){d.setAttribute(\'data-theme\',\'light\')}tc(d.getAttribute(\'data-theme\')||\'light\');document.addEventListener(\'DOMContentLoaded\',function(){function sync(){var l=d.getAttribute(\'data-theme\')===\'light\';var b=document.querySelectorAll(\'[data-theme-toggle]\');for(var i=0;i<b.length;i++){b[i].setAttribute(\'aria-pressed\',l?\'true\':\'false\')}}var b=document.querySelectorAll(\'[data-theme-toggle]\');for(var i=0;i<b.length;i++){b[i].addEventListener(\'click\',function(){var n=d.getAttribute(\'data-theme\')===\'light\'?\'dark\':\'light\';d.setAttribute(\'data-theme\',n);try{localStorage.setItem(\'lk-theme\',n)}catch(e){}tc(n);sync()})}sync()})})();</script>'
_TT_BTN='<button class="tt" type="button" data-theme-toggle aria-label="تبديل الوضع الفاتح والداكن" title="فاتح / داكن"><svg class="ic-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="ic-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg></button>'
_LOGO_OLD='<a class="logo" href="https://livekooraofficial.com/">⚽ لايف <b>كورة</b></a>'
_LOGO_NEW='<a class="logo" href="https://livekooraofficial.com/" aria-label="لايف كورة"><svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><defs><linearGradient id="lkg" x1="0" y1="0" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#22d36b"/><stop offset="1" stop-color="#0fb35a"/></linearGradient></defs><rect width="34" height="34" rx="9" fill="url(#lkg)"/><polygon points="17,10.5 22.7,14.6 20.5,21.4 13.5,21.4 11.3,14.6" fill="#fff"/><g stroke="#fff" stroke-width="2" stroke-linecap="round"><path d="M17 10.5V5"/><path d="M22.7 14.6l5.5-1.8"/><path d="M20.5 21.4l3.4 4.7"/><path d="M13.5 21.4l-3.4 4.7"/><path d="M11.3 14.6l-5.5-1.8"/></g></svg>لايف <b>كورة</b></a>'
import glob as _ga
try:EDS=set(json.load(open('news/editorial.json',encoding='utf-8')))
except Exception:EDS=set()
for _p in sorted(set(_ga.glob('news/**/index.html',recursive=True))):
    _sl=_p.split('/')[-2]
    _ads=_sl in EDS or _sl.startswith(('mp-','rp-'))
    try:_h=open(_p,encoding='utf-8').read()
    except Exception:continue
    _chg=False
    _m=_re.search(r'<style>.*?</style>',_h,_re.S)
    if _m and '/*lk3*/' not in _m.group(0):
        _h=_h[:_m.start()]+_CUR_STYLE+_h[_m.end():];_chg=True
    if "<figure class='hero'><img " in _h and "class='artimg'" not in _h:
        _h=_h.replace("<figure class='hero'><img ","<figure class='hero'><img class='artimg' ",1);_chg=True
    elif 'artimg' not in _h and '</style>' in _h:
        _h=_h.replace('</style>',_ART_CSS+'</style>',1);_chg=True
    if not _ads and 'pagead2.googlesyndication.com' in _h:
        _h=re.sub(r'<script async src="https://pagead2\.googlesyndication\.com[^>]*></script>','',_h);_chg=True
    if not _ads and '<ins class="adsbygoogle"' in _h:
        _h=re.sub(r'<ins class="adsbygoogle".*?push\(\{\}\)</script>','',_h,flags=re.S);_chg=True
    if _ads and 'pagead2.googlesyndication.com' not in _h and '</head>' in _h:
        _h=_h.replace('</head>',GATAG+'</head>',1);_chg=True
    if _THEME_SCRIPT_OLD in _h:
        _h=_h.replace(_THEME_SCRIPT_OLD,_THEME_SCRIPT,1);_chg=True
    elif _THEME_SCRIPT_OLDER in _h:
        _h=_h.replace(_THEME_SCRIPT_OLDER,_THEME_SCRIPT,1);_chg=True
    elif "id='lk-theme-init'" not in _h and '</head>' in _h:
        _h=_h.replace('</head>',_THEME_SCRIPT+'</head>',1);_chg=True
    if _LOGO_OLD in _h:
        _h=_h.replace(_LOGO_OLD,_LOGO_NEW,1);_chg=True
    if '<button class="tt"' not in _h and _LOGO_NEW in _h:
        _h=_h.replace(_LOGO_NEW,_LOGO_NEW+_TT_BTN,1);_chg=True
    if _ads and '<ins class="adsbygoogle"' not in _h and '</main>' in _h:
        _h=_h.replace('</main>',_AD_UNIT+'</main>',1);_chg=True
    if _chg:open(_p,'w',encoding='utf-8').write(_h)
# news sitemap (items from the last 2 days)
from datetime import timedelta as _td
cut=(datetime.strptime(today_,'%Y-%m-%d')-_td(days=2)).strftime('%Y-%m-%d')
nsm='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">'
_allnews=sorted([kv for kv in NL.items() if kv[1].get('kind')!='topic'],key=lambda kv:(kv[1]['date'],kv[0]),reverse=True)
for k,v in _allnews:
    if v['date']>=cut:nsm+=f"<url><loc>{BASE}/{k}</loc><news:news><news:publication><news:name>لايف كورة</news:name><news:language>ar</news:language></news:publication><news:publication_date>{v['date']}T00:00:00+00:00</news:publication_date><news:title>{html.escape(v['title'])}</news:title></news:news></url>"
nsm+='</urlset>'
save('news-sitemap.xml',nsm)

# top scorers pages
try:SC=json.load(open('scorers.json',encoding='utf-8'))
except Exception:SC={}
SC={k:v for k,v in SC.items() if isinstance(v,dict) and v.get('list')}
def scorers_table(c,limit=20):
    rows=''
    for i,r in enumerate(SC[c]['list'][:limit],1):
        rows+=f"<tr><td class='pos'>{i}</td><td class='tm'>{e(r['name'] or '')}</td><td class='tm'><a href='{BASE}/team/{slug(r['team'])}/'><img src='{e(r.get('teamLogo') or '')}' alt='' loading='lazy' width='22' height='22'>{e(tar(r['team']))}</a></td><td class='pts'>{r['goals']}</td><td>{r['assists']}</td><td class='hx'>{r['pen']}</td><td class='hx'>{r['played']}</td></tr>"
    return "<div class='tw'><table><thead><tr><th>#</th><th class='tm'>اللاعب</th><th class='tm'>الفريق</th><th>أهداف</th><th>صناعة</th><th class='hx'>جزاء</th><th class='hx'>لعب</th></tr></thead><tbody>"+rows+"</tbody></table></div>"
if SC:
    for c in SC:
        n=LN.get(c,c);ssn=SC[c].get('season') or ''
        write(f"scorers/{SLUG.get(c,slug(c))}/index.html",f"ترتيب هدافي {n} {ssn}",f"قائمة هدافي {n} لموسم {ssn}: الأهداف والصناعة لكل لاعب، تتحدث تلقائيا مع كل جولة.",f"<h1>هدافو {n}</h1><p class='m'>موسم <bdi>{ssn}/{str(int(ssn)+1)[2:]}</bdi> · يتحدث تلقائيا بعد كل جولة.</p>"+scorers_table(c),on='scorers',kw=[f'هدافي {n}','ترتيب الهدافين','هداف الدوري'])
    shub=''.join(f"<h2><a href='{BASE}/scorers/{SLUG.get(c,slug(c))}/'>{e(LN.get(c,c))}</a></h2>"+scorers_table(c,5) for c in ['PL','PD','SA','BL1','FL1','CL'] if c in SC)
    write("scorers/index.html","ترتيب هدافي الدوريات الكبرى","قوائم هدافي الدوري الإنجليزي والإسباني والإيطالي والألماني والفرنسي ودوري أبطال أوروبا، تتحدث تلقائيا بعد كل جولة.","<h1>هدافو الدوريات</h1><p class='m'>أفضل 5 هدافين في كل بطولة. اضغط على اسم البطولة للقائمة الكاملة (20 لاعبا).</p>"+shub,on='scorers',kw=['هدافي الدوري','ترتيب الهدافين','الحذاء الذهبي'])
# index prerender
today=D['today'];tm=[m for m in ms if m['localDay']==today] or ms[:20]
tm.sort(key=lambda x:x['date'])
def _minlabel(m):
    if m.get('ht'):return 'استراحة'
    if m.get('minute'):return f"جارية {m['minute']}′"
    return 'جارية'
def _srow(m):
    stt=(f'<span class="st">{m["localTime"]}<small>GMT</small></span>' if m['state']=='pre' else '<span class="st end">انتهت</span>' if m['state']=='post' else f'<span class="st live">{_minlabel(m)}</span>')
    scc=('vs' if m['state']=='pre' else sc(m))
    cls='pre' if m['state']=='pre' else ('in' if m['state']=='in' else '')
    tv=e(m.get('tv') or 'غير مؤكد، تحقق من مزودك')
    hl,al=e(m.get('homeLogo') or ''),e(m.get('awayLogo') or '')
    return (f'<div class="m"><div class="mr">{stt}'
      f'<span class="th"><a href="{BASE}/match/{m["id"]}/"><img src="{hl}" alt="" loading="lazy" width="26" height="26"><b>{e(m["homeAr"])}</b></a></span>'
      f'<span class="score {cls}" dir="rtl">{scc}</span>'
      f'<span class="ta"><a href="{BASE}/match/{m["id"]}/"><img src="{al}" alt="" loading="lazy" width="26" height="26"><b>{e(m["awayAr"])}</b></a></span></div>'
      f'</div>')
def _grouped(rows):
    g={}
    for m in rows:g.setdefault(m.get('leagueAr') or '',[]).append(m)
    _o={'in':0,'pre':1,'post':2}
    ent=[]
    for l,ms_ in g.items():
        ms_.sort(key=lambda x:(_o.get(x['state'],1),x['date']))
        ent.append((0 if any(x['state']=='in' for x in ms_) else 1,l,ms_))
    ent.sort(key=lambda t:(t[0],t[1]))
    out=''
    for _,l,ms_ in ent:
        nl=sum(1 for x in ms_ if x['state']=='in')
        out+=f'<div class="lg">{e(l)}'+(f'<span class="lvc">{nl} جارية</span>' if nl else '')+f'<span>{len(ms_)} مباراة</span></div>'+''.join(_srow(m) for m in ms_)
    return out
ssr=_grouped(tm)
_live=[m for m in ms if m['state']=='in' and (datetime.now(timezone.utc)-lt(m)).total_seconds()<4*3600]
_live.sort(key=lambda x:x['date'])
live_html=(f'<div class="lvhead"><span class="livedot"></span>مباشر الآن<span class="n">{len(_live)} مباراة</span></div>'+_grouped(_live)) if _live else ''
ld=''.join(f'<script type="application/ld+json">{json.dumps(x,ensure_ascii=False)}</script>' for x in (ev(m) for m in tm[:20]) if x)
links=' · '.join(f'<a href="league/{SLUG.get(c,slug(c))}/">{e(LN.get(c) or L[0]["leagueAr"])}</a>' for c,L in leagues.items())+'<br>'
h=open('index.html',encoding='utf-8').read()
_n6=[kv for kv in latest][:6]
news_html='<ul style="list-style:none;padding:0;margin:10px 0 0">'+''.join(f'<li style="padding:9px 0;border-bottom:1px solid var(--line)"><a href="{BASE}/{k}/" style="font-weight:700">{e(v["title"])}</a> <span class="m">{v["date"]}</span></li>' for k,v in _n6)+'</ul>'
for k,v in (('SSR',ssr),('LD',ld),('LINKS',links),('LIVE',live_html),('NEWS',news_html)):
    h=re.sub(f'<!--{k}-->.*?<!--/{k}-->',lambda _:f'<!--{k}-->{v}<!--/{k}-->',h,flags=re.S)
open('index.html','w',encoding='utf-8').write(h)
# tomorrow page
from datetime import timedelta as _td2
tmr=(datetime.strptime(today,'%Y-%m-%d')+_td2(days=1)).strftime('%Y-%m-%d')
tw=[m for m in ms if m['localDay']==tmr]
tw.sort(key=lambda x:x['date'])
twbody=f"<h1>مباريات الغد {tmr}</h1><p class='m'>جدول مباريات الغد بتوقيت غرينتش (GMT) مع القناة الرسمية الناقلة لكل مباراة. لمباريات اليوم راجع <a href='{BASE}/'>الصفحة الرئيسية</a>.</p>"
if tw:
    _lg=len({x['league'] for x in tw});_f=tw[0];_l=tw[-1]
    twbody+=f"<p>برنامج الغد يشمل <b>{len(tw)} مباراة</b> في <b>{_lg} بطولة</b>. أول انطلاقة {e(_f['homeAr'])} ضد {e(_f['awayAr'])} الساعة {lt(_f):%H:%M} بتوقيت غرينتش، وآخر مباراة {e(_l['homeAr'])} ضد {e(_l['awayAr'])} الساعة {lt(_l):%H:%M} بتوقيت غرينتش. في الجدول أسفله تجد لكل مباراة وقت المغرب والسعودية ومصر والجزائر والإمارات، والقناة الرسمية الناقلة حسب الإعلانات المنشورة، ورابط صفحة المباراة لتفاصيلها.</p>"
    _top=[x for x in tw if x['league'] in ('PL','PD','SA','BL1','FL1','CL','SPL','MAR')][:5]
    if _top:twbody+="<h2>أبرز مواجهات الغد</h2><ul>"+''.join(f"<li><a href='{BASE}/match/{x['id']}/'>{e(x['homeAr'])} ضد {e(x['awayAr'])}</a> — {e(x['leagueAr'])}، {lt(x):%H:%M} GMT</li>" for x in _top)+"</ul>"
    twbody+="<p class='m'>الجدول يُبنى آليا من مزود بيانات مرخص ويُحدَّث تلقائيا، لذلك قد يتغير موعد مباراة أو قناتها بعد النشر. تأكد دائما من إعلان الناقل الرسمي قبل المباراة، وراجع <a href='"+BASE+"/yesterday/'>نتائج أمس</a> لمتابعة ما انتهى.</p>"
    twbody+=''.join(row(x) for x in tw)
else:twbody+="<p class='m'>لا توجد مباريات مبرمجة غدا في البطولات التي نغطيها حاليا.</p>"
twld=''.join(f'<script type="application/ld+json">{json.dumps(x,ensure_ascii=False)}</script>' for x in [x for x in (ev(x) for x in tw[:20]) if x]+[{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'الرئيسية','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'مباريات الغد','item':BASE+'/tomorrow/'}]}])
write('tomorrow/index.html',f'مباريات الغد {tmr}: الجدول والقنوات الناقلة',f'جدول مباريات الغد {tmr} بتوقيت غرينتش (GMT) في الدوريات الكبرى والبطولة الاحترافية المغربية، مع القناة الرسمية الناقلة لكل مباراة.',twbody,twld,on='tomorrow',kw=['مباريات الغد','جدول مباريات الغد','مواعيد مباريات الغد','القنوات الناقلة'])
# yesterday page (results of the previous day)
yst=(datetime.strptime(today,'%Y-%m-%d')-_td2(days=1)).strftime('%Y-%m-%d')
yv=[m for m in ms if m['localDay']==yst]
yv.sort(key=lambda x:x['date'])
yvbody=f"<h1>نتائج مباريات أمس {yst}</h1><p class='m'>نتائج ومواعيد مباريات أمس بتوقيت غرينتش (GMT) في الدوريات الكبرى والبطولات العربية. لمباريات اليوم راجع <a href='{BASE}/'>الصفحة الرئيسية</a>، ولمباريات الغد <a href='{BASE}/tomorrow/'>مباريات الغد</a>.</p>"
if yv:
    _lg=len({x['league'] for x in yv});_done=[x for x in yv if x['state']=='post']
    yvbody+=f"<p>أُقيمت أمس <b>{len(_done) or len(yv)} مباراة</b> في <b>{_lg} بطولة</b> ضمن ما نغطيه. الجدول أسفله يعرض النتيجة النهائية لكل مباراة مع وقت انطلاقها بتوقيت غرينتش ورابط صفحتها لتفاصيل أكثر.</p>"
    _big=sorted(_done,key=lambda x:abs(int(x['homeScore'] or 0)-int(x['awayScore'] or 0)),reverse=True)[:3]
    if _big:yvbody+="<h2>أكبر فروق الأمس</h2><ul>"+''.join(f"<li><a href='{BASE}/match/{x['id']}/'>{e(x['homeAr'])} {x['homeScore']} - {x['awayScore']} {e(x['awayAr'])}</a> — {e(x['leagueAr'])}</li>" for x in _big)+"</ul>"
    yvbody+="<p class='m'>النتائج تُجمع من مزود بيانات مرخص وقد تتأخر أو تُصحح لاحقا. إذا لاحظت نتيجة خاطئة راسلنا من <a href='"+BASE+"/contact.html'>صفحة الاتصال</a> وسنصححها.</p>"
    yvbody+=''.join(row(x) for x in yv)
else:yvbody+="<p class='m'>لا توجد مباريات مسجلة أمس في البطولات التي نغطيها حاليا.</p>"
yvld=''.join(f'<script type="application/ld+json">{json.dumps(x,ensure_ascii=False)}</script>' for x in [x for x in (ev(x) for x in yv[:20]) if x]+[{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'الرئيسية','item':BASE+'/'},{'@type':'ListItem','position':2,'name':'نتائج أمس','item':BASE+'/yesterday/'}]}])
write('yesterday/index.html',f'نتائج مباريات أمس {yst}: النتائج والملخص',f'نتائج مباريات أمس {yst} بتوقيت غرينتش (GMT) في الدوريات الكبرى والبطولة الاحترافية المغربية والعربية، مع رابط تفاصيل كل مباراة.',yvbody,yvld,on='yesterday',kw=['نتائج أمس','نتائج مباريات أمس','مباريات الأمس','نتائج المباريات'])
# sitemap, robots
import glob as _g
NEWS=sorted(os.path.basename(x) for x in _g.glob('news-*.html'))
static=['','live/','tomorrow/','yesterday/','about.html','contact.html','privacy.html','terms.html','articles.html','legal-watch-morocco.html','how-to-read-standings.html','champions-league-format.html','botola-guide.html']+NEWS
SFILE={'':'index.html','live/':'live/index.html','tomorrow/':'tomorrow/index.html','yesterday/':'yesterday/index.html'}
for s in static:
    if s not in SFILE and s.endswith('.html'):SFILE[s]=s
for s in SFILE:
    FMAP.setdefault(BASE+'/'+s,SFILE[s])
allu=[BASE+'/'+s for s in static]+urls+[BASE+'/'+k for k in NL]
allu=list(dict.fromkeys(allu))
now=datetime.now(timezone.utc).strftime('%Y-%m-%d')
# real per-page lastmod: keep the day a page's content actually changed (lastmod.json tracks content hashes)
import hashlib
try:LM=json.load(open('lastmod.json',encoding='utf-8'))
except Exception:LM={}
def _ph(p):
    try:return hashlib.sha1(open(p,'rb').read()).hexdigest()
    except Exception:return ''
NLM={};SMAP={}
for u in allu:
    p=FMAP.get(u);h=_ph(p) if p else ''
    prev=LM.get(u) if isinstance(LM.get(u),dict) else {}
    if h and prev.get('h')==h and prev.get('d'):d0=prev['d']
    elif not h and prev.get('d'):d0=prev['d']
    else:d0=now
    NLM[u]={'d':d0,'h':h or prev.get('h','')};SMAP[u]=d0
json.dump(NLM,open('lastmod.json','w',encoding='utf-8'),ensure_ascii=False)
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc><lastmod>{SMAP[u]}</lastmod></url>' for u in allu)+'</urlset>')
open('robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/news-sitemap.xml\n')
