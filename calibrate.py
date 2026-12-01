"""Lead-specific observed-stage change calibration. Standard library only."""
import csv,json,math,statistics as st,sys,datetime as dt
from pathlib import Path

def fit(rows):
    x=[r[0] for r in rows]; y=[r[2]-r[1] for r in rows]; mx,my=st.mean(x),st.mean(y)
    ss=sum((v-mx)**2 for v in x)
    if ss<=0: raise ValueError('No discharge variation')
    b=sum((a-mx)*(c-my) for a,c in zip(x,y))/ss
    return my-b*mx,b

def metrics(errors):
    return {'mae':st.mean(map(abs,errors)),'rmse':math.sqrt(st.mean(e*e for e in errors)),'bias':st.mean(errors)}

def calibrate(path):
    groups={}; seen=set()
    with open(path,newline='') as f:
        for r in csv.DictReader(f):
            issue=dt.date.fromisoformat(r['issue_date']); lead=int(r['lead']); target=dt.date.fromisoformat(r['target_date'])
            station=r['station']; version=r['model_version']; key=(station,version,issue,lead)
            if station not in ('2902TH','2904TH') or lead not in range(1,8) or target-issue!=dt.timedelta(days=lead) or key in seen: raise ValueError('Invalid date, station, lead or duplicate')
            seen.add(key)
            q0,q1,h0,h1=[float(r[k]) for k in ('q_initial','q_forecast','stage_initial','stage_observed')]
            if not all(map(math.isfinite,(q0,q1,h0,h1))) or min(q0,q1)<0: raise ValueError('Invalid measurement')
            groups.setdefault((station,version,lead),[]).append((issue,target,q1-q0,h0,h1))
    results=[]
    for (station,version,lead),rows in sorted(groups.items()):
        rows.sort(); cut=rows[int(len(rows)*.7)][0]; train=[r[2:] for r in rows if r[1]<cut]; test=[r[2:] for r in rows if r[0]>=cut]
        if len(train)<100 or len(test)<50: continue
        a,b=fit(train); errors=[h0+a+b*x-h1 for x,h0,h1 in test]; baseline=[h0-h1 for x,h0,h1 in test]
        m,p=metrics(errors),metrics(baseline)
        results.append(dict(station=station,model_version=version,lead=lead,intercept=a,slope=b,train_n=len(train),test_n=len(test),test_start=str(cut),model=m,persistence=p,skill_mae=1-m['mae']/p['mae'] if p['mae'] else None,beats_persistence=m['mae']<p['mae'] and m['rmse']<p['rmse'],train_delta_q_range=[min(r[0] for r in train),max(r[0] for r in train)]))
    return {'status':'research_only_requires_review','results':results}
if __name__=='__main__':
    if len(sys.argv)!=3: sys.exit('Usage: python3 calibrate.py paired_forecasts.csv validation.json')
    Path(sys.argv[2]).write_text(json.dumps(calibrate(sys.argv[1]),indent=2,allow_nan=False))
