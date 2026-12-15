# Builds hand-written editorial match pages (previews and reports) from editorial_articles.json.
# Every page built here is listed in news/editorial.json, the only pages that carry ad units.
import json,os,html,re
import theme
BASE='https://livekooraofficial.com'
e=lambda s: html.escape(str(s),quote=True)
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليوز','غشت','شتنبر','أكتوبر','نونبر','دجنبر']
def dn(day):
    d=__import__('datetime').datetime.strptime(day,'%Y-%m-%d')
    return f"{WD[d.weekday()]} {d.day} {MO[d.month-1]} {d.year}"
try:MS={m['id']:m for m in json.load(open('data.json',encoding='utf-8'))['matches']}
except Exception:MS={}
try:S=json.load(open('standings.json',encoding='utf-8'))
except Exception:S={}
def _row(team):
    for c,v in S.items():
        for r in v.get('table',[]):
            if r['team']==team:return r
    return None
def guard(a,m,body):
    """Build fails if a points or goals figure in the body is not the one in the table file."""
    if not m:return
    rh,ra=_row(m['home']),_row(m['away'])
    pts=set();goals=set()
    for r in (rh,ra):
        if r:pts.add(int(r['pts']));goals.add(int(r['gf']));goals.add(int(r['ga']))
    srcnames={n for n,_ in a.get('sources',[])}
    for dn_ in a.get('declared_numbers',[]):
        if dn_.get('source') not in srcnames:
            raise SystemExit(f"GUARD FAIL {a['slug']}: declared figure {dn_.get('value')} names source {dn_.get('source')!r} which is not in the article's sources")
        if not dn_.get('date'):
            raise SystemExit(f"GUARD FAIL {a['slug']}: declared figure {dn_.get('value')} has no date")
        pts.add(int(dn_['value']))
        print(f"DECLARED {a['slug']} value={dn_['value']} source={dn_['source']} date={dn_['date']}")
    txt=re.sub(r'<[^>]+>',' ',body)
    bad=[]
    for n in re.findall(r'(?<![\d.])(\d{1,3})\s*(?:نقطة|نقاط)',txt):
        if int(n) not in pts:bad.append((n,'نقطة',sorted(pts)))
    for n in re.findall(r'(?<![\d.])(\d{1,3})\s*(?:هدفا|هدف|أهداف)',txt):
        if goals and int(n) not in goals and int(n) not in pts:bad.append((n,'هدف',sorted(goals)))
    if bad:
        raise SystemExit(f"GUARD FAIL {a['slug']}: {bad}")
