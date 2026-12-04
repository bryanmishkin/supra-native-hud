"""Re-run transaction failures with V2 as rollback and V2.1 as candidate."""
import json,unittest
from unittest.mock import patch
from test_v2_upgrade import Tests as V2Tests
from v2_upgrade import Upgrade,load
from verify_installed_v2_baseline import INSTALLED,contract
class V21Tests(V2Tests):
 def setUp(self):
  super().setUp()
  self.m.update(format='supra-v21-upgrade-1',baseline_version='2.0',candidate_version='2.1')
  (self.kit/'manifest.json').write_text(json.dumps(self.m))
  self.v21patch=patch('v2_upgrade.installed_v2_contract',return_value=(self.m['v1'],self.m['paths']));self.v21patch.start();self.addCleanup(self.v21patch.stop)
  self.u=Upgrade(self.b,self.kit)
 def test_wrong_baseline_labels_rejected(self):
  self.m['baseline_version']='1';(self.kit/'manifest.json').write_text(json.dumps(self.m))
  with self.assertRaises(ValueError):load(self.kit)
 def test_manifest_cannot_define_arbitrary_baseline(self):
  self.v21patch.stop()
  with self.assertRaises(ValueError):load(self.kit)
class PinTests(unittest.TestCase):
 def test_actual_installed_pair_is_pinned(self):
  h,p=contract();self.assertEqual(len(h),15)
  for n,d in INSTALLED.items():self.assertEqual(h[n],d);self.assertTrue(p[n].endswith('/'+n))
if __name__=='__main__':unittest.main()
