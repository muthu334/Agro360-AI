import datetime
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import engine, farm, scout


class Watch(unittest.TestCase):
    def test_each_crop(self):
        for crop, keyword in [('Tomato','Early blight'),('Groundnut','Early leaf spot'),('Maize','Northern corn leaf blight'),('Onion','Purple blotch')]:
            self.assertEqual(scout.outlook(crop,[])['disease'],keyword)

    def test_dry(self):
        self.assertEqual(scout.outlook('Maize',[dict(humidity=100,rain=0)])['count'],0)

    def test_cutoff(self):
        r=scout.outlook('Onion',[dict(humidity=h,rain=.1) for h in (79.9,80,85)])
        self.assertEqual([d['watch'] for d in r['checks']],[False,True,True])

    def test_invalid_data(self):
        r=scout.outlook('Tomato',[{},dict(humidity=150,rain=1),dict(humidity=99,rain=float('nan'))])
        self.assertFalse(r['checks'])
        self.assertIn('unavailable',r['action'])

    def test_crop_validation(self):
        with self.assertRaises(ValueError): scout.outlook('unknown',[])

    def test_manual(self):
        r=engine.risk(dict(crop='Groundnut',temp=31,humidity=84,rain=5,area=5,eff=.8,kc=1.1,et=5))
        self.assertEqual(r['scouting']['count'],1)
        self.assertEqual(r['net_mm'],2)

    def test_week_and_observation(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(farm,'DB',Path(folder)/'demo.db'):
            now=farm.today()
            farm.save_profile(dict(crop='Tomato',area=3,name='test',place='test',planted=str(now-datetime.timedelta(days=45)),duration=100,lat=10,lon=77,eff=.8))
            days=[dict(date=str(now+datetime.timedelta(days=i)),temp=31,humidity=88,rain=i%2,et=4) for i in range(7)]
            r=farm.daily({},lambda p:days)['scouting']
            self.assertEqual((len(r['checks']),r['count']),(7,3))
            farm.observation(dict(symptoms='Leaf spots'))
            self.assertIn('Inspect today',farm.daily({})['scouting']['action'])
            with patch.object(farm,'today',return_value=now+datetime.timedelta(days=1)):
                self.assertIn('unavailable',farm.daily({},lambda p:1/0)['scouting']['action'])
