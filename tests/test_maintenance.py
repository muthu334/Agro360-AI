import unittest, datetime as dt, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import maintenance as m
class MaintenanceTests(unittest.TestCase):
 def sample(self):
  return dict(crop='Tomato',area=5,planted=str(dt.date.today()-dt.timedelta(days=50)),duration=100,stage='auto',et=3.52,rain=1.7,eff=.8,temp=31.5,humidity=89,soil='normal',symptoms='none')
 def test_growth_and_water(self):
  r=m.analyze(self.sample());self.assertEqual(r['kc'],1.15);self.assertEqual(r['days_left'],50);self.assertEqual(r['litres'],round((3.52*1.15-1.7*.7)/.8*5*4046.8564224));self.assertTrue(any('Humid' in a for a in r['alerts']))
 def test_stage_override_and_wet(self):
  r=m.analyze(self.sample()|dict(stage='0',soil='wet',rain=30));self.assertEqual(r['kc'],.45);self.assertEqual(r['litres'],0);self.assertTrue(any('defer' in a for a in r['alerts']))
 def test_future_planting(self):
  with self.assertRaises(ValueError):m.analyze(self.sample()|dict(planted=str(dt.date.today()+dt.timedelta(days=1))))
 def nutrient_sample(self):
  return dict(area=2,unit='acre',confirmed='yes',source='DEMO',n=50,p=25,k=25,ndone=20,pdone=60,kdone=0,npct=46,ppct=16,kpct=60)
 def test_nutrients(self):
  rows=m.nutrients(self.nutrient_sample())['rows'];self.assertEqual(rows[0]['remaining'],80);self.assertAlmostEqual(rows[0]['product_kg'],173.91);self.assertEqual(rows[1]['remaining'],0);self.assertEqual(rows[1]['over'],10)
 def test_hectare_conversion(self):
  r=m.nutrients(self.nutrient_sample()|dict(unit='ha'))['rows'];self.assertEqual(r[0]['target'],40.47)
 def test_unconfirmed(self):
  with self.assertRaises(ValueError):m.nutrients(self.nutrient_sample()|dict(confirmed=False))
 def test_zone_readings(self):
  now=dt.datetime.now(dt.timezone.utc);zones=[dict(zone='North',vwc=16,temp=30,humidity=70,timestamp=now.isoformat()),dict(zone='South',vwc=40,temp=28,humidity=90,timestamp=(now-dt.timedelta(days=2)).isoformat())];r=m.sensor(dict(mode='simulated',low=20,high=35,zones=zones));self.assertIn('Below',r['zones'][0]['status']);self.assertTrue(r['zones'][1]['stale'])
 def test_bad_threshold(self):
  with self.assertRaises(ValueError):m.sensor(dict(mode='manual',low=40,high=20,zones=[{}]))
if __name__=='__main__':unittest.main()
