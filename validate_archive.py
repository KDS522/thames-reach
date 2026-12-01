"""Prospective validation of archived raw and provisional corrected discharge."""
import pathlib,json,datetime as dt,statistics,collections,math
from collect import corrected,valid
files=sorted((pathlib.Path(__file__).parent/'data/archive').glob('*.json'))
rows=[json.loads(p.read_text()) for p in files]; obs=collections.defaultdict(dict); issues={}
for r in rows:
 for x in r.get('walton',{}).get('readings',[]):
  if valid(x.get('value')) and x['value']>=0:obs[x['dateTime'][:10]][x['dateTime']]=x['value']
 issues.setdefault(r['retrieved'][:10],r)
truth={d:statistics.mean(v.values()) for d,v in obs.items() if len(v)>=80}
for lead in range(1,8):
 errors=[]
 for date,r in issues.items():
  d=r.get('forecast',{}).get('daily',{}); dates=d.get('time',[]); q=d.get('river_discharge_median',d.get('river_discharge',[])); o=r.get('walton',{}).get('latest',{}).get('value'); target=(dt.date.fromisoformat(date)+dt.timedelta(days=lead)).isoformat()
  if date not in dates or target not in dates or target not in truth:continue
  raw=q[dates.index(target)]; adj=corrected(raw,q[dates.index(date)],o)
  if adj is not None:errors.append((raw-truth[target],adj-truth[target],o-truth[target]))
 if not errors:print(lead,'days: no paired observations');continue
 print(lead,'days n=',len(errors),'MAE raw/adjusted/persistence=',[round(statistics.mean(abs(x[i]) for x in errors),3) for i in range(3)])
