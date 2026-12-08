"""Fault-inject the actual upgrade operations, including both binary swaps.
No SSH, car, firmware or private captured bytes are used by these unit tests.
"""
import sys,json,tempfile,unittest,subprocess,stat
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from v2_upgrade import Upgrade,Target,ROOT,STATE,NAMES,MARK,TOKENS,sha,sync_support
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
 def wait(self):
  self.files[STATE+'/heartbeat']=b'2010';self.files[STATE+'/active.jsonl']=b'{"sample_ms":2000}\n'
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
  self.b.files[STATE+'/acceptance.json']=json.dumps(dict(worker_running=True,quarantined=False,available=True,worker_starts=1,uptime_ms=1000)).encode()
  self.b.files[STATE+'/heartbeat']=b'1010';self.b.files[STATE+'/active.jsonl']=b'{"sample_ms":1000}\n'
  (self.kit/'manifest.json').write_text(json.dumps(self.m))
  self.patch=patch('v2_upgrade.contract',return_value=(self.m['v1'],self.m['paths']));self.patch.start();self.addCleanup(self.patch.stop)
  self.u=Upgrade(self.b,self.kit)
 def setup_stage(self):self.u.stage_files();self.u.freeze()
 def test_preflight_is_read_only(self):
  before=self.b.writes
  result=self.u.preflight()
  self.assertTrue(result['machine_health_verified']);self.assertFalse(result['visual_verified'])
  self.assertFalse(result['restart_verified']);self.assertEqual(self.b.writes,before);self.assertTrue(self.b.live)
  self.assertFalse(self.b.exists(self.u.stage))
 def test_stage_refuses_unhealthy_baseline_before_writes(self):
  for key,value in [('worker_running',False),('quarantined',True),('available',False)]:
   with self.subTest(key=key):
    e=dict(worker_running=True,quarantined=False,available=True,worker_starts=1,uptime_ms=1000);e[key]=value
    self.b.files[STATE+'/acceptance.json']=json.dumps(e).encode()
    with self.assertRaises(ValueError):self.u.stage_files()
    self.assertEqual(self.b.writes,0)
 def test_preflight_refuses_stalled_rpm(self):
  self.b.wait=lambda:None
  with self.assertRaises(ValueError):self.u.preflight()
  self.assertEqual(self.b.writes,0)
 def test_preflight_rechecks_fault_and_worker_change(self):
  wait=self.b.wait
  def changed():
   wait();e=json.loads(self.b.read(STATE+'/acceptance.json'));e['worker_starts']+=1
   self.b.files[STATE+'/acceptance.json']=json.dumps(e).encode()
  self.b.wait=changed
  with self.assertRaises(ValueError):self.u.preflight()
  self.assertEqual(self.b.writes,0)
  def fault():wait();self.b.files[ROOT+'/disabled']=b'new fault'
  self.b.wait=fault
  with self.assertRaises(ValueError):self.u.preflight()
  self.assertEqual(self.b.read(ROOT+'/disabled'),b'new fault');self.assertEqual(self.b.writes,0)
 def test_version_verification_never_accepts_other_binary_pair(self):
  with self.assertRaises(ValueError):self.u.preflight('v2')
  self.assertEqual(self.b.writes,0)
 def test_upgrade_trial_commit(self):
  self.setup_stage();self.u.switch('v2');self.u.arm(temporary_trial=True)
  self.assertFalse(self.b.exists(ROOT+'/enabled'));self.assertFalse(self.b.exists(ROOT+'/disabled'));self.assertTrue(self.b.exists(ROOT+'/armed'))
  self.b.files[ROOT+'/consumed']=self.b.files.pop(ROOT+'/armed')
  self.b.files[STATE+'/acceptance.json']=json.dumps(dict(quarantined=False,worker_running=True,worker_starts=3,clean_stops=2,uptime_ms=301000,navigation_idle_commits=2,navigation_active_commits=1,radio_idle_commits=2,radio_active_commits=1)).encode()
  self.u.observe()
  with self.assertRaises(ValueError):self.u.commit(True)
  e=json.loads(self.b.files[STATE+'/acceptance.json']);e['uptime_ms']+=300000
  self.b.files[STATE+'/acceptance.json']=json.dumps(e).encode();self.b.files[STATE+'/heartbeat']=b'1010';self.b.files[STATE+'/active.jsonl']=b'{"sample_ms":1000}\n'
  with self.assertRaises(ValueError):self.u.commit(False)
  self.u.commit(True);self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])
 def prepared_trial(self):
  self.setup_stage();self.u.switch('v2');self.u.arm(temporary_trial=True)
  self.b.files[ROOT+'/consumed']=self.b.files.pop(ROOT+'/armed')
  e=dict(quarantined=False,worker_running=True,worker_starts=3,clean_stops=2,uptime_ms=1000,navigation_idle_commits=2,navigation_active_commits=1,radio_idle_commits=2,radio_active_commits=1)
  self.b.files[STATE+'/acceptance.json']=json.dumps(e).encode();self.u.observe()
  e['uptime_ms']=301000;self.b.files[STATE+'/acceptance.json']=json.dumps(e).encode()
  self.b.files[STATE+'/heartbeat']=b'1010';self.b.files[STATE+'/active.jsonl']=b'{"sample_ms":1000}\n'
 def test_commit_rechecks_worker_after_wait(self):
  self.prepared_trial()
  def changed():
   self.b.files[STATE+'/heartbeat']=b'2010';self.b.files[STATE+'/active.jsonl']=b'{"sample_ms":2000}\n'
   e=json.loads(self.b.read(STATE+'/acceptance.json'));e['worker_starts']+=1
   self.b.files[STATE+'/acceptance.json']=json.dumps(e).encode()
  self.b.wait=changed
  with self.assertRaises(ValueError):self.u.commit(True)
  self.assertFalse(self.b.exists(ROOT+'/enabled'))
 def test_commit_rechecks_fault_after_wait(self):
  self.prepared_trial()
  def changed():
   self.b.files[STATE+'/heartbeat']=b'2010';self.b.files[STATE+'/active.jsonl']=b'{"sample_ms":2000}\n';self.b.files[ROOT+'/disabled']=b'fault'
  self.b.wait=changed
  with self.assertRaises(ValueError):self.u.commit(True)
  self.assertFalse(self.b.exists(ROOT+'/enabled'))
 def test_stalled_rpm_cannot_commit(self):
  self.prepared_trial()
  def stopped():self.b.files[STATE+'/heartbeat']=b'2010'
  self.b.wait=stopped
  with self.assertRaises(ValueError):self.u.commit(True)
  self.assertFalse(self.b.exists(ROOT+'/enabled'))
 def test_stale_rpm_cannot_commit(self):
  self.prepared_trial();self.b.files[STATE+'/heartbeat']=b'9999'
  with self.assertRaises(ValueError):self.u.commit(True)
  self.assertFalse(self.b.exists(ROOT+'/enabled'))
 def test_small_snapshot_skew_accepted(self):
  self.prepared_trial();self.b.files[STATE+'/heartbeat']=b'990'
  self.u.commit(True)
 def test_future_dated_sample_rejected(self):
  self.prepared_trial();self.b.files[STATE+'/active.jsonl']=b'{"sample_ms":9999}\n'
  with self.assertRaises(ValueError):self.u.commit(True)
  self.assertFalse(self.b.exists(ROOT+'/enabled'))
 def test_partial_final_log_line_ignored(self):
  self.prepared_trial();self.b.files[STATE+'/active.jsonl']+=b'{"sample_ms":'
  self.u.commit(True)
  self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])
 def test_corrupt_saved_token_preserves_live_token(self):
  self.setup_stage();self.b.files[self.u.stage+'/saved-enabled']=b'partial'
  with self.assertRaises(ValueError):self.u.switch('v2')
  self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])
 def test_saved_token_synced_and_permanent_enable_never_removed(self):
  self.setup_stage();events=[]
  original_put=self.b.put;original_remove=self.b.remove;original_sync=self.b.sync
  def put(p,b,m):events.append(('put',p));original_put(p,b,m)
  def remove(p):events.append(('remove',p));original_remove(p)
  def sync():events.append(('sync',None));original_sync()
  self.b.put=put;self.b.remove=remove;self.b.sync=sync;self.u.switch('v2')
  saved=events.index(('put',self.u.stage+'/saved-enabled'))
  self.assertIn(('sync',None),events[saved+1:])
  self.assertNotIn(('remove',ROOT+'/enabled'),events)
  self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])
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
   try:self.u.arm(temporary_trial=True)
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
  for fn in (lambda:self.u.switch('v2'),lambda:self.u.arm(temporary_trial=True),self.u.restore):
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
 def test_complete_stage_resume_only_flushes(self):
  self.u.stage_files();before=dict(self.b.files);writes=self.b.writes
  with patch.object(self.u,'preflight',return_value={}):self.u.stage_files()
  self.assertEqual(self.b.files,before);self.assertEqual(self.b.writes,writes+1)
 def test_partial_stage_resume_refuses_without_changes(self):
  self.u.stage_files();del self.b.files[self.u.stage+'/v2/'+NAMES[0]]
  before=dict(self.b.files);writes=self.b.writes
  with patch.object(self.u,'preflight',return_value={}):
   with self.assertRaises(KeyError):self.u.stage_files()
  self.assertEqual(self.b.files,before);self.assertEqual(self.b.writes,writes)
