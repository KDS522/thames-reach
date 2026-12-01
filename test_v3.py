import unittest, datetime as dt
from collect import corrected, seasonal, quantile
class Tests(unittest.TestCase):
 def test_adjust(self):
  self.assertEqual(corrected(60,40,50),75)
  self.assertIsNone(corrected(60,0,50))
  self.assertIsNone(corrected(None,40,50))
  self.assertIsNone(corrected(60,40,-1))
 def test_norm(self):
  a=dt.date(1991,1,1);b=dt.date(2020,12,31);dates=[]
  while a<=b:dates.append(a.isoformat());a+=dt.timedelta(days=1)
  r=seasonal({'time':dates,'river_discharge':[40]*len(dates)},'2026-12-01')
  self.assertEqual(r['years'],30);self.assertEqual(r['thresholds']['90'],40)
  self.assertIsNone(seasonal({'time':dates[:100],'river_discharge':[40]*100},'2026-12-01'))
 def test_quantile(self):self.assertEqual(quantile([0,10],.25),2.5)
if __name__=='__main__':unittest.main()
