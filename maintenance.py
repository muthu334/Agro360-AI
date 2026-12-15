"""Transparent maintenance estimates; no autonomous dosing or disease diagnosis."""
import datetime as dt
from engine import num, CROPS
# FAO Irrigation Water Management training manual, chapter 3, table 8.
KC={'Tomato':(.45,.75,1.15,.8),'Onion':(.5,.75,1.05,.85),'Groundnut':(.45,.75,1.05,.7),'Maize':(.4,.8,1.15,.7)}
STAGES=['Establishment','Vegetative development','Flowering / yield formation','Maturation']
GUIDE={
'Tomato':['Check transplant establishment and drainage.','Inspect leaf growth, weeds and support stakes.','Inspect flower/fruit set and representative leaves; avoid abrupt water changes.','Check fruit maturity and prepare staggered picking.'],
'Onion':['Check seedling establishment and weeds.','Inspect leaf growth and weed competition.','Check bulb development and avoid standing water.','Check neck fall and local curing guidance.'],
'Groundnut':['Check emergence and drainage.','Inspect weeds and nodulation with local advice.','Inspect flowering, pegging and pod development; avoid disturbing pegs.','Sample pods to assess maturity before lifting.'],
'Maize':['Check emergence and stand gaps.','Inspect weeds and whorl damage.','Check tasseling, silking and grain development.','Check grain maturity and drying conditions.']}
def analyze(d):
 crop=d.get('crop');
 if crop not in KC: raise ValueError('Select a supported crop')
 area=num(d.get('area'),.1,10000,'Area'); duration=int(num(d.get('duration'),20,365,'Expected duration'))
 planted=dt.date.fromisoformat(str(d.get('planted'))); today=dt.date.fromisoformat(d['as_of']) if d.get('as_of') else dt.date.today(); age=(today-planted).days
 if age<0: raise ValueError('Planting date cannot be in the future')
 fraction=age/duration; stage=0 if fraction<.2 else 1 if fraction<.45 else 2 if fraction<.8 else 3
 override=d.get('stage','auto')
 if override!='auto': stage=int(num(override,0,3,'Observed stage'))
 et=num(d.get('et'),0,25,'Reference ET0'); rain=num(d.get('rain'),0,500,'Rain'); eff=num(d.get('eff'),.1,1,'Efficiency'); kc=KC[crop][stage]
 temp=num(d.get('temp'),0,55,'Temperature'); hum=num(d.get('humidity'),0,100,'Humidity'); effective=min(et*kc,rain*.7); net=max(0,et*kc-effective); gross=net/eff
 alerts=[GUIDE[crop][stage]]
 if hum>=80 and rain>0: alerts.append('Humid/wet forecast: scout representative plants in several zones for symptoms.')
 if temp>=35: alerts.append('Heat risk: check crop condition and root-zone water availability.')
 if rain>=30: alerts.append('Heavy rain: check drainage and avoid routine watering before inspection.')
 if d.get('symptoms') not in (None,'','none'): alerts.append('Reported '+str(d['symptoms'])[:80]+': inspect affected and healthy comparison zones; consult a local agricultural adviser. Symptoms alone do not identify a disease or nutrient deficiency.')
 if age>=duration: alerts.append('Planned maturity date reached; verify actual maturity before harvest.')
 soil=d.get('soil','unknown');
 if soil=='wet': alerts.append('Reported wet soil: defer routine irrigation until root-zone conditions are checked.')
 if soil=='dry': alerts.append('Reported dry soil: verify root-zone moisture and irrigation capacity.')
 return dict(age=age,stage=STAGES[stage],kc=kc,harvest=str(planted+dt.timedelta(days=duration)),days_left=max(0,duration-age),litres=round(gross*area*4046.8564224),etc=round(et*kc,2),net=round(net,2),gross=round(gross,2),alerts=alerts,note='Calendar stage uses approximate fractions; select observed stage when known. FAO indicative Kc; assumes 70% effective rainfall, no root-zone storage or measured deficit. Water estimate is not an automatic irrigation instruction.')
def nutrients(d):
 area=num(d.get('area'),.1,10000,'Area'); unit=d.get('unit','ha');
 if unit not in ('ha','acre'): raise ValueError('Choose target unit')
 if not d.get('confirmed') in (True,'yes','on'): raise ValueError('Enter a locally approved fertilizer recommendation and confirm its source first.')
 source=str(d.get('source','')).strip()
 if not source or len(source)>200: raise ValueError('Enter the soil-test / agronomist recommendation reference')
 factor=area*.40468564224 if unit=='ha' else area
 rows=[]
 for k,label,product in [('n','N','Urea or N-only product'),('p','P₂O₅','SSP or P₂O₅-only product'),('k','K₂O','MOP or K₂O-only product')]:
  target=num(d.get(k),0,1000,label+' target')*factor; applied=num(d.get(k+'done'),0,1e8,label+' already applied'); pct=num(d.get(k+'pct'),.1,100,label+' product grade'); rem=max(0,target-applied)
  rows.append(dict(nutrient=label,target=round(target,2),applied=round(applied,2),remaining=round(rem,2),product=product,grade=pct,product_kg=round(rem/(pct/100),2),over=round(max(0,applied-target),2)))
 return dict(rows=rows,source=source,note='Whole-season remaining nutrient budget, not today’s dose. Use only single-primary-nutrient products with verified label analysis. Mixed NPK/DAP products need separate nutrient accounting. Do not subtract raw soil NPK readings from fertilizer targets. Confirm timing, suitability and split doses with local adviser.')
def sensor(d):
 # Preview/import only: no remote access or actuation. User supplies calibrated thresholds.
 mode=d.get('mode','manual')
 if mode not in ('manual','simulated','sensor_import'): raise ValueError('Unknown reading source')
 zones=d.get('zones');
 if not isinstance(zones,list) or not 1<=len(zones)<=50: raise ValueError('Provide 1–50 zones')
 low=num(d.get('low'),0,100,'Calibrated low VWC'); high=num(d.get('high'),0,100,'Calibrated high VWC')
 if low>=high: raise ValueError('Low threshold must be below high threshold')
 result=[]; seen=set(); now=dt.datetime.now(dt.timezone.utc)
 for z in zones:
  if not isinstance(z,dict): raise ValueError('Each zone must be an object')
  name=str(z.get('zone','')).strip()
  if not name or len(name)>60 or name in seen: raise ValueError('Each zone needs a unique name')
  seen.add(name); moisture=num(z.get('vwc'),0,100,'Volumetric water content'); temp=num(z.get('temp'),0,60,'Temperature'); hum=num(z.get('humidity'),0,100,'Humidity')
  stamp=dt.datetime.fromisoformat(str(z.get('timestamp','')).replace('Z','+00:00'))
  if stamp.tzinfo is None: raise ValueError('Timestamp needs timezone (e.g. Z or +05:30)')
  delta=(now-stamp).total_seconds(); stale=delta>86400 or delta< -300
  status='Stale / future timestamp — verify' if stale else 'Below entered moisture threshold — inspect' if moisture<low else 'Above entered moisture threshold — inspect drainage' if moisture>high else 'Within entered threshold — continue monitoring'
  result.append(dict(zone=name,vwc=moisture,temp=temp,humidity=hum,timestamp=stamp.isoformat(),status=status,stale=stale))
 return dict(mode=mode,zones=result,note='User-entered or imported readings are not independently verified. Thresholds must be calibrated for soil, sensor and crop. Simulation is not hardware integration. No pumps or fertilizer dosing controlled.')
