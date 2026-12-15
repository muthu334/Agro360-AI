import unittest, datetime as dt, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import decision
class DecisionTests(unittest.TestCase):
 def mandi_data(self,n=35):
  start=dt.date.today()-dt.timedelta(days=40); csv='State,District,Market,Commodity,Variety,Grade,Arrival_Date,Modal_Price\n'+'\n'.join(f'Tamil Nadu,Erode,Test,Tomato,Local,FAQ,{start+dt.timedelta(days=i)},{2000+10*i}' for i in range(n)); return dict(source='Synthetic test fixture',state='Tamil Nadu',district='Erode',market='Test',crop='Tomato',variety='Local',grade='FAQ',unit='quintal',csv=csv,horizon=7)
 def test_mandi(self):
  r=decision.mandi(self.mandi_data());self.assertEqual(r['latest_price'],23.4);self.assertEqual(r['consecutive'],35);self.assertEqual(len(r['forecast']['forecast']),7)
 def test_sparse(self):
  d=self.mandi_data(5);r=decision.mandi(d);self.assertIsNone(r['csv']);self.assertNotIn('forecast',r)
 def test_duplicate_conflict(self):
  d=self.mandi_data();d['csv']+='\n'+d['csv'].splitlines()[-1].rsplit(',',1)[0]+',9000';self.assertRaises(ValueError,decision.mandi,d)
 def test_mandi_filter(self):
  d=self.mandi_data();d['grade']='Other';self.assertRaises(ValueError,decision.mandi,d)
 def test_yield(self):
  text='State,District,Crop,Season,Crop_Year,Area,Production\n'+'\n'.join(f'Tamil Nadu,Erode,Tomato,Rabi,{y},100,{1000+(y-2000)*10}' for y in range(2000,2010));r=decision.yield_history(dict(source='Synthetic fixture',state='Tamil Nadu',district='Erode',crop='Tomato',season='Rabi',csv=text));self.assertEqual(r['rows'],10);self.assertEqual(r['next_year'],2010);self.assertAlmostEqual(r['history'][0]['kg_acre'],4046.86,places=2)
 def test_mix(self):
  d=dict(area=5,budget=300000,water=12000000,cap=.6,loss=5,drop=20,crops=[dict(crop='Tomato',yieldkg=9000,price=25,cost=75000,selling=1.5,water_mm=550),dict(crop='Onion',yieldkg=6500,price=28,cost=55000,selling=1.5,water_mm=450)]);r=decision.diversify(d);self.assertLessEqual(r['cost'],d['budget']);self.assertLessEqual(r['water'],d['water']);self.assertLessEqual(r['used'],5);self.assertTrue(all(x['acres']<=3 for x in r['crops']));self.assertGreater(r['downside'],0);d['budget']=0;self.assertEqual(decision.diversify(d)['used'],0)
 def test_snapshot(self):
  d=dict(key='test',state='Tamil Nadu',district='Erode',crop='Tomato');r=decision.snapshot(d,lambda url:{'records':[dict(state='Tamil Nadu',district='Erode',commodity='Tomato',arrival_date='01/01/2020',modal_price='2500',market='Test',grade='FAQ',variety='Local')]});self.assertEqual(r['records'][0]['price'],25);self.assertNotIn('test',str(r).lower().split('market')[0]);self.assertRaises(ValueError,decision.snapshot,d,lambda _:None)
 def test_min_net(self):
  import app,tempfile
  old=app.DB
  with tempfile.TemporaryDirectory() as tmp:
   try:
    app.DB=pathlib.Path(tmp)/'test.sqlite3';app.init();m=app.listing(dict(farmer='Test',crop='Tomato',qty=100,harvest=str(dt.date.today()),price=20,min_net=25));matches=app.match(dict(id=m['listings'][0]['id']));self.assertEqual([x['name'] for x in matches],['Demo • Food processor'])
   finally:app.DB=old
if __name__=='__main__':unittest.main()
