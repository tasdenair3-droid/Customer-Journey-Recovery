import unittest,tempfile
from pathlib import Path
from recovery import *
class Tests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.s=Demo(Path(self.tmp.name)/'test.db');seed(self.s)
 def tearDown(self):self.tmp.cleanup()
 def test_risk(self):self.assertEqual(brief(self.s,'3003001')['route'],'PRIORITY_RECOVERY')
 def test_duplicate(self):seed(self.s);self.assertEqual(len(self.s.get('3003001')),3)
 def test_unknown(self):self.assertFalse(brief(self.s,'unknown')['history_available'])
 def test_plan_not_resolution(self):outcome(self.s,'3003001','OUTAGE1','PLAN_CREATED','Book technician');self.assertGreater(brief(self.s,'3003001')['score'],0)
 def test_verified(self):outcome(self.s,'3003001','OUTAGE1','VERIFIED_RESOLVED','Customer confirmed restored');self.assertEqual(brief(self.s,'3003001')['score'],0)
 def test_missing_evidence(self):
  with self.assertRaises(ValueError):outcome(self.s,'3003001','OUTAGE1','VERIFIED_RESOLVED','')
 def test_conflict(self):
  e=self.s.get('3003001')[0];e['summary']['contact_reason']='different'
  with self.assertRaises(ValueError):self.s.put(e)
if __name__=='__main__':unittest.main()
