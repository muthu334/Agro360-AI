"""Agro360: local ML demonstrations and explicit farm economics."""
import csv, io, math, random, statistics, datetime as dt
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import Ridge
from inference import RidgeRunner
from sklearn.model_selection import train_test_split
CROPS={
 'Tomato':dict(ph=(6,7),temp=(20,30),rain=(350,650),water=550,days=100,yieldkg=9000,cost=75000,price=25),
 'Onion':dict(ph=(6,7.5),temp=(15,30),rain=(250,550),water=450,days=120,yieldkg=6500,cost=55000,price=28),
 'Groundnut':dict(ph=(5.8,7.5),temp=(22,32),rain=(400,800),water=500,days=115,yieldkg=1050,cost=23000,price=65),
 'Maize':dict(ph=(5.5,7.5),temp=(20,33),rain=(450,900),water=600,days=105,yieldkg=2200,cost=24000,price=24)}
# These values are illustrative training assumptions, not agronomic prescriptions.
FEATURES=['ph','temp','rain','water']
rng=random.Random(42)
X=[]; Y=[]; YX=[]; YY=[]
for name,c in CROPS.items():
 for i in range(240):
  ph=rng.uniform(*c['ph']); temp=rng.uniform(*c['temp']); rain=rng.uniform(*c['rain']); water=rng.uniform(c['water']*.75,c['water']*1.35)
  X.append([ph,temp,rain,water]);Y.append(name)
  stress=rng.uniform(0,.5); yieldkg=c['yieldkg']*(1-.55*stress)*rng.uniform(.8,1.2)
  YX.append([list(CROPS).index(name),temp,water,stress]);YY.append(yieldkg)
xt,xv,yt,yv=train_test_split(X,Y,test_size=.25,random_state=42,stratify=Y)
classifier=RandomForestClassifier(n_estimators=100,max_depth=8,random_state=42,n_jobs=1).fit(xt,yt)
yxt,yxv,yyt,yyv=train_test_split(YX,YY,test_size=.25,random_state=42)
yieldmodel=RandomForestRegressor(n_estimators=100,max_depth=8,random_state=42,n_jobs=1).fit(yxt,yyt)
MODEL_INFO={'crop_demo_accuracy':round(float(classifier.score(xv,yv))*100,1),'yield_demo_mae':round(float(np.mean(np.abs(yieldmodel.predict(yxv)-yyv))),1),'training_rows':len(X),'data':'Synthetic, illustrative assumptions; not validated on farms.'}
def num(v,lo,hi,label):
 try: n=float(v)
 except (ValueError,TypeError): raise ValueError(f'{label} must be a number')
 if not math.isfinite(n) or not lo<=n<=hi: raise ValueError(f'{label} must be between {lo} and {hi}')
 return n
def plan(d):
 area=num(d.get('area'),.1,10000,'Area'); ph=num(d.get('ph'),0,14,'pH'); temp=num(d.get('temp'),0,50,'Temperature'); rain=num(d.get('rain'),0,3000,'Season rainfall'); water=num(d.get('water'),0,3000,'Season water supply'); budget=num(d.get('budget'),0,1e10,'Budget'); stress=num(d.get('stress',.1),0,1,'Stress'); loss=num(d.get('loss',5),0,90,'Loss');
 probs=classifier.predict_proba([[ph,temp,rain,water]])[0]; out=[]
 for name,p in zip(classifier.classes_,probs):
  c=CROPS[name]; y=float(yieldmodel.predict([[list(CROPS).index(name),temp,water,stress]])[0]); cost=area*c['cost']; sale=area*y*(1-loss/100); revenue=sale*c['price']; warnings=[]
  if water<c['water']: warnings.append('Water supply below demo assumption')
  if not c['ph'][0]<=ph<=c['ph'][1]: warnings.append('pH outside demo range')
  if not c['temp'][0]<=temp<=c['temp'][1]: warnings.append('Temperature outside demo range')
  if not c['rain'][0]<=rain<=c['rain'][1]: warnings.append('Rainfall outside demo range')
  if cost>budget: warnings.append('Exceeds budget')
  out.append(dict(crop=name,weight=round(float(p)*100,1),yieldkg=round(y),total=round(area*y),saleable=round(sale),cost=round(cost),price=c['price'],profit=round(revenue-cost),days=c['days'],warnings=warnings))
 return sorted(out,key=lambda r:(not r['warnings'],r['weight'],r['profit']),reverse=True)
def demo_prices(crop):
 r=random.Random(100+list(CROPS).index(crop)); base=CROPS[crop]['price']; start=dt.date.today()-dt.timedelta(days=84)
 return [(start+dt.timedelta(days=i),round(max(1,base+base*.16*math.sin(i/9)+i*.025+r.gauss(0,base*.055)),2)) for i in range(84)]
