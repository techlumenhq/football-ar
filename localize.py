# adds GMT day/time plus other countries' local times (zoneinfo)
import zoneinfo
try:
    import tzdata
    zoneinfo.reset_tzpath(to=[])
except Exception:pass
import json;from zoneinfo import ZoneInfo;from datetime import datetime,timezone
U=timezone.utc
C={'ma':'Africa/Casablanca','sa':'Asia/Riyadh','eg':'Africa/Cairo','dz':'Africa/Algiers','ae':'Asia/Dubai'}
d=json.load(open('data.json'))
for m in d['matches']:
    t=datetime.fromisoformat(m['date'].replace('Z','+00:00')).astimezone(U)
    m['localDay']=t.strftime('%Y-%m-%d');m['localTime']=t.strftime('%H:%M')
    m['tzs']={k:t.astimezone(ZoneInfo(z)).strftime('%H:%M')+('' if t.astimezone(ZoneInfo(z)).date()==t.date() else '+1' if t.astimezone(ZoneInfo(z)).date()>t.date() else '-1') for k,z in C.items()}
d['today']=datetime.now(U).strftime('%Y-%m-%d')
a=json.load(open('ar.json'))
for m in d['matches']:
    m['homeAr']=a.get(m['home'],m.get('homeAr') or m['home']);m['awayAr']=a.get(m['away'],m.get('awayAr') or m['away'])
# de-duplicate: two refresh runs can append the same fixture twice (same id, or same league/day/teams)
_seen=set();_uniq=[]
for m in d['matches']:
    _k1=('id',m.get('id'))
    _k2=(m.get('league'),m.get('localDay'),m.get('home'),m.get('away'))
    if (_k1[1] and _k1 in _seen) or _k2 in _seen:continue
    if _k1[1]:_seen.add(_k1)
    _seen.add(_k2);_uniq.append(m)
if len(_uniq)!=len(d['matches']):
    print('dedupe: removed',len(d['matches'])-len(_uniq),'duplicate matches')
d['matches']=_uniq
# speed: TheSportsDB badges are 512px; /tiny serves 100px (5x lighter) for list crests
for m in d['matches']:
    for k in ('homeLogo','awayLogo'):
        u = m.get(k) or ''
        if 'thesportsdb.com' in u and u.endswith('.png'):
            m[k] = u + '/tiny'

json.dump(d,open('data.json','w'))
