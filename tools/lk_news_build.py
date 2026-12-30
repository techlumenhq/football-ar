#!/usr/bin/env python3
# Build daily news story pages for Livekoora from a spec JSON.
# usage: lk_news_build.py <repo_dir> <spec.json>
import json, os, sys, html
sys.path.insert(0, sys.argv[1])
import theme
BASE = theme.BASE
e = html.escape

repo, specp = sys.argv[1], sys.argv[2]
spec = json.load(open(specp, encoding='utf-8'))
date, date_ar = spec['date'], spec['date_ar']

listp = os.path.join(repo, 'news/list.json')
NL = json.load(open(listp, encoding='utf-8'))
GATAG = ''

for st in spec['stories']:
    slug = st['slug']
    # Long-form daily edition takes over the day's own URL (news/<date>/) so every
    # link already sent keeps working. The spec sets 'path' explicitly for that.
    path = st.get("path") or f"news/{date}/{slug}/"
    url = BASE + '/' + path
    title = st['title']
    if st.get('rumor') and not title.startswith(('تقارير', 'يُقال', 'إشاعة')):
        title = 'تقارير: ' + title
    ph = st['photo']
    desc = st['desc']
    cat = st.get('cat', 'أخبار')
    tm = st.get('time', '')
    kws = st.get('kw', [])
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": title,
          "description": desc, "inLanguage": "ar",
          "datePublished": f"{date}T{tm}:00+00:00" if tm else date + "T00:00:00+00:00",
          "image": [ph['thumb']],
          "author": {"@type": "Organization", "name": "لايف كورة", "url": BASE + "/"},
          "publisher": {"@type": "Organization", "name": "لايف كورة", "url": BASE + "/"},
          "mainEntityOfPage": {"@type": "WebPage", "@id": url}}
    kwmeta = f'<meta name="keywords" content="{e(", ".join(kws))}">' if kws else ''
    head = (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">{GATAG}'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)} | لايف كورة</title><meta name="description" content="{e(desc)}">{kwmeta}'
            f'<link rel="canonical" href="{url}"><meta property="og:type" content="article">'
            f'<meta property="og:locale" content="ar_MA"><meta property="og:site_name" content="لايف كورة">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{e(ph["thumb"])}">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{theme.CSS}</head>'
            f'<body>{theme.header("news")}<main>')
    fig = (f"<figure class='hero'><img src='{e(ph['thumb'])}' alt='{e(st.get('alt') or title)}'>"
           f"<figcaption>{e(ph.get('caption',''))} صورة: {e(ph['author'])} · الترخيص {e(ph['license'])} · "
           f"<a href='{e(ph['page'])}' rel='noopener nofollow' target='_blank'>Wikimedia Commons</a></figcaption></figure>")
    rel = []
    _cand = [(rk, rv) for rk, rv in NL.items() if rk != path and rv.get('kind') != 'topic']
    _cand.sort(key=lambda kv: (kv[1].get('date', ''), kv[0]), reverse=True)
    _cand.sort(key=lambda kv: kv[0].startswith('news/preview-'))  # stories before the auto daily guides
    rel = _cand[:3]
    relhtml = ''
    if rel:
        relhtml = ("<h2>اقرأ أيضا</h2><ul class='m'>" +
                   ''.join(f"<li><a href='{BASE}/{rk}'>{e(rv['title'])}</a></li>" for rk, rv in rel) +
                   "</ul>")
    srclis = ''.join(f"<li><a href='{e(u)}' rel='noopener nofollow' target='_blank'>{e(lbl)} ↗</a></li>"
                     for lbl, u in st['sources'])
    rumor_pill = " <span class='tag tag2'>تقارير غير مؤكدة</span>" if st.get('rumor') else ''
    main = (f"<nav class='m'><a href='{BASE}/'>الرئيسية</a> › <a href='{BASE}/news/'>الأخبار</a> › {e(cat)}</nav>"
            f"<p><span class='tag'>{e(cat)}</span>{rumor_pill}</p>"
            f"<h1>{e(title)}</h1>"
            f"<p class='m'>{e(cat)} · <time datetime='{date}'>{e(date_ar)} · {e(tm)} GMT</time> · لايف كورة</p>"
            f"<p><strong>{e(st['lede'])}</strong></p>{fig}<div data-longform=\"1\"></div>{st['body']}{relhtml}"
            f"<h2>المصادر</h2><ul class='m'>{srclis}</ul>"
            f"<p class='m'>النص من إعداد لايف كورة ولا ننسخ من المواقع الأخرى. الصورة مرخصة من Wikimedia Commons كما هو موضح أعلاه.</p>")
    out = head + main + f"</main>{theme.FOOT}</body></html>"
    fp = os.path.join(repo, path, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(out)
    NL[path] = {"title": title, "desc": desc, "date": date, "kind": "daily", "img": "",
                "photo": ph['thumb'],
                "photod": {"thumb": ph['thumb'], "author": ph['author'], "license": ph['license'], "page": ph['page']},
                "kw": kws, "alt": st.get('alt') or title, "cat": cat, "time": tm,
                "rumor": bool(st.get('rumor')), "ord": st.get('ord', 1)}
    print('wrote', path)

json.dump(NL, open(listp, 'w', encoding='utf-8'), ensure_ascii=False)
print('list.json updated:', len(NL), 'keys')
