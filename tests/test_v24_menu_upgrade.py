"""Same real filesystem interruption matrix, new exact public2.1 menu contract."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import test_v23_menu_upgrade as prior
import v24_menu_upgrade as m
from v22_menu_install import PARENT
from test_v22_menu_install import Disk,Upgrade

class Tests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
  self.pkg=self.root/'package';self.pkg.mkdir();(self.pkg/'rollback').mkdir()
  baseline={};candidate={}
  for n in m.FILES:
   (self.pkg/n).write_bytes(('candidate-'+n).encode());(self.pkg/'rollback'/n).write_bytes(('original-'+n).encode())
   baseline[n]=m.sha((self.pkg/'rollback'/n).read_bytes());candidate[n]=m.sha((self.pkg/n).read_bytes())
  for name,value in [('BASELINE',baseline),('CANDIDATE',candidate)]:
   p=patch.object(m,name,value);p.start();self.addCleanup(p.stop)
  (self.pkg/'menu-install.json').write_text(json.dumps(dict(format='supra-v24-menu-upgrade-1',destination=m.DEST,baseline=baseline,sha256=candidate,instrumented=False)))
  self.count=0;self.fresh()
 def fresh(self):
  self.count+=1;self.b=Disk(self.root/str(self.count));self.b.p(m.DEST).mkdir(parents=True)
  for n in m.FILES:self.b.p(m.DEST+'/'+n).write_bytes((self.pkg/'rollback'/n).read_bytes())
  self.other=self.b.p(PARENT+'/Plugins/other');self.other.write_bytes(b'preserve')
  self.u=Upgrade();self.menu=m.MenuUpgrade(self.b,self.pkg,self.u);self.menu.runtime=lambda:None
 def prepare(self):self.menu.stage_files();self.u.inhibited=True;self.u.version='v2'
 # Reuse the proven fault matrix, executing the new transaction subclass.
 test_roundtrip=prior.Tests.test_roundtrip
 test_every_activation_cut_resumes_or_rolls_back=prior.Tests.test_every_activation_cut_resumes_or_rolls_back
 test_every_rollback_cut_resumes=prior.Tests.test_every_rollback_cut_resumes
 test_partial_stage_never_replaces_original=prior.Tests.test_partial_stage_never_replaces_original
 test_unknown_source_or_recovery_refused=prior.Tests.test_unknown_source_or_recovery_refused
 test_running_or_wrong_worker_refused=prior.Tests.test_running_or_wrong_worker_refused
 test_extra_file_and_symlink_refused=prior.Tests.test_extra_file_and_symlink_refused
 def test_changed_local_candidate_even_with_edited_manifest_is_refused(self):
  p=self.pkg/m.FILES[1];p.write_bytes(b'other XML')
  manifest=json.loads((self.pkg/'menu-install.json').read_text());manifest['sha256'][p.name]=m.sha(p.read_bytes())
  (self.pkg/'menu-install.json').write_text(json.dumps(manifest))
  with self.assertRaises(ValueError):m.load_package(self.pkg)
 def test_rehearsal_and_changed_recovery_refused(self):
  path=self.pkg/'menu-install.json';manifest=json.loads(path.read_text());manifest['instrumented']=True;path.write_text(json.dumps(manifest))
  with self.assertRaises(ValueError):m.load_package(self.pkg)
  manifest['instrumented']=False;path.write_text(json.dumps(manifest));(self.pkg/'rollback'/m.FILES[0]).write_bytes(b'unknown')
  with self.assertRaises(ValueError):m.load_package(self.pkg)
 def test_combined_worker_menu_and_rollback_order_on_real_host_files(self):
  import test_v24_upgrade as hud_fixture
  from v2_upgrade import Upgrade as HUDUpgrade,ROOT,STATE,TOKENS,MARK,NAMES
  fixture=hud_fixture.Tests();fixture.setUp();self.addCleanup(fixture.doCleanups)
  class Combined(Disk):
   readonly=True
   def read(s,p):return s.regular(p)
   def remove(s,p):s.change();s.p(p).unlink()
   def replace(s,a,b):s.change();s.p(a).replace(s.p(b))
   def run(s,c):return b'rdonly' if s.readonly else b'read/write'
   def stop(s):s.p(ROOT+'/last-resident.status').write_bytes(b'STOPPED\ncleanup_proven=true\n')
   def wait(s):
    s.p(STATE+'/heartbeat').write_bytes(b'2010');s.p(STATE+'/active.jsonl').write_bytes(b'{"sample_ms":2000}\n')
  b=Combined(self.root/'combined')
  for p,data in fixture.b.files.items():
   target=b.p(p);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
  b.p(m.DEST).mkdir(parents=True)
  for n in m.FILES:b.p(m.DEST+'/'+n).write_bytes((self.pkg/'rollback'/n).read_bytes())
  u=HUDUpgrade(b,fixture.kit);menu=m.MenuUpgrade(b,self.pkg,u);menu.runtime=lambda:None
  u.stage_files();menu.stage_files();u.freeze();u.switch('v2')
  with self.assertRaises(ValueError):u.activate(menu)
  self.assertEqual(b.read(ROOT+'/disabled'),MARK)
  menu.activate();u.activate(menu)
  self.assertEqual(b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(b.exists(ROOT+'/armed'))
  b.put(ROOT+'/disabled',MARK,0o600);before=b.read(ROOT+'/'+NAMES[1])
  with self.assertRaises(ValueError):u.restore(menu)
  self.assertEqual(b.read(ROOT+'/'+NAMES[1]),before)
  menu.rollback();u.restore(menu);menu.original(m.DEST);u.verify('v1')
  self.assertEqual(b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(b.exists(ROOT+'/disabled'))

if __name__=='__main__':unittest.main()
