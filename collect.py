import json, math, datetime as dt, pathlib, urllib.request, urllib.parse, statistics, re
from concurrent.futures import ThreadPoolExecutor
ROOT=pathlib.Path(__file__).parent; DATA=ROOT/'data'; UTC=dt.timezone.utc
EA='https://environment.data.gov.uk/flood-monitoring/id/measures/'
FLOOD='https://flood-api.open-meteo.com/v1/flood'
MEASURES={'staines':'2900TH-flow--Mean-15_min-m3_s','walton':'3100TH-flow--i-15_min-m3_s','chertsey':'2902TH-level-downstage-i-15_min-mASD','shepperton':'2904TH-level-stage-i-15_min-mASD'}
def get(url,**params):
    if params:url+='?'+urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ThamesReachResearch/3'}),timeout=45) as r:return json.load(r)
def valid(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def read(key,now):
    rows=get(EA+MEASURES[key]+'/readings',_sorted='',_limit=300)['items']; good=[]
    for r in rows:
        if not valid(r.get('value')):continue
        t=dt.datetime.fromisoformat(r['dateTime'].replace('Z','+00:00')); age=(now-t).total_seconds()/3600
        if 0<=age<=48 and (key not in ('staines','walton') or r['value']>=0):good.append(r)
    good.sort(key=lambda r:r['dateTime'],reverse=True)
    if not good:raise ValueError('No recent valid observations')
    return {'latest':good[0],'readings':good,'measure':MEASURES[key]}
def quantile(a,p):
    a=sorted(a); i=(len(a)-1)*p; l=int(i); return a[l]+(a[min(l+1,len(a)-1)]-a[l])*(i-l)
def seasonal(daily,date):
    target=dt.date.fromisoformat(date); ref=dt.date(2000,target.month,target.day); values=[]; years=set()
    for d,q in zip(daily['time'],daily['river_discharge']):
        t=dt.date.fromisoformat(d); distance=abs((dt.date(2000,t.month,t.day)-ref).days)
        if min(distance,366-distance)<=30 and valid(q) and q>=0:values.append(q);years.add(t.year)
    if len(years)<20 or len(values)<1000:return None
    return {'n':len(values),'years':len(years),'thresholds':{str(p):quantile(values,p/100) for p in (25,50,75,90,95,99)}}
def corrected(q,base,obs):
    if not all(map(valid,(q,base,obs))) or q<0 or base<1 or obs<0:return None
    return q*obs/base
def model(lat,lon,**params):return get(FLOOD,latitude=lat,longitude=lon,timezone='GMT',**params)
def forecast():return model(51.39,-0.46,daily='river_discharge,river_discharge_median,river_discharge_p25,river_discharge_p75',forecast_days=8,ensemble='true')
def history():return model(51.39,-0.46,daily='river_discharge',start_date='1991-01-01',end_date='2020-12-31',models='glofas_v4_consolidated')
def weather():return get('https://api.open-meteo.com/v1/forecast',latitude='51.65,51.70,51.76,51.85,51.94,51.47,51.40,51.43',longitude='-1.80,-1.45,-1.25,-1.35,-1.15,-1.05,-1.35,-0.75',daily='precipitation_sum,soil_moisture_0_to_100cm_mean',past_days=7,forecast_days=8,timezone='GMT')
def board():return get('https://www.gov.uk/api/content/guidance/river-thames-current-river-conditions')
def write(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,allow_nan=False));tmp.replace(path)
def main():
    now=dt.datetime.now(UTC); day=now.date().isoformat(); DATA.mkdir(exist_ok=True); (DATA/'archive').mkdir(exist_ok=True)
    jobs={k:lambda k=k:read(k,now) for k in MEASURES};jobs.update(forecast=forecast,weather=weather,board=board)
    hp=DATA/'history.json'; result={'retrieved':now.isoformat(),'errors':{}}
    if not hp.exists():jobs['history']=history
    with ThreadPoolExecutor(max_workers=8) as ex:
        fs={k:ex.submit(f) for k,f in jobs.items()}
        for k,f in fs.items():
            try:result[k]=f.result()
            except Exception as e:result['errors'][k]=str(e)
    if 'history' in result:write(hp,result.pop('history'))
    if hp.exists() and 'forecast' in result:
        try:
            h=json.loads(hp.read_text()); f=result['forecast']; assert (h['latitude'],h['longitude'])==(f['latitude'],f['longitude']),'Grid mismatch'; result['norms']={d:seasonal(h['daily'],d) for d in f['daily']['time']}
        except Exception as e:result['errors']['norms']=str(e)
    write(DATA/'archive'/ (now.strftime('%Y%m%dT%H%M%S%fZ')+'.json'),result);write(DATA/'latest.json',result)
    print('Sources:',list(result),'errors:',result['errors'])
if __name__=='__main__':main()
