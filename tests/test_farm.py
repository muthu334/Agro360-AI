import unittest, tempfile, pathlib, sys, datetime as dt
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import farm
class FarmTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.old=farm.DB;farm.DB=pathlib.Path(self.tmp.name)/'farm.sqlite3'
  self.p=dict(name='Demo farmer',place='Demo village',crop='Tomato',area=5,lat=11.5,lon=77.24,eff=.8,duration=100,planted=str(farm.today()-dt.timedelta(days=35)))
 def tearDown(self):farm.DB=self.old;self.tmp.cleanup()
 def weather(self,p):return [dict(date=str(farm.today()+dt.timedelta(days=i)),temp=31.5,humidity=89,rain=1.7,et=3.52) for i in range(7)]
 def test_profile(self):
  self.assertIsNone(farm.daily({})['profile']);farm.save_profile(self.p);self.assertEqual(farm.get('profile')['area'],5)
 def test_daily(self):
  farm.save_profile(self.p);r=farm.daily({},self.weather);self.assertEqual(len(r['days']),7);self.assertEqual(r['days'][0]['age'],35);self.assertEqual(r['days'][6]['age'],41);self.assertEqual(r['days'][0]['litres'],36675)
 def test_no_fake_weather(self):
  farm.save_profile(self.p)
  def fail(p):raise OSError()
  r=farm.daily({},fail);self.assertEqual(r['days'],[]);self.assertEqual(r['source'],'Unavailable')
 def test_cache(self):
  farm.save_profile(self.p);farm.daily({},self.weather)
  def fail(p):raise OSError()
  self.assertEqual(len(farm.daily({},fail)['days']),7);self.assertIn('earlier today',farm.daily({'force':True},fail)['source'])
 def test_nutrients(self):
  farm.save_profile(self.p);d=dict(source='DEMO',confirmed=True,unit='ha',n=100,p=50,k=50,ndone=0,pdone=0,kdone=0,npct=46,ppct=16,kpct=60);farm.save_nutrients(d);self.assertAlmostEqual(farm.daily({},self.weather)['nutrients']['rows'][0]['remaining'],202.34);farm.save_profile(self.p|{'crop':'Onion'});self.assertIsNone(farm.get('nutrients'))
 def test_observation_today_only(self):
  farm.save_profile(self.p);farm.observation({'soil':'wet','symptoms':'none','stage':'0'});r=farm.daily({},self.weather);self.assertEqual(r['days'][0]['stage'],'Establishment');self.assertNotEqual(r['days'][1]['stage'],'Establishment')
 def test_report(self):
  r=farm.report_text({'text':'Fertilizer N: 100 kg/ha\nFertilizer P2O5: 50 kg/ha\nFertilizer K2O: 50 kg/ha'});self.assertEqual(r['found']['n']['value'],100);self.assertEqual(farm.report_text({'text':'Soil nitrogen: 250 kg/ha'})['found'],{})
if __name__=='__main__': unittest.main()
