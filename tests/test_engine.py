import unittest, tempfile, pathlib, datetime as dt, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import engine, app
class Tests(unittest.TestCase):
 def test_crop(self):
  r=engine.plan(dict(area=5,ph=6.5,temp=27,rain=450,water=600,budget=400000)); self.assertEqual(len(r),4); self.assertAlmostEqual(sum(x['weight'] for x in r),100,delta=.2)
 def test_budget(self):
  r=engine.plan(dict(area=5,ph=6.5,temp=27,rain=450,water=600,budget=0));self.assertTrue(all('Exceeds budget' in x['warnings'] for x in r))
 def test_price(self):
  r=engine.forecast(dict(crop='Tomato',horizon=7)); self.assertEqual(len(r['forecast']),7);self.assertGreater(r['test_points'],0); self.assertIn('SYNTHETIC',r['source'])
 def test_csv(self):
  start=dt.date.today()-dt.timedelta(days=35); text='date,price\n'+'\n'.join(f'{start+dt.timedelta(days=i)},{20+i*.1}' for i in range(35));r=engine.forecast(dict(crop='Onion',horizon=3,csv=text)); self.assertIn('User-imported',r['source']); self.assertEqual(len(r['forecast']),3)
 def test_bad_csv(self):
  with self.assertRaises(ValueError): engine.parse_prices('date,price\n2020-01-01,20')
 def test_risk(self):
  r=engine.risk(dict(crop='Tomato',temp=31,humidity=84,rain=5,et=5,kc=1.1,eff=.8,area=5));self.assertEqual(r['net_mm'],2);self.assertGreater(r['litres'],0);self.assertIn('Wet',r['alerts'][0])
 def test_profit(self):
  r=engine.profit(dict(area=5,yieldkg=9000,price=25,cost=75000,loss=5,selling=25000));self.assertEqual(r['profit'],668750);self.assertEqual(r['saleable'],42750)
 def test_invalid(self):
  with self.assertRaises(ValueError): engine.num(float('nan'),0,10,'test')
 def test_market(self):
  original=app.DB
  with tempfile.TemporaryDirectory() as t:
   try:
    app.DB=pathlib.Path(t)/'m.db';app.init();day=str(dt.date.today()+dt.timedelta(days=10)); m=app.listing(dict(farmer='Test',crop='Tomato',qty=1000,harvest=day,price=20));lid=m['listings'][0]['id']; a=app.match(dict(id=lid));self.assertEqual(a[0]['name'],'Demo • Food processor');self.assertEqual(a[0]['net'],25500); m=app.book(dict(listing=lid,buyer=a[0]['id'],qty=1000));self.assertEqual(m['listings'][0]['qty'],0);self.assertEqual(len(m['bookings']),1);self.assertEqual(app.match(dict(id=lid)),[])
    with self.assertRaises(ValueError): app.book(dict(listing=lid,buyer=a[0]['id'],qty=1))
   finally: app.DB=original
if __name__=='__main__': unittest.main()
