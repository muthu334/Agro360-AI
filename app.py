import argparse, datetime as dt, json, sqlite3, threading, webbrowser, urllib.request, urllib.parse, math
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import engine, maintenance, farm, decision, benchmark
ROOT=Path(__file__).resolve().parent
DB=ROOT/'data'/'market.sqlite3'
def connect():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
 DB.parent.mkdir(exist_ok=True)
 with connect() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS listings(id INTEGER PRIMARY KEY, farmer TEXT,crop TEXT,qty REAL,harvest TEXT,price REAL); CREATE TABLE IF NOT EXISTS buyers(id INTEGER PRIMARY KEY,name TEXT,crop TEXT,qty REAL,deadline TEXT,price REAL,transport REAL); CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY,listing INTEGER,buyer INTEGER,qty REAL,price REAL,transport REAL,created TEXT);''')
  if 'min_net' not in [r[1] for r in c.execute('PRAGMA table_info(listings)')]: c.execute('ALTER TABLE listings ADD COLUMN min_net REAL')
  if not c.execute('SELECT count(*) FROM buyers').fetchone()[0]:
   date=str(dt.date.today()+dt.timedelta(days=60))
   c.executemany('INSERT INTO buyers(name,crop,qty,deadline,price,transport) VALUES(?,?,?,?,?,?)',[('Demo • Local wholesaler','Tomato',2000,date,25,.5),('Demo • City retailer','Tomato',1500,date,28,4.5),('Demo • Food processor','Tomato',3000,date,27,1.5),('Demo • Onion merchant','Onion',4000,date,28,1)])
def textval(d,k):
 s=str(d.get(k,'')).strip();
 if not s or len(s)>100: raise ValueError(k+' required (1–100 characters)')
 return s
def dateval(d,k):
 try: v=dt.date.fromisoformat(str(d.get(k,'')))
 except ValueError: raise ValueError('Use a valid date')
 if v<dt.date.today(): raise ValueError('Date cannot be in the past')
 return str(v)
def cropval(d):
 v=d.get('crop');
 if v not in engine.CROPS: raise ValueError('Unknown crop')
 return v
def market():
 with connect() as c: return {k:[dict(r) for r in c.execute('SELECT * FROM '+k+' ORDER BY id DESC')] for k in ('listings','buyers','bookings')}
def listing(d):
 with connect() as c: c.execute('INSERT INTO listings(farmer,crop,qty,harvest,price,min_net) VALUES(?,?,?,?,?,?)',(textval(d,'farmer'),cropval(d),engine.num(d.get('qty'),1,1e8,'Quantity'),dateval(d,'harvest'),engine.num(d.get('price'),0,1e5,'Minimum price'),None if d.get('min_net') in (None,'') else engine.num(d.get('min_net'),0,1e5,'Minimum net price')))
 return market()
def buyer(d):
 with connect() as c: c.execute('INSERT INTO buyers(name,crop,qty,deadline,price,transport) VALUES(?,?,?,?,?,?)',(textval(d,'name'),cropval(d),engine.num(d.get('qty'),1,1e8,'Quantity'),dateval(d,'deadline'),engine.num(d.get('price'),.01,1e5,'Price'),engine.num(d.get('transport'),0,1e5,'Transport/kg')))
 return market()
def match_rows(c,id):
 l=c.execute('SELECT * FROM listings WHERE id=?',(id,)).fetchone()
 if not l: raise ValueError('Listing not found')
 out=[]
 for b in c.execute('SELECT * FROM buyers WHERE crop=? AND deadline>=? AND price>=? AND qty>0',(l['crop'],l['harvest'],l['price'])):
  q=min(l['qty'],b['qty']); netkg=b['price']-b['transport'];
  if q>0 and netkg>0 and (l['min_net'] is None or netkg>=l['min_net']): out.append(dict(b)|{'matched_qty':q,'net_per_kg':round(netkg,2),'net':round(q*netkg,2)})
 return sorted(out,key=lambda r:(r['net_per_kg'],r['net']),reverse=True)
def match(d):
 with connect() as c: return match_rows(c,int(d['id']))
def book(d):
 with connect() as c:
  c.execute('BEGIN IMMEDIATE'); id=int(d['listing']); bid=int(d['buyer']); opts=match_rows(c,id); b=next((x for x in opts if x['id']==bid),None)
  if not b: raise ValueError('Offer is no longer eligible')
  q=engine.num(d.get('qty'),1,b['matched_qty'],'Booking quantity'); c.execute('UPDATE listings SET qty=qty-? WHERE id=?',(q,id)); c.execute('UPDATE buyers SET qty=qty-? WHERE id=?',(q,bid)); c.execute('INSERT INTO bookings(listing,buyer,qty,price,transport,created) VALUES(?,?,?,?,?,?)',(id,bid,q,b['price'],b['transport'],dt.datetime.now().isoformat(timespec='seconds')))
 return market()
def weather(d):
 lat=engine.num(d.get('lat'),-90,90,'Latitude'); lon=engine.num(d.get('lon'),-180,180,'Longitude'); params=urllib.parse.urlencode({'latitude':lat,'longitude':lon,'daily':'temperature_2m_max,precipitation_sum,et0_fao_evapotranspiration','hourly':'relative_humidity_2m','timezone':'auto','forecast_days':3}); url='https://api.open-meteo.com/v1/forecast?'+params
 try:
  with urllib.request.urlopen(url,timeout=8) as r: w=json.load(r)
  day=w['daily']['time'][0]; humidity=[v for t,v in zip(w['hourly']['time'],w['hourly']['relative_humidity_2m']) if t.startswith(day) and v is not None]; return dict(source='Open-Meteo model forecast; not on-farm measurements',date=day,temp=w['daily']['temperature_2m_max'][0],rain=w['daily']['precipitation_sum'][0],et=w['daily']['et0_fao_evapotranspiration'][0],humidity=max(humidity))
 except Exception: raise ValueError('Weather API unavailable. Enter forecast values manually; no fake live readings supplied.')
class Handler(BaseHTTPRequestHandler):
 def send(self,obj,status=200):
  data=json.dumps(obj,allow_nan=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(data)
 def do_GET(self):
  if self.path=='/api/benchmark': return self.send(benchmark.replay())
  if self.path=='/api/recorded-market':
   try: return self.send(benchmark.snapshot())
   except ValueError as e: return self.send({'error':str(e)},400)
  if self.path=='/api/info': return self.send(engine.MODEL_INFO)
  if self.path=='/api/profile': return self.send({'profile':farm.get('profile'),'nutrient_inputs':farm.get('nutrients'),'observation':farm.get('observation')})
  if self.path=='/api/market': return self.send(market())
  files={'/':'index.html','/style.css':'style.css','/app.js':'app.js','/farm.js':'farm.js','/v4.js':'v4.js','/v5.js':'v5.js'}; name=files.get(self.path)
  if not name: return self.send({'error':'Not found'},404)
  data=(ROOT/'static'/name).read_bytes(); self.send_response(200); self.send_header('Content-Type',{'index.html':'text/html; charset=utf-8','style.css':'text/css','app.js':'text/javascript','farm.js':'text/javascript','v4.js':'text/javascript','v5.js':'text/javascript'}[name]); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(data)
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=2_000_000: raise ValueError('Invalid payload size')
   d=json.loads(self.rfile.read(n)); funcs={'/api/mandi-snapshot':decision.snapshot,'/api/mandi-import':decision.mandi,'/api/yield-history':decision.yield_history,'/api/diversify':decision.diversify,'/api/profile':farm.save_profile,'/api/daily':farm.daily,'/api/geocode':farm.geocode,'/api/observation':farm.observation,'/api/save-nutrients':farm.save_nutrients,'/api/report-text':farm.report_text,'/api/analyze':maintenance.analyze,'/api/nutrients':maintenance.nutrients,'/api/sensor':maintenance.sensor,'/api/plan':engine.plan,'/api/forecast':engine.forecast,'/api/risk':engine.risk,'/api/profit':engine.profit,'/api/listing':listing,'/api/buyer':buyer,'/api/match':match,'/api/book':book,'/api/weather':weather}; f=funcs.get(self.path)
   if not f: return self.send({'error':'Not found'},404)
   self.send(f(d))
  except (ValueError,KeyError,TypeError,OverflowError) as e: self.send({'error':str(e)},400)
  except Exception as e: print(type(e).__name__,str(e)); self.send({'error':'Internal error'},500)
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8766); p.add_argument('--open',action='store_true'); a=p.parse_args(); init(); url=f'http://127.0.0.1:{a.port}'; server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler); print('Agro360 AI v5.0 at '+url,flush=True)
 if a.open: threading.Timer(1,lambda:webbrowser.open(url)).start()
 server.serve_forever()
