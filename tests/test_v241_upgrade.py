"""Correction transaction: exact worker pin, permanent startup and rollback."""
import json,unittest
from unittest.mock import patch
import test_v24_upgrade as previous
from v2_upgrade import Upgrade,load,ROOT,NAMES,TOKENS

class Tests(previous.Tests):
 def setUp(self):
  super().setUp();self.baseline_patch.stop()
  self.m.update(format='supra-v241-upgrade-1',baseline_version='2.4',candidate_version='2.4.1',public_baseline='2.1-candidate',public_candidate='2.1-corrected-candidate')
  self.baseline_patch=patch('v2_upgrade.installed_v24_contract',return_value=(self.m['v1'],self.m['paths']))
  self.baseline_patch.start();self.addCleanup(self.baseline_patch.stop)
  p=patch('v2_upgrade.V241_WORKER',self.m['v2'][NAMES[1]]);p.start();self.addCleanup(p.stop)
  (self.kit/'manifest.json').write_text(json.dumps(self.m));self.u=Upgrade(self.b,self.kit);self.menu.u=self.u
 def test_no_companion_menu_write_operations(self):
  from v241_menu_verify import UnchangedMenu
  for n in ('stage_files','activate','rollback','put','remove'):
   self.assertFalse(hasattr(UnchangedMenu,n))
 def test_supervisor_replacement_rejected(self):
  self.m['v2'][NAMES[0]]='0'*64;(self.kit/'manifest.json').write_text(json.dumps(self.m))
  with self.assertRaises(ValueError):load(self.kit)
 def test_switch_failure_can_restore_exact_worker_and_permanent_setting(self):
  from v2_upgrade import MARK
  self.u.stage_files();self.u.freeze();initial=dict(self.b.files)
  for cut in range(1,13):
   self.b.files=dict(initial);self.b.writes=0;self.b.fail_at=cut
   try:self.u.switch('v2')
   except OSError:pass
   self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertEqual(self.b.read(ROOT+'/disabled'),MARK)
   self.b.fail_at=None;self.u.restore(self.menu);self.u.verify('v1')
   self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(self.b.exists(ROOT+'/disabled'))

if __name__=='__main__':unittest.main()
