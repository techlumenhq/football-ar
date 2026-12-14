# Daily "matches today" article generator for Live Koora.
# Runs in the refresh bot; creates news/<date>/matches-today/ once per day
# (after 07:00 Africa/Casablanca) from the site's own data.json, and adds the
# matching news/list.json entry. Idempotent, never fails the build.
import json, os, html
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import theme

BASE = 'https://livekooraofficial.com'
GATAG = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5666061164447231" crossorigin="anonymous"></script><script async src="https://www.googletagmanager.com/gtag/js?id=G-DTBRQ130KP"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("consent","default",{analytics_storage:"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",region:["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"]});gtag("js",new Date());gtag("config","G-DTBRQ130KP")</script>'
AD_UNIT = '<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-5666061164447231" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({})</script>'

SLUG = {'PL':'premier-league','PD':'la-liga','FL1':'ligue-1','BL1':'bundesliga','SA':'serie-a','CL':'champions-league','SPL':'saudi-pro-league','EGY':'egyptian-league','UAE':'uae-pro-league','MAR':'botola-pro','CAFCL':'caf-champions-league','CAFCC':'caf-confederation-cup','EL':'europa-league','CHA':'championship','SCO':'scottish-premiership','GRE':'greek-super-league','ERE':'eredivisie','BEL':'belgian-pro-league','POR':'primeira-liga','ECL':'europa-conference-league'}
PRIORITY = ['MAR','CL','PL','PD','SA','BL1','FL1','EL','ECL','SPL','EGY','UAE','CAFCL','CAFCC','POR','ERE','BEL','CHA','SCO','GRE']
WEEKDAYS = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','غشت','شتنبر','أكتوبر','نونبر','دجنبر']
# Verified Wikimedia Commons stadium photos (author/license/page recorded, HTTP 200 checked)
PHOTOS = [
    {'img':'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0d/Stade_de_marrakech.jpg/1280px-Stade_de_marrakech.jpg',
     'thumb':'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0d/Stade_de_marrakech.jpg/960px-Stade_de_marrakech.jpg',
     'author':'Nilgro','license':'CC BY 3.0','page':'https://commons.wikimedia.org/wiki/File:Stade_de_marrakech.jpg','alt':'ملعب مراكش'},
    {'img':'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fa/2015_UEFA_Europa_League_Final.jpg/1280px-2015_UEFA_Europa_League_Final.jpg',
     'thumb':'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fa/2015_UEFA_Europa_League_Final.jpg/960px-2015_UEFA_Europa_League_Final.jpg',
     'author':'Oleschyk','license':'CC BY-SA 4.0','page':'https://commons.wikimedia.org/wiki/File:2015_UEFA_Europa_League_Final.jpg','alt':'ملعب مباراة أوروبية'},
    {'img':'https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d2/London_Wembley.jpg/1280px-London_Wembley.jpg',
     'thumb':'https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d2/London_Wembley.jpg/960px-London_Wembley.jpg',
     'author':'Arne Müseler','license':'CC BY-SA 3.0 de','page':'https://commons.wikimedia.org/wiki/File:London_Wembley.jpg','alt':'ملعب ويمبلي بلندن'},
]
e = html.escape