try:NL=json.load(open('news/list.json',encoding='utf-8'))
except Exception:NL={}
try:EDS=set(json.load(open('news/editorial.json',encoding='utf-8')))
except Exception:EDS=set()
ADUNIT='<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-5666061164447231" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({})</script>'
ADCss='<style>ins.adsbygoogle[data-ad-status="unfilled"]{display:none!important}ins.adsbygoogle{min-height:0}</style>'
FOOT_ART=theme.FOOT.replace('<script src="/assets/lk-pwa.js?v=36" defer></script>','')
ARTS=json.load(open('editorial_articles.json',encoding='utf-8'))
KIND={'match-preview':'معاينة مباراة','match-report':'تقرير مباراة'}
for a in ARTS:
    slug=a['slug'];d=a['date'];kind=a['kind']
    m=MS.get(str(a.get('match_id') or ''))
    crest=''
    if m:
        crest=(f"<div class='mhero' style='margin:10px 0 16px'><div class='side'><img src='{e(m.get('homeLogo') or '')}' alt='' width='46' height='46' loading='lazy'><div>{e(m['homeAr'])}</div></div>"
               f"<div class='mid'><div class='m'>{e(m['leagueAr'])}</div><div class='m'>{e(m['localTime'])} GMT</div></div>"
               f"<div class='side'><img src='{e(m.get('awayLogo') or '')}' alt='' width='46' height='46' loading='lazy'><div>{e(m['awayAr'])}</div></div></div>")
    if a.get('sources'):
        _sl=''.join(f"<li><a href='{u}' rel='noopener' target='_blank'>{e(n)}</a></li>" for n,u in a['sources'])
        srcblock=(f"<h2>المصادر</h2><ul>{_sl}</ul><p class='m'>كل ما ورد في هذا النص من أحداث وأسماء وأرقام مأخوذ من هذه المصادر التي قرأناها، ولم نضف تفصيلا غير مذكور فيها. "
                   f"أرقام الجدول من مزود البيانات الذي نعتمده (Football-Data.org)، والمواعيد بتوقيت غرينتش.</p>")
    else:
        srcblock=("<h2>المصادر والأرقام</h2><p class='m'>أرقام الترتيب والنتائج من مزودي البيانات الذين نعتمدهم (Football-Data.org وTheSportsDB). "
                  "هذه معاينة تحريرية لا تنبؤ، والقرار النهائي داخل الملعب.</p>")
    mlink=(f"<p><a href='{BASE}/match/{m['id']}/'>صفحة المباراة: التوقيت في خمس مناطق زمنية والقناة الناقلة والمواجهات السابقة</a></p>" if m else '')
    ld={'@context':'https://schema.org','@type':'NewsArticle','headline':a['title'],'description':a['desc'],'inLanguage':'ar',
        'datePublished':d+'T06:00:00+00:00','dateModified':d+'T06:00:00+00:00',
        'author':{'@type':'Organization','name':'لايف كورة','url':BASE+'/'},
        'publisher':{'@type':'Organization','name':'لايف كورة','url':BASE+'/'},
        'mainEntityOfPage':{'@type':'WebPage','@id':f'{BASE}/news/{slug}/'}}
    if m and m.get('homeLogo'):ld['image']=[m['homeLogo']]
    page=(f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>{e(a["title"])} | لايف كورة</title><meta name="description" content="{e(a["desc"])}">'
      f'<link rel="canonical" href="{BASE}/news/{slug}/"><meta property="og:type" content="article"><meta property="og:locale" content="ar_MA">'
      f'<meta property="og:site_name" content="لايف كورة"><meta property="og:title" content="{e(a["title"])}"><meta property="og:description" content="{e(a["desc"])}">'
      f'<meta property="og:url" content="{BASE}/news/{slug}/"><meta property="article:published_time" content="{d}T06:00:00+00:00">'
      f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>{theme.CSS}{ADCss}</head><body>{theme.header("news")}<main>'
      f'<nav class="m" aria-label="مسار التصفح"><a href="{BASE}/">الرئيسية</a> › <a href="{BASE}/news/">الأخبار</a> › {KIND.get(kind,"مقال")}</nav>'
      f'<h1>{e(a["title"])}</h1>'
      f'<div class="ameta"><span class="tag">{KIND.get(kind,"مقال")}</span><time datetime="{d}">{e(dn(d))}</time><span>· بقلم تحرير لايف كورة</span></div>'
      f'{crest}<p class="lead"><strong>{a["lead"]}</strong></p>{a["body"]}{mlink}'
      f'<div class="adslot">{ADUNIT}</div>'
      f'{srcblock}'
      f'<p class="m"><a href="{BASE}/news/">كل الأخبار والمعاينات</a> · <a href="{BASE}/">جدول مباريات اليوم</a></p></main>{FOOT_ART}</body></html>')
    guard(a,m,a['body'])
    os.makedirs(f'news/{slug}',exist_ok=True)
    open(f'news/{slug}/index.html','w',encoding='utf-8').write(page)
    NL['news/'+slug]={'title':a['title'],'desc':a['desc'],'date':d,'kind':kind,'img':'','photo':'',
                      'kw':a.get('kw',[]),'alt':(f"{m['homeAr']} {m['awayAr']}" if m else '')}
    EDS.add(slug)
json.dump(NL,open('news/list.json','w',encoding='utf-8'),ensure_ascii=False)
EDS={x for x in EDS if os.path.isdir('news/'+x)}
json.dump(sorted(EDS),open('news/editorial.json','w',encoding='utf-8'),ensure_ascii=False)
print('built',len(ARTS),'editorial pages; ad-bearing slugs:',len(EDS))
