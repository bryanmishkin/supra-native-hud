"""Public2.1 transaction faults with disclosed host bytes; no vehicle access."""
import json,unittest
from unittest.mock import patch
import test_v231_upgrade as fixture_support
from v2_upgrade import Upgrade,load,ROOT,NAMES,TOKENS,MARK,sha

class Tests(unittest.TestCase):
 def setUp(self):
  fixture=fixture_support.V231Tests();fixture.setUp();self.addCleanup(fixture.doCleanups)
  self.kit,self.b,self.m=fixture.kit,fixture.b,fixture.m
  self.m.update(format='supra-v24-upgrade-1',baseline_version='2.3.1',candidate_version='2.4',public_baseline='2.0.1',public_candidate='2.1-candidate')
  self.baseline_patch=patch('v2_upgrade.installed_v231_contract',return_value=(self.m['v1'],self.m['paths']))
  self.baseline_patch.start();self.addCleanup(self.baseline_patch.stop)
  p=patch('v2_upgrade.V24_WORKER',self.m['v2'][NAMES[1]]);p.start();self.addCleanup(p.stop)
  (self.kit/'manifest.json').write_text(json.dumps(self.m));self.u=Upgrade(self.b,self.kit)
  self.b.run=lambda cmd:b'rdonly'
  u=self.u
  class Companion:
   m={'destination':'menu'};backup='backup';u=None;restored=True
   def runtime(s):pass
   def verify(s):u.verify('v2')
   def original(s,path):
    if not s.restored:raise ValueError('Original menu not restored')
  self.menu=Companion();self.menu.u=u
 def switched(self):self.u.stage_files();self.u.freeze();self.u.switch('v2')
 def test_wrong_baseline_or_rebuilt_worker_refused(self):
  self.baseline_patch.stop()
  with self.assertRaises(ValueError):load(self.kit)
  self.baseline_patch.start()
  (self.kit/'v2'/NAMES[1]).write_bytes(b'other worker');self.m['v2'][NAMES[1]]=sha(b'other worker')
  (self.kit/'manifest.json').write_text(json.dumps(self.m))
  with self.assertRaises(ValueError):load(self.kit)
 def test_settings_and_enable_survive_upgrade_and_exact_rollback(self):
  prefs={ROOT+'/'+n:v for n,v in [('dashboard-mode',b'on\n'),('shift-rpm',b'6700\n'),('shift-mode',b'flash\n'),('shift-light-enabled',b'on\n'),('dashboard-style',b'3\n'),('tach-color',b'5\n'),('display-profile-v21',b'SUPRA-DISPLAY-21\ncolor=12\nslots=0,5,6,7,4\nwarnings=4,7,6\n')]}
  self.b.files.update(prefs);self.switched();self.u.activate(self.menu)
  self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(self.b.exists(ROOT+'/armed'))
  self.b.files[ROOT+'/disabled']=MARK;self.u.restore(self.menu);self.u.verify('v1')
  for n,v in prefs.items():self.assertEqual(self.b.read(n),v)
  self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(self.b.exists(ROOT+'/disabled'))
 def test_rollback_refuses_missing_or_unrestored_menu_before_any_worker_write(self):
  self.switched();writes=self.b.writes
  with self.assertRaises(ValueError):self.u.restore()
  self.menu.restored=False
  with self.assertRaises(ValueError):self.u.restore(self.menu)
  self.assertEqual(writes,self.b.writes);self.u.verify('v2');self.assertEqual(self.b.read(ROOT+'/disabled'),MARK)
 def test_readonly_required_for_activation_and_rollback(self):
  self.switched();self.b.run=lambda cmd:b'read/write'
  for action in (self.u.activate,self.u.restore):
   with self.assertRaises(ValueError):action(self.menu)
  self.assertEqual(self.b.read(ROOT+'/disabled'),MARK)
 def test_baseline_logs_can_be_read_without_candidate_or_healthy_worker(self):
  from v2_upgrade import STATE
  self.b.files[STATE+'/acceptance.json']=b'{"worker_running":false}'
  self.b.files[ROOT+'/boost-errors.jsonl']=b'original error\n'
  self.b.files[ROOT+'/trips-v22/trip-15.jsonl']=b'original trip\n'
  before=dict(self.b.files);reads=[];original=self.b.read
  self.b.read=lambda p:(reads.append(p),original(p))[1]
  self.u.collect('v1')
  self.assertEqual(self.b.files,before);self.assertEqual(self.b.writes,0)
  self.assertIn(ROOT+'/boost-errors.jsonl',reads);self.assertIn(ROOT+'/trips-v22/trip-15.jsonl',reads)
 def test_activation_cut_retains_enable_and_retry_finishes(self):
  self.switched();initial=dict(self.b.files)
  for cut in (1,2,3):
   self.b.files=dict(initial);self.b.fail_at=self.b.writes+cut
   with self.assertRaises(OSError):self.u.activate(self.menu)
   self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(self.b.exists(ROOT+'/armed'))
   self.b.fail_at=None;self.u.activate(self.menu)
   self.assertFalse(self.b.exists(ROOT+'/disabled'))

if __name__=='__main__':unittest.main()