def parse_prices(text):
 rows=list(csv.DictReader(io.StringIO(text.strip()))); data={}
 if len(rows)>20000: raise ValueError('Maximum 20,000 rows')
 for r in rows:
  try: day=dt.date.fromisoformat(r['date'].strip()); price=num(r['price'],.01,100000,'Price')
  except (KeyError,AttributeError,ValueError): raise ValueError('CSV requires date (YYYY-MM-DD),price (INR/kg)')
  if day in data: raise ValueError('Duplicate dates: filter to one commodity/market first')
  if day>dt.date.today(): raise ValueError('Historical dates cannot be in the future')
  data[day]=price
 seq=sorted(data.items())
 if len(seq)<30: raise ValueError('At least 30 consecutive daily prices required')
 if any((b[0]-a[0]).days!=1 for a,b in zip(seq,seq[1:])): raise ValueError('Use consecutive daily observations, without gaps')
 return seq
def forecast(d):
 crop=d.get('crop');
 if crop not in CROPS: raise ValueError('Unknown crop')
 horizon=int(num(d.get('horizon',7),1,14,'Days')); text=d.get('csv',''); seq=parse_prices(text) if text.strip() else demo_prices(crop)
 values=np.array([v for _,v in seq]); X=np.array([[*values[i-7:i], math.sin(i*2*math.pi/7),math.cos(i*2*math.pi/7)] for i in range(7,len(values))]); y=values[7:]; split=max(12,int(len(y)*.8)); model=Ridge(alpha=10).fit(X[:split],y[:split]); holdout_runner=RidgeRunner(model); pred=holdout_runner.predict(X[split:]); holdout_backend=holdout_runner.report(); mae=float(np.mean(abs(pred-y[split:]))); baseline=float(np.mean(abs(X[split:,6]-y[split:]))); model.fit(X,y); final_runner=RidgeRunner(model); hist=list(values); result=[]
 for j in range(horizon):
  i=len(hist); p=max(.01,float(final_runner.predict([[*hist[-7:],math.sin(i*2*math.pi/7),math.cos(i*2*math.pi/7)]])[0])); hist.append(p); result.append({'date':str(seq[-1][0]+dt.timedelta(days=j+1)),'price':round(p,2)})
 return {'source':'User-imported CSV (not independently verified)' if text.strip() else 'SYNTHETIC demo prices (not actual mandi data)','history':[{'date':str(day),'price':v} for day,v in seq[-42:]],'forecast':result,'mae':round(mae,2),'baseline_mae':round(baseline,2),'test_points':len(y)-split,'inference':{'holdout':holdout_backend,'forecast':final_runner.report()},'method':'Ridge regression, 7-day lags; chronological one-step holdout; recursive future predictions','warning':'Holdout error is one-step only; multi-day forecast not validated. Not a guaranteed price.'}
def risk(d):
 from scout import outlook
 temp=num(d.get('temp'),0,55,'Temperature'); humidity=num(d.get('humidity'),0,100,'Humidity'); rain=num(d.get('rain'),0,500,'Rain'); et=num(d.get('et'),0,25,'ET0'); kc=num(d.get('kc'),0,2,'Crop coefficient'); eff=num(d.get('eff',.8),.1,1,'Efficiency'); area=num(d.get('area'),.1,10000,'Area'); crop=d.get('crop');
 if crop not in CROPS: raise ValueError('Unknown crop')
 alerts=[]
 if humidity>=80 and rain>0: alerts.append('Wet and humid conditions: inspect representative plants for disease symptoms; seek local guidance.')
 if temp>=35: alerts.append('Heat conditions: inspect for heat stress and check available water.')
 if rain>=30: alerts.append('Heavy rainfall scenario: inspect drainage and avoid unnecessary irrigation.')
 if not alerts: alerts.append('No screening threshold triggered. Continue routine field scouting; this does not prove crop health.')
 net=max(0,et*kc-rain*.7); gross=net/eff
 return {'scouting':outlook(crop,[dict(humidity=humidity,rain=rain)]),'alerts':alerts,'net_mm':round(net,2),'gross_mm':round(gross,2),'litres':round(gross*area*4046.8564224),'note':'Illustrative screening rules and water balance; effective rainfall assumed 70%; soil storage not modelled. Not a disease diagnosis or irrigation prescription.'}
def profit(d):
 area=num(d.get('area'),.1,10000,'Area'); y=num(d.get('yieldkg'),0,100000,'Yield'); price=num(d.get('price'),0,100000,'Price'); cost=num(d.get('cost'),0,1e8,'Cost'); loss=num(d.get('loss'),0,100,'Loss'); selling=num(d.get('selling'),0,1e10,'Selling cost'); sale=area*y*(1-loss/100); total=area*cost+selling; revenue=sale*price
 return dict(production=round(area*y,2),saleable=round(sale,2),revenue=round(revenue,2),expense=round(total,2),profit=round(revenue-total,2),break_even=round(total/sale,2) if sale else None,low=round(revenue*.8-total,2),high=round(revenue*1.2-total,2))
