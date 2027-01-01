#!/usr/bin/env python3
"""Daily Livekoora match-schedule post to Telegram (@livekooraofficial)."""
import json, sys, urllib.request, urllib.parse, datetime, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tzutil

CHANNEL = '@livekooraofficial'
TOKEN_FILE = os.environ.get('LK_TELEGRAM_TOKEN_FILE', '/home/sandbox/.vault/telegram-bot-livekoora-4048b9/password')
AR_DAYS = {0:'الاثنين',1:'الثلاثاء',2:'الأربعاء',3:'الخميس',4:'الجمعة',5:'السبت',6:'الأحد'}
AR_MONTHS = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'ماي',6:'يونيو',7:'يوليوز',8:'غشت',9:'شتنبر',10:'أكتوبر',11:'نونبر',12:'دجنبر'}

def fetch_data():
    url = 'https://livekooraofficial.com/data.json?cb=' + datetime.datetime.utcnow().strftime('%Y%m%d%H%M')
    req = urllib.request.Request(url, headers={'User-Agent':'livekoora-daily-post/1.0','Cache-Control':'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))

def morocco(m):
    """Morocco local time for a match, from its own UTC day and time.

    localTime on this feed is UTC, and Morocco is UTC+1 except inside the Ramadan
    window, so the two are NOT the same. The rule lives in tzutil, the same module
    the site prints from; this used to echo the feed and post every kickoff an
    hour early outside Ramadan."""
    try:
        t = datetime.datetime.fromisoformat(
            (m.get('localDay') or '') + 'T' + (m.get('localTime') or '00:00') + '+00:00')
    except ValueError:
        return m.get('localTime') or ''
    return tzutil.local(t, 'ma').strftime('%H:%M')

def build(data):
    today = data['today']
    blocks = []
    matches = data.get('matches') or []
    for day, label in ((today, None), ((datetime.date.fromisoformat(today)+datetime.timedelta(days=1)).isoformat(), 'غدا')):
        sel = [x for x in matches if x.get('localDay') == day]
        if not sel:
            continue
        groups = {}
        for x in sel:
            groups.setdefault(x.get('leagueAr') or x.get('league') or '', []).append(x)
        d = datetime.date.fromisoformat(day)
        head = f"⚽️ مباريات {label or 'اليوم'} — {AR_DAYS[d.weekday()]} {d.day} {AR_MONTHS[d.month]} {d.year}\n🕒 بتوقيت المغرب\n"
        parts = [head]
        for lg in sorted(groups, key=lambda k: min(morocco(x) for x in groups[k])):
            parts.append(f"\n🏆 {lg}")
            for x in sorted(groups[lg], key=lambda y: morocco(y)):
                line = f"{morocco(x)} · {x['homeAr']} × {x['awayAr']}"
                if x.get('tv'):
                    line += f" · {x['tv']}"
                parts.append(line)
        parts.append("\n📊 الترتيب والنتائج: livekooraofficial.com")
        blocks.append('\n'.join(parts))
    # Both days, not just the first one: returning inside the loop dropped
    # tomorrow's block whenever today also had matches.
    return '\n\n'.join(blocks) if blocks else None

def daily_piece(today):
    """The day's long editorial piece, when one exists. Since 28 Dec the edition is
    one 600-700 word page at news/<date>/, so the post points readers at it."""
    try:
        url = 'https://livekooraofficial.com/news/list.json?cb=' + datetime.datetime.utcnow().strftime('%Y%m%d%H%M')
        req = urllib.request.Request(url, headers={'User-Agent':'livekoora-daily-post/1.0','Cache-Control':'no-cache'})
        with urllib.request.urlopen(req, timeout=20) as r:
            lst = json.loads(r.read().decode('utf-8'))
    except Exception:
        return None
    e = lst.get(f'news/{today}/') or {}
    title = (e.get('title') or '').strip()
    if not title:
        return None
    return title, f'https://livekooraofficial.com/news/{today}/'


def send(text):
    token = open(TOKEN_FILE).read().strip()
    payload = urllib.parse.urlencode({'chat_id':CHANNEL,'text':text,'disable_web_page_preview':'true'}).encode()
    req = urllib.request.Request(f'https://api.telegram.org/bot{token}/sendMessage', data=payload)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return True, r.read().decode('utf-8')[:200]
    except urllib.error.HTTPError as e:
        return False, f'HTTP {e.code}: {e.read().decode("utf-8")[:300]}'
    except Exception as e:
        return False, repr(e)

if __name__ == '__main__':
    data = fetch_data()
    msg = build(data)
    if msg:
        piece = daily_piece(data['today'])
        if piece:
            msg += f"\n\n\U0001F4D6 {piece[0]}\n{piece[1]}"
    if not msg:
        print('no matches today or tomorrow; skipped'); sys.exit(0)
    print('--- message ---'); print(msg); print('--- end ---')
    if '--send' in sys.argv:
        ok, info = send(msg)
        print('sent' if ok else 'FAILED', info[:200])
        sys.exit(0 if ok else 1)
