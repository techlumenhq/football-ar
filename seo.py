import zoneinfo
try:
    import tzdata
    zoneinfo.reset_tzpath(to=[])
except Exception:pass
# Generates league/team/match pages, sitemap.xml, robots.txt, and pre-renders index (run after localize.py).
import json,os,re,html
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
BASE='https://techlumenhq.github.io/football-ar'
Z=ZoneInfo('UTC')
CN={'ma':('المغرب','Africa/Casablanca'),'sa':('السعودية','Asia/Riyadh'),'eg':('مصر','Africa/Cairo'),'dz':('الجزائر','Africa/Algiers'),'ae':('الإمارات','Asia/Dubai')}
D=json.load(open('data.json',encoding='utf-8'));ms=D['matches']
SLUG={'PL':'premier-league','PD':'la-liga','FL1':'ligue-1','BL1':'bundesliga','SA':'serie-a','CL':'champions-league'}
e=html.escape
def slug(t):return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-') or 'team'
CSS='<style>:root{--bg:#0e1511;--card:#17211a;--line:#26352b;--g:#2ecc71;--t:#eef5f0;--m:#93a79a}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font-family:"Segoe UI",Tahoma,Arial,sans-serif;line-height:1.8}nav{display:flex;flex-wrap:wrap;gap:6px 16px;padding:12px 16px;max-width:760px;margin:auto;border-bottom:1px solid var(--line)}nav a{color:var(--m);text-decoration:none;font-size:14px}main{max-width:760px;margin:auto;padding:16px}h1{font-size:24px}h2{color:var(--g);font-size:18px}a{color:var(--g)}.row{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;display:flex;justify-content:space-between;gap:8px}.m{color:var(--m);font-size:13px}footer{max-width:760px;margin:auto;padding:16px;color:var(--m);font-size:12px;border-top:1px solid var(--line)}</style>'
urls=[]
def write(path,title,desc,body,ld=None):
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True)
    u=BASE+'/'+path.replace('index.html','')
    urls.append(u)
    j=f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>' if ld else ''
    open(path,'w',encoding='utf-8').write(f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | لايف كورة</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{u}"><meta property="og:type" content="website"><meta property="og:locale" content="ar_MA"><meta property="og:site_name" content="لايف كورة"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}">{j}{CSS}</head><body><nav><a href="{BASE}/">المباريات</a><a href="{BASE}/articles.html">مقالات</a><a href="{BASE}/about.html">من نحن</a><a href="{BASE}/contact.html">اتصل بنا</a></nav><main>{body}</main><footer>كل الأوقات بتوقيت غرينتش (GMT). النتائج قد تتأخر بضع دقائق. أماكن المشاهدة هي القنوات الرسمية فقط. Football data provided by the Football-Data.org API.</footer></body></html>')
def lt(m):return datetime.fromisoformat(m['date'].replace('Z','+00:00')).astimezone(Z)
def sc(m):return '-' if m['state']=='pre' else f"{m['homeScore']} - {m['awayScore']}"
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
# match pages
for m in ms:
    t=lt(m);tv=m.get('tv') or 'غير مؤكد'
    ti=f"{m['homeAr']} ضد {m['awayAr']}"
    d=f"موعد مباراة {ti} في {m['leagueAr']} يوم {t:%Y-%m-%d} الساعة {t:%H:%M} بتوقيت غرينتش (GMT)، والقناة الرسمية الناقلة: {tv}."
    body=f"<h1>{e(ti)}</h1><p>{e(m['leagueAr'])} · {t:%Y-%m-%d} · {t:%H:%M} GMT</p><p>{' · '.join(c[0]+' '+t.astimezone(ZoneInfo(c[1])).strftime('%H:%M') for c in CN.values())}</p><h2>النتيجة</h2><p style='font-size:28px;direction:ltr'>{e(m['homeAr'])} {sc(m)} {e(m['awayAr'])}</p><h2>أين تشاهد</h2><p>{e(tv)} (القناة الرسمية حسب الإعلانات المنشورة، تأكد من مزودك).</p><p><a href='{BASE}/league/{SLUG.get(m['league'],slug(m['league']))}/'>{e(m['leagueAr'])}</a> · <a href='{BASE}/team/{slug(m['home'])}/'>{e(m['homeAr'])}</a> · <a href='{BASE}/team/{slug(m['away'])}/'>{e(m['awayAr'])}</a></p>"+extra(m)
    write(f"match/{m['id']}/index.html",f"{ti} | {t:%Y-%m-%d}",d,body,ev(m))
# league pages
leagues={}
for m in ms:leagues.setdefault(m['league'],[]).append(m)
for c,L in leagues.items():
    n=L[0]['leagueAr'];L.sort(key=lambda x:x['date'])
    write(f"league/{SLUG.get(c,slug(c))}/index.html",f"{n}: جدول المباريات والنتائج",f"مواعيد ونتائج مباريات {n} بتوقيت غرينتش (GMT)، مع القناة الرسمية الناقلة.",f"<h1>{e(n)}</h1><p class='m'>القناة الناقلة: {e(L[0].get('tv') or 'غير مؤكد')}</p>"+''.join(row(x) for x in L))
# team pages
teams={}
for m in ms:
    teams.setdefault(m['home'],(m['homeAr'],[]))[1].append(m);teams.setdefault(m['away'],(m['awayAr'],[]))[1].append(m)
for en,(ar,L) in teams.items():
    L.sort(key=lambda x:x['date'])
    write(f"team/{slug(en)}/index.html",f"مباريات {ar}: المواعيد والنتائج",f"مواعيد ونتائج مباريات {ar} القادمة والأخيرة بتوقيت غرينتش (GMT) وأين تشاهدها.",f"<h1>{e(ar)}</h1>"+''.join(row(x) for x in L))
# index prerender
today=D['today'];tm=[m for m in ms if m['localDay']==today] or ms[:20]
tm.sort(key=lambda x:x['date'])
ssr=''.join(f'<div class="m"><div class="time">{m["localTime"] if m["state"]=="pre" else "انتهت" if m["state"]=="post" else "مباشر"}</div><div class="team"><span>{e(m["homeAr"])}</span></div><div class="score">{sc(m)}</div><div class="team"><span>{e(m["awayAr"])}</span></div><div class="tv">أين تشاهد: <b>{e(m.get("tv") or "غير مؤكد، تحقق من مزودك")}</b></div></div>' for m in tm)
ld=''.join(f'<script type="application/ld+json">{json.dumps(ev(m),ensure_ascii=False)}</script>' for m in tm[:20])
links=' · '.join(f'<a href="league/{SLUG.get(c,slug(c))}/">{e(L[0]["leagueAr"])}</a>' for c,L in leagues.items())+'<br>'
h=open('index.html',encoding='utf-8').read()
for k,v in (('SSR',ssr),('LD',ld),('LINKS',links)):
    h=re.sub(f'<!--{k}-->.*?<!--/{k}-->',lambda _:f'<!--{k}-->{v}<!--/{k}-->',h,flags=re.S)
open('index.html','w',encoding='utf-8').write(h)
# sitemap, robots
static=['','about.html','contact.html','privacy.html','terms.html','articles.html','legal-watch-morocco.html','how-to-read-standings.html','champions-league-format.html','botola-guide.html']
allu=[BASE+'/'+s for s in static]+urls
now=datetime.now(timezone.utc).strftime('%Y-%m-%d')
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc><lastmod>{now}</lastmod></url>' for u in allu)+'</urlset>')
open('robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
