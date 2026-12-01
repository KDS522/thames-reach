import unittest,tempfile,csv,datetime as dt
from pathlib import Path
from calibrate import calibrate
class Test(unittest.TestCase):
 def test_synthetic(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'synthetic.csv'
   with p.open('w',newline='') as f:
    w=csv.writer(f);w.writerow('issue_date target_date lead station model_version q_initial q_forecast stage_initial stage_observed'.split())
    for i in range(400):
     date=dt.date(2020,1,1)+dt.timedelta(days=i); x=i%31-15
     w.writerow([date,date+dt.timedelta(days=7),7,'2904TH','synthetic',50,50+x,.2,.2+.002*x])
   r=calibrate(p)['results'][0];self.assertAlmostEqual(r['slope'],.002);self.assertTrue(r['beats_persistence']);self.assertLess(r['model']['mae'],1e-10);self.assertEqual(r['test_n'],120);self.assertEqual(r['train_n'],273)
if __name__=='__main__':unittest.main()