class LocalRemote:
 def run(self,command,data=None):
  return subprocess.run(['/bin/sh','-c',command],input=data,capture_output=True,timeout=5)
class TargetFiles(unittest.TestCase):
 def test_packaged_sync_is_staged_once_and_changed_bytes_refused(self):
  with tempfile.TemporaryDirectory() as tmp:
   base=Path(tmp);support=base/'support';support.mkdir();body=b'#!/bin/sh\necho flushed\n';(support/'sync-qnx').write_bytes(body)
   (base/'sync-tool.json').write_text(json.dumps({'file':'support/sync-qnx','sha256':sha(body)}))
   self.assertEqual(sync_support(base),body)
   target=base/'target';target.mkdir();tool=target/'sync-qnx';backend=Target(LocalRemote(),base/'evidence',str(tool),sha(body),body)
   backend.sync();self.assertEqual(tool.read_bytes(),body);self.assertEqual(stat.S_IMODE(tool.stat().st_mode),0o700)
   first=tool.stat().st_mtime_ns;backend.sync();self.assertEqual(tool.stat().st_mtime_ns,first)
   tool.write_bytes(b'unknown');
   with self.assertRaises(ValueError):backend.sync()
   self.assertEqual(tool.read_bytes(),b'unknown')
   (support/'sync-qnx').write_bytes(b'changed')
   with self.assertRaises(ValueError):sync_support(base)
 def test_live_resident_has_no_terminal_status_until_stop(self):
  with tempfile.TemporaryDirectory() as tmp:
   backend=Target(LocalRemote(),Path(tmp))
   with patch.object(backend,'exists',side_effect=[False,False,True]),patch.object(backend,'read',return_value=b'STOPPED\n') as read,patch.object(backend,'run',return_value=b'CLEAN\n') as run:
    backend.stop()
   run.assert_called_once_with(ROOT+'/supra-resident-qnx --stop '+STATE)
   read.assert_called_once_with(STATE+'/resident.status')
 def test_explicit_sync_requires_matching_bytes_every_time(self):
  with tempfile.TemporaryDirectory() as tmp:
   base=Path(tmp);tool=base/"flush ' tool";tool.write_text('#!/bin/sh\necho flushed\n');tool.chmod(0o700)
   backend=Target(LocalRemote(),base/'evidence',str(tool),sha(tool.read_bytes()))
   backend.sync();tool.write_text('#!/bin/sh\nexit 0\n')
   with self.assertRaises(ValueError):backend.sync()
   rows=[json.loads(x) for x in (base/'evidence/commands.jsonl').read_text().splitlines()]
   self.assertEqual(sum(not r['command'].startswith('cat ') for r in rows),1)
   with self.assertRaises(ValueError):Target(LocalRemote(),base/'bad','relative','0'*64)
   with self.assertRaises(ValueError):Target(LocalRemote(),base/'bad',str(tool),None)
 def test_real_shell_backend_exclusive_write_replace_and_permissions(self):
  with tempfile.TemporaryDirectory() as tmp:
   base=Path(tmp);backend=Target(LocalRemote(),base/'evidence')
   # Quotes/spaces exercise the same shell quoting used by the actual runner.
   directory=str(base/"private ' upgrade");backend.mkdir(directory)
   a=directory+'/first';b=directory+'/second'
   payload=b'exact bytes\x00\n'
   backend.put(a,payload,0o700)
   self.assertEqual(backend.read(a),payload)
   self.assertEqual(stat.S_IMODE(Path(a).stat().st_mode),0o700)
   with self.assertRaises(ValueError):backend.put(a,b'overwrite',0o700)
   self.assertEqual(backend.read(a),payload)
   backend.put(b,b'old',0o600);backend.replace(a,b)
   self.assertFalse(backend.exists(a));self.assertEqual(backend.read(b),payload)
   backend.remove(b);self.assertFalse(backend.exists(b))
   records=[json.loads(x) for x in (base/'evidence/commands.jsonl').read_text().splitlines()]
   self.assertTrue(any(r['returncode']!=0 for r in records))
if __name__=='__main__':unittest.main()
