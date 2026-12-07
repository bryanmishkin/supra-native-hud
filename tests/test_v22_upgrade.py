"""Re-run transaction failures with V2 as rollback and V2.1 as candidate."""
import json,unittest
from unittest.mock import patch
from test_v2_upgrade import Tests as V2Tests
from v2_upgrade import Upgrade,load
from verify_installed_v21_baseline import INSTALLED,contract
class V22Tests(V2Tests):
 def setUp(self):
  super().setUp()
  self.m.update(format='supra-v22-upgrade-1',baseline_version='2.1-repaired',candidate_version='2.2')
  (self.kit/'manifest.json').write_text(json.dumps(self.m))
  self.v21patch=patch('v2_upgrade.installed_v21_contract',return_value=(self.m['v1'],self.m['paths']));self.v21patch.start();self.addCleanup(self.v21patch.stop)
  self.u=Upgrade(self.b,self.kit)
 def test_dashboard_preference_preserves_faults_and_is_atomic(self):
  from v2_upgrade import ROOT
  self.setup_stage();self.u.switch('v2');self.b.files[ROOT+'/disabled']=b'fault'
  self.u.dashboard('off');self.assertEqual(self.b.read(ROOT+'/dashboard-mode'),b'off\n');self.assertEqual(self.b.read(ROOT+'/disabled'),b'fault')
  self.u.dashboard('on');self.assertEqual(self.b.read(ROOT+'/dashboard-mode'),b'on\n')
  self.b.files[ROOT+'/dashboard-mode']=b'unknown'
  with self.assertRaises(ValueError):self.u.dashboard('on')
 def test_shift_enable_preserves_threshold_and_faults(self):
  from v2_upgrade import ROOT
  self.setup_stage();self.u.switch('v2');self.b.files[ROOT+'/disabled']=b'fault';self.u.threshold(6200)
  self.u.shift_enabled('off');self.assertEqual(self.b.read(ROOT+'/shift-light-enabled'),b'off\n');self.assertEqual(self.b.read(ROOT+'/shift-rpm'),b'6200\n')
  self.u.shift_enabled('on');self.assertEqual(self.b.read(ROOT+'/disabled'),b'fault')
  self.b.files[ROOT+'/shift-light-enabled']=b'unknown'
  with self.assertRaises(ValueError):self.u.shift_enabled('off')
 def test_threshold_is_validated_and_preserves_faults(self):
  from v2_upgrade import ROOT
  self.setup_stage();self.u.switch('v2');self.b.files[ROOT+'/disabled']=b'fault'
  self.u.threshold(6200);self.assertEqual(self.b.read(ROOT+'/shift-rpm'),b'6200\n');self.assertEqual(self.b.read(ROOT+'/disabled'),b'fault')
  for rpm in (None,999,7100,6250):
   with self.assertRaises(ValueError):self.u.threshold(rpm)
  self.b.files[ROOT+'/shift-rpm']=b'unknown'
  with self.assertRaises(ValueError):self.u.threshold(6500)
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
