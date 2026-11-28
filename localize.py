# adds Morocco-local day/time using system tzdata (run after fetch.mjs)
import json;from zoneinfo import ZoneInfo;from datetime import datetime
z=ZoneInfo('Africa/Casablanca');d=json.load(open('data.json'))
for m in d['matches']:
    t=datetime.fromisoformat(m['date'].replace('Z','+00:00')).astimezone(z)
    m['localDay']=t.strftime('%Y-%m-%d');m['localTime']=t.strftime('%H:%M')
d['today']=datetime.now(z).strftime('%Y-%m-%d')
json.dump(d,open('data.json','w'))
a=json.load(open('ar.json'));d=json.load(open('data.json'))
for m in d['matches']:
    m['homeAr']=a.get(m['home'],m['home']);m['awayAr']=a.get(m['away'],m['away'])
json.dump(d,open('data.json','w'))
