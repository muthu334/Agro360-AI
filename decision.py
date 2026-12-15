"""V4 data validation and constrained, transparent decision support."""
import csv, io, datetime as dt, statistics, re, math
import numpy as np
from scipy.optimize import linprog
from sklearn.linear_model import Ridge
import engine
from inference import RidgeRunner

def rows(text):
 if not isinstance(text,str) or not text.strip(): raise ValueError('Choose a CSV file first')
 r=csv.DictReader(io.StringIO(text.lstrip('\ufeff').strip()))
 if not r.fieldnames: raise ValueError('CSV header missing')
 norm=lambda x:re.sub(r'[^a-z0-9]','',x.lower())
 keys=[norm(k) for k in r.fieldnames]
 if len(set(keys))!=len(keys): raise ValueError('Duplicate CSV headers')
 out=[]
 for i,row in enumerate(r):
  if i>=20000: raise ValueError('Filter CSV to at most 20,000 rows')
  if None in row or any(v is None for v in row.values()): raise ValueError('Malformed CSV row')
  out.append({norm(k):v.strip() for k,v in row.items()})
 return out

def field(r,*names):
 for k in names:
  if k in r:return r[k]
 raise ValueError('Missing CSV column: '+names[0])

def parse_day(s):
 for fmt in ('%Y-%m-%d','%d/%m/%Y','%d-%m-%Y'):
  try: return dt.datetime.strptime(s,fmt).date()
  except ValueError: pass
 raise ValueError('Invalid arrival date: '+s)

def source(d):
 s=str(d.get('source','')).strip()
 if not s or len(s)>250: raise ValueError('Enter dataset source/reference (up to 250 characters)')
 return s

def mandi(d):
 """Exact commodity/market/variety/grade filtering; no invented days."""
 src=source(d); crop=d.get('crop'); market=str(d.get('market','')).strip(); district=str(d.get('district','')).strip(); state=str(d.get('state','')).strip(); variety=str(d.get('variety','')).strip(); grade=str(d.get('grade','')).strip()
 if crop not in engine.CROPS or not all([market,state,district,variety,grade]):raise ValueError('Specify crop, state, district, market, variety and grade exactly as in CSV')
 unit=d.get('unit'); factor={'quintal':100,'kg':1}.get(unit)
 if factor is None:raise ValueError('Select the actual price unit')
 data={}; duplicates=0
 for r in rows(d.get('csv')):
  if any(field(r,k).casefold()!=v.casefold() for k,v in [('state',state),('district',district),('market',market),('commodity',crop),('variety',variety),('grade',grade)]):continue
  day=parse_day(field(r,'arrivaldate','date')); price=engine.num(field(r,'modalprice'),.01,1e7,'Modal price')/factor
  if day>dt.date.today():raise ValueError('CSV has future observation dates')
  if day in data:
   if abs(data[day]-price)>1e-8:raise ValueError('Conflicting prices for same day in selected series; review source')
   duplicates+=1
  data[day]=price
 seq=sorted(data.items())
 if not seq:raise ValueError('No records match these filters. Check names and spelling in the CSV.')
 # Keep latest contiguous run. Sparse dates must not be treated as daily observations.
 start=len(seq)-1
 while start and (seq[start][0]-seq[start-1][0]).days==1:start-=1
 tail=seq[start:]; payload='date,price\n'+'\n'.join(f'{a},{b:.8f}' for a,b in tail)
 result={'source':src,'rows':len(seq),'duplicates':duplicates,'consecutive':len(tail),'latest_date':str(seq[-1][0]),'latest_price':round(seq[-1][1],2),'market':market,'csv':payload if len(tail)>=30 else None,'note':'Imported data not independently authenticated. Wholesale modal price is not a guaranteed farmgate offer. Missing days are never invented.'}
 if len(tail)>=30:
  result['forecast']=engine.forecast({'crop':crop,'horizon':d.get('horizon',7),'csv':payload})
 return result

def yield_history(d):
 """Single district/crop/season annual history; chronological evaluation."""
 src=source(d); crop=d.get('crop'); state=str(d.get('state','')).strip(); district=str(d.get('district','')).strip(); season=str(d.get('season','')).strip()
 if crop not in engine.CROPS or not all([state,district,season]):raise ValueError('Specify state, district, crop and season')
 data={}
 for r in rows(d.get('csv')):
  if any(field(r,*ks).casefold()!=v.casefold() for ks,v in [(('state','statename'),state),(('district','districtname'),district),(('crop',),crop),(('season',),season)]):continue
  # Area in hectares, production in tonnes (explicitly confirmed in UI).
  yr=field(r,'cropyear','year','agriculturalyear'); m=re.fullmatch(r'(\d{4})(?:[-/]\d{2,4})?',yr)
  if not m:raise ValueError('Year must be YYYY or YYYY-YY')
  year=int(m[1]);
  if not 1900<=year<=dt.date.today().year:raise ValueError('Invalid crop year')
  a=engine.num(field(r,'area','areahectares','areaha'),.000001,1e10,'Area hectares'); p=engine.num(field(r,'production','productiontonnes','productiont'),0,1e12,'Production tonnes')
  if year in data:raise ValueError('Duplicate crop year; select a single comparable annual series')
  data[year]=p*1000/a*.40468564224
 seq=sorted(data.items());
 if len(seq)<8:raise ValueError('At least 8 matching years are required; no data is fabricated')
 years=np.array([a for a,b in seq]); y=np.array([b for a,b in seq]); x=(years-years[0]).reshape(-1,1); split=len(y)-max(2,math.ceil(len(y)*.25)); model=Ridge(alpha=5).fit(x[:split],y[:split]); runner=RidgeRunner(model,nonnegative=True); pred=runner.predict(x[split:]); holdout_backend=runner.report(); mae=float(np.mean(abs(pred-y[split:]))); base=float(np.mean(abs(y[split:]-y[split-1]))); model.fit(x,y); final_runner=RidgeRunner(model,nonnegative=True); estimate=float(final_runner.predict([[years[-1]+1-years[0]]])[0])
 return {'source':src,'rows':len(seq),'holdout':len(y)-split,'mae':round(mae,2),'baseline_mae':round(base,2),'next_year':int(years[-1]+1),'estimate':round(estimate,2),'inference':{'holdout':holdout_backend,'forecast':final_runner.report()},'history':[{'year':a,'kg_acre':round(b,2)} for a,b in seq],'note':'District historical yield trend, not an individual farm yield forecast. Fixed chronological holdout; extrapolation may be unreliable. Verify dataset units and comparable season definitions.'}

