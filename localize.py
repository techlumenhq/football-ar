# adds GMT day/time plus other countries' local times (zoneinfo)
import json;from datetime import datetime,timezone
import tzutil
tzutil.check()   # fail loudly if this machine's tz rules are stale
U=timezone.utc
C=tzutil.CN
d=json.load(open('data.json'))

# Corrected kickoffs: a provider can keep the original time after a club or the
# league moves a fixture. kickoff_overrides.json holds the verified UTC kickoff
# and its source, and is applied here so the site tables, the daily article and
# the Telegram post all read the same corrected date.
try:
    OV=json.load(open('kickoff_overrides.json'))
except FileNotFoundError:
    OV={}
for m in d['matches']:
    o=OV.get(str(m.get('id')))
    if not isinstance(o,dict) or not o.get('date'):continue
    if m.get('date')!=o['date']:
        print('kickoff override:',m.get('id'),m.get('home'),'vs',m.get('away'),m.get('date'),'->',o['date'],'|',(o.get('source') or '')[:70])
    m['date']=o['date']
    if o.get('venue'):m['venue']=o['venue']
for m in d['matches']:
    t=datetime.fromisoformat(m['date'].replace('Z','+00:00')).astimezone(U)
    m['localDay']=t.strftime('%Y-%m-%d');m['localTime']=t.strftime('%H:%M')
    m['tzs']={k:tzutil.fmt(t,k) for k in C}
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
