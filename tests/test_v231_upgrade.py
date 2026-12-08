"""Reuse actual transaction fault controls for a worker-only2.3 ->2.3.1 update."""
import json,unittest
from unittest.mock import patch
from test_v222_upgrade import V222Tests
from v2_upgrade import Upgrade,load,ROOT,NAMES,TOKENS,sha

class V231Tests(V222Tests):
 def setUp(self):
  super().setUp()
  self.m.update(format='supra-v231-upgrade-1',baseline_version='2.3',candidate_version='2.3.1')
  data=(self.kit/'v1'/NAMES[0]).read_bytes();(self.kit/'v2'/NAMES[0]).write_bytes(data);self.m['v2'][NAMES[0]]=sha(data)
  self.v23patch=patch('v2_upgrade.installed_v23_contract',return_value=(self.m['v1'],self.m['paths']));self.v23patch.start();self.addCleanup(self.v23patch.stop)
  (self.kit/'manifest.json').write_text(json.dumps(self.m));self.u=Upgrade(self.b,self.kit)
 def test_manifest_cannot_define_arbitrary_baseline(self):
  self.v23patch.stop()
  with self.assertRaises(ValueError):load(self.kit)
 def test_rebuilt_supervisor_is_rejected(self):
  self.m['v2'][NAMES[0]]='0'*64;(self.kit/'manifest.json').write_text(json.dumps(self.m))
  with self.assertRaises(ValueError):load(self.kit)
 def test_only_worker_changes_and_preferences_survive(self):
  prefs={ROOT+'/'+n:v for n,v in [('shift-rpm',b'6700\n'),('shift-mode',b'flash\n'),('shift-light-enabled',b'on\n'),('dashboard-mode',b'on\n'),('dashboard-style',b'3\n'),('tach-color',b'5\n')]}
  self.b.files.update(prefs);self.setup_stage();before={ROOT+'/'+n:self.b.read(ROOT+'/'+n) for n in NAMES};self.u.switch('v2')
  self.assertEqual(self.b.read(ROOT+'/'+NAMES[0]),before[ROOT+'/'+NAMES[0]])
  self.assertNotEqual(self.b.read(ROOT+'/'+NAMES[1]),before[ROOT+'/'+NAMES[1]])
  class Menu:
   u=self.u;backup='unchanged original';verified=False
   def verify(s):s.verified=True
   def original(s,p):self.assertEqual(p,s.backup)
  self.b.run=lambda c:b'rdonly';menu=Menu();self.u.activate(menu)
  self.assertTrue(menu.verified);self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(self.b.exists(ROOT+'/armed'));self.assertFalse(self.b.exists(ROOT+'/disabled'))
  for p,v in prefs.items():self.assertEqual(self.b.read(p),v)
 def test_unchanged_menu_still_requires_verification_before_enable(self):
  self.setup_stage();self.u.switch('v2')
  with self.assertRaises(ValueError):self.u.activate()
  self.assertTrue(self.b.exists(ROOT+'/disabled'));self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])

if __name__=='__main__':unittest.main()