def diversify(d):
 area=engine.num(d.get('area'),.1,10000,'Acres'); budget=engine.num(d.get('budget'),0,1e10,'Budget'); water=engine.num(d.get('water'),0,1e12,'Water budget L'); cap=engine.num(d.get('cap'),.1,1,'Maximum share'); loss=engine.num(d.get('loss'),0,90,'Loss')/100; drop=engine.num(d.get('drop'),0,90,'Price decline')/100
 items=d.get('crops');
 if not isinstance(items,list) or not 1<=len(items)<=4:raise ValueError('Provide 1–4 crops')
 names=set(); rr=[]
 for x in items:
  n=x.get('crop');
  if n not in engine.CROPS or n in names:raise ValueError('Invalid or duplicate crop')
  names.add(n); y=engine.num(x.get('yieldkg'),0,1e5,'Yield per acre'); p=engine.num(x.get('price'),0,1e5,'Price/kg'); cost=engine.num(x.get('cost'),0,1e8,'Cost/acre'); selling=engine.num(x.get('selling'),0,1e5,'Selling cost/kg'); w=engine.num(x.get('water_mm'),0,3000,'Seasonal water mm')*4046.8564224; q=y*(1-loss); net=q*(p-selling)-cost; down=q*(p*(1-drop)-selling)-cost
  rr.append(dict(crop=n,cost=cost,water=w,net=net,down=down,saleable=q))
 # Allow idle land, choose conservative profit objective. Caps apply to total land.
 a=np.array([[1]*len(rr),[r['cost'] for r in rr],[r['water']/1e6 for r in rr]])
 fit=linprog([-r['down'] for r in rr],A_ub=a,b_ub=[area,budget,water/1e6],bounds=[(0,area*cap)]*len(rr),method='highs')
 if not fit.success:raise ValueError('Could not solve scenario')
 # Floor allocations to 0.01 acre, never round above constraints.
 for r,z in zip(rr,fit.x):r['acres']=math.floor(max(0,float(z))*100+1e-8)/100
 def total(key):return sum(r[key]*r['acres'] for r in rr)
 return {'crops':rr,'used':round(sum(r['acres'] for r in rr),2),'idle':round(area-sum(r['acres'] for r in rr),2),'cost':round(total('cost'),2),'water':round(total('water'),2),'profit':round(total('net'),2),'downside':round(total('down'),2),'note':'Linear scenario optimization, not a new ML model. Maximizes surplus under entered price decline; allows unused land. Verify agronomic compatibility, rotations, labor, crop calendars, costs and actual water access.'}

def snapshot(d, fetch=None):
 import urllib.request, urllib.parse, json
 key=str(d.get('key','')).strip(); state=str(d.get('state','')).strip(); district=str(d.get('district','')).strip(); crop=d.get('crop')
 if not key or len(key)>200 or not state or not district or crop not in engine.CROPS:raise ValueError('Enter your data.gov.in API key, state, district and crop')
 params={'api-key':key,'format':'json','limit':100,'filters[state]':state,'filters[district]':district,'filters[commodity]':crop}
 url='https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?'+urllib.parse.urlencode(params)
 try:
  if fetch: data=fetch(url)
  else:
   with urllib.request.urlopen(url,timeout=12) as r:data=json.load(r)
  if not isinstance(data.get('records'),list):raise ValueError('Invalid response')
 except Exception:raise ValueError('AGMARKNET request failed. Check API key, internet and service availability. No substitute prices generated.')
 out=[]
 for r in data['records']:
  try:
   if any(str(r.get(k,'')).casefold()!=v.casefold() for k,v in [('state',state),('district',district),('commodity',crop)]):continue
   day=parse_day(str(r['arrival_date']));price=engine.num(r['modal_price'],.01,1e7,'Modal price')/100
   if day>dt.date.today():continue
   out.append({'market':str(r['market']), 'variety':str(r.get('variety','')), 'grade':str(r.get('grade','')), 'date':str(day),'price':round(price,2)})
  except (ValueError,KeyError,TypeError):continue
 return {'records':sorted(out,key=lambda r:(r['date'],r['price']),reverse=True),'source':'AGMARKNET / data.gov.in API; wholesale modal price converted from ₹/quintal to ₹/kg','note':'Up to 100 records; publication dates may differ. Not a historical series, live buyer offer or farmgate price. Key not stored by application.'}