def main():
    now = datetime.now(ZoneInfo('Africa/Casablanca'))
    if now.hour < 7:
        print('today article: too early', now.isoformat()); return
    date = now.strftime('%Y-%m-%d')
    key = f'news/{date}/matches-today/'
    path = key + 'index.html'
    if os.path.exists(path):
        print('today article: exists'); return
    data = json.load(open('data.json', encoding='utf-8'))
    ms = []
    for m in data.get('matches', []):
        try:
            dt = datetime.fromisoformat(str(m['date']).replace('Z', '+00:00'))
        except Exception:
            continue
        if dt.astimezone(ZoneInfo('Africa/Casablanca')).strftime('%Y-%m-%d') == date:
            ms.append((dt, m))
    if not ms:
        print('today article: no matches'); return
    ms.sort(key=lambda x: x[0])
    by_league = {}
    for dt, m in ms:
        by_league.setdefault(m.get('league') or '?', []).append((dt, m))
    leagues = sorted(by_league, key=lambda l: PRIORITY.index(l) if l in PRIORITY else 99)

    # featured fixtures for the title: distinct priority leagues, big clubs first
    BIG = ['الرجاء','الوداد','الجيش الملكي','نهضة بركان','مانشستر سيتي','مانشستر يونايتد','ليفربول','أرسنال','تشيلسي','برشلونة','ريال مدريد','أتلتيكو','بايرن','باريس سان جيرمان','يوفنتوس','إنتر','ميلان','النصر','الهلال','الاتحاد','الأهلي','الزمالك']
    def big_score(m):
        names = f"{m.get('homeAr') or ''} {m.get('awayAr') or ''}"
        return sum(1 for b in BIG if b in names)
    featured = []
    for lg in leagues:
        if len(featured) >= 3: break
        dt, m = max(by_league[lg], key=lambda x: big_score(x[1]))
        featured.append(f"{m.get('homeAr') or m.get('home')} × {m.get('awayAr') or m.get('away')}")
    weekday = WEEKDAYS[now.weekday()]
    datestr = f"{weekday} {now.day} {MONTHS[now.month-1]} {now.year}"
    title = f"مباريات اليوم {datestr}: " + '، '.join(featured)
    desc = (f"جدول مباريات اليوم {datestr} بتوقيت المغرب والسعودية ومصر مع القنوات الناقلة: "
            + '، '.join(featured) + f". {len(ms)} مباراة في {len(leagues)} بطولة، والنتائج المباشرة لحظة بلحظة على لايف كورة.")
    photo = {'img': BASE + '/assets/leagues/matches-today.png',
             'thumb': BASE + '/assets/leagues/matches-today-bg.png?v=28',
             'author': 'لايف كورة', 'license': '© لايف كورة', 'page': BASE + '/',
             'alt': 'مباريات اليوم'}
    url = f"{BASE}/{key}"
    iso = now.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00')

    def times(dt):
        ma = dt.astimezone(ZoneInfo('Africa/Casablanca')).strftime('%H:%M')
        sa = dt.astimezone(ZoneInfo('Asia/Riyadh')).strftime('%H:%M')
        eg = dt.astimezone(ZoneInfo('Africa/Cairo')).strftime('%H:%M')
        return ma, sa, eg

    sections = []
    for lg in leagues:
        items = by_league[lg]
        lname = items[0][1].get('leagueAr') or lg
        slug = SLUG.get(lg)
        head = f"<a href='{BASE}/league/{slug}/'>{e(lname)}</a>" if slug else e(lname)
        rows = []
        for dt, m in items:
            ma, sa, eg = times(dt)
            home = e(m.get('homeAr') or m.get('home') or '')
            away = e(m.get('awayAr') or m.get('away') or '')
            mid = m.get('id')
            name = f"<a href='{BASE}/match/{mid}/'>{home} × {away}</a>" if mid else f"{home} × {away}"
            state = m.get('state')
            extra = ''
            if state == 'fin' and m.get('homeScore') is not None:
                extra = f" — انتهت {m.get('homeScore')}-{m.get('awayScore')}"
            elif state == 'in':
                extra = ' — جارية الآن'
            tv = f" · القناة: {e(str(m['tv']))}" if m.get('tv') else ''
            rows.append(f"<p><strong>{ma}</strong> بتوقيت المغرب ({sa} السعودية · {eg} مصر) — {name}{extra}{tv}</p>")
        sections.append(f"<h2>{head}</h2>" + ''.join(rows))

    lead = (f"تتواصل الإثارة الكروية اليوم {datestr} بـ{len(ms)} مباراة في {len(leagues)} بطولة، "
            f"في مقدمتها {featured[0]}" + (f" و{featured[1]}" if len(featured) > 1 else '') +
            ". إليكم جدول مباريات اليوم كاملاً بتوقيت المغرب، ومعه توقيت السعودية ومصر والقنوات الناقلة، "
            "على أن تجدوا النتائج المباشرة والدقيقة الحقيقية في الصفحة الرئيسية لحظة بلحظة.")
    body = (
        f"<nav class='m'><a href='{BASE}/'>الرئيسية</a> › <a href='{BASE}/news/'>الأخبار</a> › مباريات اليوم</nav>"
        f"<p><span class='tag'>مباريات اليوم</span></p>"
        f"<h1>{e(title)}</h1>"
        f"<p class='m'>مباريات اليوم · <time datetime='{date}'>{datestr} · {now.strftime('%H:%M')}</time> · لايف كورة</p>"
        f"<p><strong>{e(lead)}</strong></p>"
        f"<figure class='hero'><img class='artimg' src='{photo['img']}' alt='{e(photo['alt'])}' width='800'>"
        f"<figcaption>صورة: {e(photo['author'])}</figcaption></figure>"
        + ''.join(sections)
        + f"<h2>أين تشاهد مباريات اليوم؟</h2><p>القنوات المذكورة بجانب كل مباراة هي الناقل الرسمي المعلن. "
          f"للمتابعة المباشرة بالنتيجة والدقيقة، ادخلوا <a href='{BASE}/'>الصفحة الرئيسية</a> أو "
          f"<a href='{BASE}/live/'>صفحة المباريات الجارية</a>، وللترتيب الكامل زوروا "
          f"<a href='{BASE}/standings/'>جدول الترتيب</a>.</p>"
        + AD_UNIT
    )
    ld = json.dumps({
        '@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': title,
        'description': desc, 'datePublished': iso, 'dateModified': iso,
        'image': [photo['img']], 'inLanguage': 'ar',
        'author': {'@type': 'Organization', 'name': 'لايف كورة'},
        'publisher': {'@type': 'Organization', 'name': 'لايف كورة'},
        'mainEntityOfPage': url,
    }, ensure_ascii=False)
    page = (
        f"<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\">{GATAG}"
        f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        f"<title>{e(title)} | لايف كورة</title>"
        f"<meta name=\"description\" content=\"{e(desc)}\">"
        f"<link rel=\"canonical\" href=\"{url}\">"
        f"<meta property=\"og:type\" content=\"article\"><meta property=\"og:locale\" content=\"ar_MA\">"
        f"<meta property=\"og:site_name\" content=\"لايف كورة\">"
        f"<meta property=\"og:title\" content=\"{e(title)}\">"
        f"<meta property=\"og:description\" content=\"{e(desc)}\">"
        f"<meta property=\"og:url\" content=\"{url}\">"
        f"<meta property=\"og:image\" content=\"{photo['img']}\">"
        f"<meta name=\"twitter:card\" content=\"summary_large_image\">"
        f"<script type=\"application/ld+json\">{ld}</script>"
        f"{theme.CSS}</head><body>{theme.header('news')}<main>{body}</main>{theme.FOOT}</body></html>"
    )
    os.makedirs(key, exist_ok=True)
    open(path, 'w', encoding='utf-8').write(page)

    # list.json entry (only if absent)
    try:
        lst = json.load(open('news/list.json', encoding='utf-8'))
    except Exception:
        lst = {}
    if key not in lst:
        ords = [v.get('ord') or 0 for v in lst.values() if v.get('date') == date]
        lst[key] = {
            'title': title, 'desc': desc, 'date': date, 'kind': 'daily', 'img': '',
            'photo': photo['img'],
            'photod': {'thumb': photo['thumb'], 'author': photo['author'],
                       'license': photo['license'], 'page': photo['page']},
            'kw': 'مباريات اليوم، مباريات اليوم بتوقيت المغرب، جدول مباريات اليوم، نتائج مباشرة، القنوات الناقلة',
            'alt': photo['alt'], 'cat': 'مباريات اليوم', 'time': now.strftime('%H:%M'),
            'rumor': False, 'ord': (max(ords) + 1 if ords else 5),
        }
        json.dump(lst, open('news/list.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('today article created:', key, len(ms), 'matches', len(leagues), 'leagues')

if __name__ == '__main__':
    try:
        main()
    except Exception as ex:
        print('today article skipped:', ex)
