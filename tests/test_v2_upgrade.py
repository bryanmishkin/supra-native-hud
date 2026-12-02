"""Fault-inject the actual upgrade operations, including both binary swaps.
No SSH, car, firmware or private captured bytes are used by these unit tests.
"""
import sys,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from v2_upgrade import Upgrade,ROOT,STATE,NAMES,MARK,TOKENS,sha
class Disk:
 def __init__(self):self.files={};self.writes=0;self.fail_at=None;self.live=True
 def mutation(self):
  self.writes+=1
  if self.writes==self.fail_at:raise OSError('simulated disconnect/power cut')
 def read(self,p):return self.files[p]
 def exists(self,p):return p in self.files
 def mkdir(self,p):self.mutation();assert p not in self.files;self.files[p]=None
 def put(self,p,b,mode):self.mutation();assert p not in self.files;self.files[p]=b
 def replace(self,a,b):self.mutation();self.files[b]=self.files.pop(a)
 def remove(self,p):self.mutation();del self.files[p]
 def sync(self):self.mutation()
 def stop(self):self.live=False;self.files[ROOT+'/last-resident.status']=b'STOPPED\ncleanup_proven=true\n'
 def wait(self):self.files[STATE+'/heartbeat']=b'next'
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.kit=Path(self.tmp.name)
  self.m={'format':'supra-v2-upgrade-1','v1':{},'v2':{},'paths':{}}
  self.b=Disk()
  for v in ('v1','v2'):
   (self.kit/v).mkdir()
   for n in NAMES:
    data=(v+n).encode();(self.kit/v/n).write_bytes(data);self.m[v][n]=sha(data)
    if v=='v1':self.m['paths'][n]=ROOT+'/'+n;self.b.files[ROOT+'/'+n]=data
  self.b.files[ROOT+'/enabled']=TOKENS['enabled'];self.b.files[ROOT+'/consumed']=TOKENS['consumed']
  (self.kit/'manifest.json').write_text(json.dumps(self.m))
  self.patch=patch('v2_upgrade.contract',return_value=(self.m['v1'],self.m['paths']));self.patch.start();self.addCleanup(self.patch.stop)
  self.u=Upgrade(self.b,self.kit)
 def setup_stage(self):self.u.stage_files();self.u.freeze()
 def test_upgrade_trial_commit(self):
  self.setup_stage();self.u.switch('v2');self.u.arm()
  self.assertFalse(self.b.exists(ROOT+'/enabled'));self.assertFalse(self.b.exists(ROOT+'/disabled'));self.assertTrue(self.b.exists(ROOT+'/armed'))
  self.b.files[ROOT+'/consumed']=self.b.files.pop(ROOT+'/armed')
  self.b.files[STATE+'/acceptance.json']=json.dumps(dict(quarantined=False,worker_running=True,worker_starts=3,clean_stops=2,uptime_ms=301000,navigation_idle_commits=2,navigation_active_commits=1,radio_idle_commits=2,radio_active_commits=1)).encode()
  self.u.observe()
  with self.assertRaises(ValueError):self.u.commit(True)
  e=json.loads(self.b.files[STATE+'/acceptance.json']);e['uptime_ms']+=300000
  self.b.files[STATE+'/acceptance.json']=json.dumps(e).encode();self.b.files[STATE+'/heartbeat']=b'first'
  with self.assertRaises(ValueError):self.u.commit(False)
  self.u.commit(True);self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])
 def test_switch_cuts_restore_exact_v1(self):
  self.setup_stage();initial=dict(self.b.files)
  self.u.switch('v2');count=self.b.writes
  for cut in range(1,count+1):
   self.b.files=dict(initial);self.b.writes=0;self.b.fail_at=cut
   try:self.u.switch('v2')
   except OSError:pass
   self.assertEqual(self.b.read(ROOT+'/disabled'),MARK)
   self.b.fail_at=None;self.u.restore();self.u.verify('v1')
   self.assertFalse(self.b.exists(ROOT+'/disabled'));self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])
 def test_arm_cut_can_restore(self):
  self.setup_stage();self.u.switch('v2');initial=dict(self.b.files)
  for cut in range(1,5):
   self.b.files=dict(initial);self.b.writes=0;self.b.fail_at=cut
   try:self.u.arm()
   except OSError:pass
   self.b.fail_at=None
   if not self.b.exists(ROOT+'/disabled'):self.u.freeze()
   self.u.restore();self.u.verify('v1')
 def test_preference_atomic_and_validated(self):
  self.setup_stage();self.u.switch('v2');self.u.preference('flash')
  self.assertEqual(self.b.read(ROOT+'/shift-mode'),b'flash\n')
  self.u.preference('steady');self.assertEqual(self.b.read(ROOT+'/shift-mode'),b'steady\n')
  with self.assertRaises(ValueError):self.u.preference('invalid')
 def test_missing_v1_enable_prevents_staging(self):
  del self.b.files[ROOT+'/enabled']
  with self.assertRaises(KeyError):self.u.stage_files()
  self.assertFalse(self.b.exists(self.u.stage))
 def test_unknown_binary_preserved(self):
  self.setup_stage();p=ROOT+'/'+NAMES[0];self.b.files[p]=b'unexpected'
  with self.assertRaises(ValueError):self.u.switch('v2')
  self.assertEqual(self.b.read(p),b'unexpected')
 def test_fault_marker_never_removed(self):
  self.setup_stage();self.b.files[ROOT+'/disabled']=b'uncertain cleanup'
  for fn in (lambda:self.u.switch('v2'),self.u.arm,self.u.restore):
   with self.assertRaises(ValueError):fn()
  self.assertEqual(self.b.read(ROOT+'/disabled'),b'uncertain cleanup')
 def test_without_freeze_cannot_swap(self):
  self.u.stage_files()
  with self.assertRaises(KeyError):self.u.switch('v2')
  self.u.verify('v1')
 def test_staged_corruption_rejected(self):
  self.setup_stage();self.b.files[self.u.stage+'/v2/'+NAMES[0]]=b'bad'
  with self.assertRaises(ValueError):self.u.switch('v2')
  self.u.verify('v1')
if __name__=='__main__':unittest.main()
