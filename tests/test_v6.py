import unittest, datetime as dt, tempfile
from pathlib import Path
from unittest.mock import patch
import app

class Workflow(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        switch=patch.object(app,'DB',Path(temp.name)/'test.sqlite3')
        switch.start()
        self.addCleanup(switch.stop)
        app.init()
        self.date=str(dt.date.today()+dt.timedelta(days=5))
        self.row=dict(farmer='Demo',crop='Tomato',qty=1000,price=25,harvest=self.date)
    def test_preview_is_read_only(self):
        before=app.market()
        offers=app.preview(self.row)
        self.assertEqual(app.market(),before)
        self.assertEqual(offers[0]['net_per_kg'],25.5)
    def test_deadlines(self):
        self.assertFalse(app.preview(dict(self.row,harvest=str(dt.date.today()+dt.timedelta(days=80)))))
    def test_net_floor(self):
        self.assertEqual([x['net_per_kg'] for x in app.preview(dict(self.row,min_net=25.5))],[25.5])
        self.assertFalse(app.preview(dict(self.row,min_net=26)))
    def test_fractional_price(self):
        offers=app.preview(dict(self.row,price=27.50))
        self.assertEqual([x['price'] for x in offers],[28])
    def test_automatic_matches_and_stock(self):
        m=app.listing(self.row)
        l=m['listings'][0]
        self.assertEqual(l['id'],m['created_listing'])
        self.assertEqual(l['offers'],app.match({'id':l['id']}))
        b=l['offers'][0]
        m=app.book(dict(listing=l['id'],buyer=b['id'],qty=500))
        self.assertEqual(m['listings'][0]['qty'],500)
        self.assertEqual(m['listings'][0]['offers'][0]['matched_qty'],500)
        with self.assertRaises(ValueError):
            app.book(dict(listing=l['id'],buyer=b['id'],qty=501))
        self.assertEqual(len(app.market()['bookings']),1)
    def test_new_demand(self):
        m=app.listing(dict(self.row,price=30))
        self.assertFalse(m['listings'][0]['offers'])
        m=app.buyer(dict(name='Example',crop='Tomato',qty=2000,deadline=self.date,price=31,transport=2))
        self.assertEqual(m['listings'][0]['offers'][0]['net'],29000)
        self.assertEqual(m['bookings'],[])
