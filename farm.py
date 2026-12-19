"""Local persistent farm profile and seven-day decision support. No actuation."""
import datetime as dt, json, sqlite3, urllib.request, urllib.parse, re
from pathlib import Path
import engine, maintenance
DB=Path(__file__).resolve().parent/'data'/'farm.sqlite3'
from contextlib import contextmanager, closing

@contextmanager
def connect():
    DB.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(DB)) as c, c:
        c.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
        yield c
def get(key):
 with connect() as c:
  r=c.execute('SELECT value FROM settings WHERE key=?',(key,)).fetchone(); return json.loads(r[0]) if r else None
def put(key,value):
 with connect() as c: c.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',(key,json.dumps(value,allow_nan=False)))
 return value
def today(): return dt.datetime.now(dt.timezone(dt.timedelta(hours=5,minutes=30))).date()
def txt(d,k,maxlen=100):
 v=str(d.get(k,'')).strip()
 if not v or len(v)>maxlen: raise ValueError(k+' is required')
 return v
def save_profile(d):
 crop=d.get('crop');
 if crop not in engine.CROPS: raise ValueError('Select a supported crop')
 p={'name':txt(d,'name'),'place':txt(d,'place'),'crop':crop,'area':engine.num(d.get('area'),.1,10000,'Area'),'lat':engine.num(d.get('lat'),-90,90,'Latitude'),'lon':engine.num(d.get('lon'),-180,180,'Longitude'),'eff':engine.num(d.get('eff'),.1,1,'Irrigation efficiency'),'duration':int(engine.num(d.get('duration'),20,365,'Season duration')),'planted':str(dt.date.fromisoformat(str(d.get('planted'))))}
 if dt.date.fromisoformat(p['planted'])>today(): raise ValueError('Planting date cannot be in the future')
 old=get('profile'); identity=lambda x: tuple(x[k] for k in ('crop','area','lat','lon','planted'))
 if old and identity(old)!=identity(p): put('nutrients',None);put('observation',None)
 return put('profile',p)
def observation(d):
 if not get('profile'): raise ValueError('Save farm first')
 soil=d.get('soil','unknown'); symptoms=d.get('symptoms','none'); stage=d.get('stage','auto')
 if soil not in ('unknown','dry','normal','wet') or symptoms not in ('none','Yellow leaves','Wilting','Leaf spots','Pest damage','Uneven growth') or stage not in ('auto','0','1','2','3'): raise ValueError('Invalid observation')
 return put('observation',{'soil':soil,'symptoms':symptoms,'stage':stage,'date':str(today())})
def save_nutrients(d):
 p=get('profile')
 if not p: raise ValueError('Save farm first')
 d=dict(d)|{'area':p['area']}; result=maintenance.nutrients(d); put('nutrients',d);return result
def fetch_json(url,params):
 with urllib.request.urlopen(url+'?'+urllib.parse.urlencode(params),timeout=8) as r: return json.load(r)
def geocode(d):
 name=txt(d,'place'); data=fetch_json('https://geocoding-api.open-meteo.com/v1/search',{'name':name,'count':10,'language':'en','countryCode':'IN','format':'json'})
 return [{'name':', '.join(str(x[k]) for k in ('name','admin2','admin1','country') if x.get(k)),'lat':x['latitude'],'lon':x['longitude']} for x in data.get('results',[])]
def forecast7(p):
 data=fetch_json('https://api.open-meteo.com/v1/forecast',{'latitude':p['lat'],'longitude':p['lon'],'daily':'temperature_2m_max,precipitation_sum,et0_fao_evapotranspiration','hourly':'relative_humidity_2m','timezone':'Asia/Kolkata','forecast_days':7})
 result=[]; daily=data['daily']; hourly=data['hourly']
 for i,day in enumerate(daily['time']):
  h=[v for t,v in zip(hourly['time'],hourly['relative_humidity_2m']) if t.startswith(day) and v is not None]
  values={'date':day,'temp':daily['temperature_2m_max'][i],'rain':daily['precipitation_sum'][i],'et':daily['et0_fao_evapotranspiration'][i],'humidity':max(h) if h else None}
  if all(v is not None for v in values.values()): result.append(values)
 if not result or result[0]['date']!=str(today()): raise ValueError('Forecast for today is missing')
 return result
def daily(d,fetch=forecast7):
 from scout import outlook
 p=get('profile'); obs=get('observation'); targets=get('nutrients')
 if not p:return {'profile':None}
 date=today(); age=(date-dt.date.fromisoformat(p['planted'])).days
 active=obs if obs and obs['date']==str(date) else {'stage':'auto','soil':'unknown','symptoms':'none'}
 cached=get('weather'); key=[p['lat'],p['lon']]; source='Open-Meteo forecast, not field measurements'; warning=''; days=[]
 now=dt.datetime.now(dt.timezone.utc)
 if cached and cached['key']==key and cached['date']==str(date) and not d.get('force') and (now-dt.datetime.fromisoformat(cached['time'])).total_seconds()<3600:
  days=cached['days']; source+=' (cached within 1 hour)'
 else:
  try:
   days=fetch(p); put('weather',{'key':key,'date':str(date),'time':now.isoformat(),'days':days})
  except Exception:
   warning='Weather service unavailable. No fabricated or outdated water estimate shown.'; source='Unavailable'
   if cached and cached['key']==key and cached['date']==str(date): days=cached['days'];source='Cached Open-Meteo forecast from earlier today';warning='Refresh failed; check timestamp and local conditions.'
 rows=[]
 for w in days:
  try:
   a=maintenance.analyze(p|w|(active if w['date']==str(date) else {'stage':'auto','soil':'unknown','symptoms':'none'})|{'as_of':w['date']}); rows.append(w|a)
  except ValueError: continue
 return {'scouting':outlook(p['crop'],rows,active['symptoms']=='Leaf spots'),'profile':p,'date':str(date),'age':age,'days_left':max(0,p['duration']-age),'harvest':str(dt.date.fromisoformat(p['planted'])+dt.timedelta(days=p['duration'])),'source':source,'warning':warning,'days':rows,'observation':obs,'nutrients':maintenance.nutrients(targets) if targets else None,'nutrient_inputs':targets}
def report_text(d):
 # Deliberately only explicit fertilizer-target lines, not raw soil nutrient values.
 text=str(d.get('text',''))[:20000]; result={}
 for k,pat in [('n',r'\b(?:nitrogen|N)\b'),('p',r'\b(?:phosphate|P2O5|P₂O₅)\b'),('k',r'\b(?:potash|K2O|K₂O)\b')]:
  m=re.search(r'(?im)^\s*(?:recommended\s+)?fertilizer\s+(?:target\s+)?'+pat+r'\s*[:=]\s*(\d+(?:\.\d+)?)\s*kg\s*/\s*(ha|hectare|acre)\b',text)
  if m: result[k]={'value':float(m[1]),'unit':'acre' if m[2]=='acre' else 'ha'}
 return {'found':result,'note':'Text extraction only, not OCR. Verify against the original approved fertilizer recommendation. Raw soil NPK readings are not fertilizer targets.'}
