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
json.dump(d,open('data.json','w'))
