"""Host filesystem failure cuts for the separate exact V2.2-menu replacement."""
import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import v23_menu_upgrade as m
from test_v22_menu_install import Disk,Upgrade
class Tests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
  self.pkg=self.root/'package';self.pkg.mkdir();(self.pkg/'rollback').mkdir()
  baseline={};candidate={}
  for n in m.FILES:
   (self.pkg/n).write_bytes(('candidate-'+n).encode());(self.pkg/'rollback'/n).write_bytes(('original-'+n).encode())
   baseline[n]=m.sha((self.pkg/'rollback'/n).read_bytes());candidate[n]=m.sha((self.pkg/n).read_bytes())
  for name,value in [('BASELINE',baseline),('PRODUCTION',candidate['libSupraV22Settings.so'])]:
   p=patch.object(m,name,value);p.start();self.addCleanup(p.stop)
  (self.pkg/'menu-install.json').write_text(json.dumps(dict(format='supra-v23-menu-upgrade-1',destination=m.DEST,baseline=baseline,sha256=candidate)))
  self.count=0;self.fresh()
 def fresh(self):
  self.count+=1;self.b=Disk(self.root/str(self.count));self.b.p(m.DEST).mkdir(parents=True)
  for n in m.FILES:self.b.p(m.DEST+'/'+n).write_bytes((self.pkg/'rollback'/n).read_bytes())
  self.other=self.b.p(m.PARENT+'/Plugins/other');self.other.write_bytes(b'preserve')
  self.u=Upgrade();self.menu=m.MenuUpgrade(self.b,self.pkg,self.u);self.menu.runtime=lambda:None
 def prepare(self):self.menu.stage_files();self.u.inhibited=True;self.u.version='v2'
 def test_roundtrip(self):
  self.menu.preflight();self.assertEqual(self.b.writes,0);self.prepare();self.menu.activate();self.menu.verify();self.menu.original(self.menu.backup);self.menu.rollback();self.menu.original(m.DEST);self.menu.exact(self.menu.retired);self.assertEqual(self.other.read_bytes(),b'preserve')
 def test_every_activation_cut_resumes_or_rolls_back(self):
  for cut in range(1,5):
   for rollback in (False,True):
    self.fresh();self.prepare();self.b.cut=self.b.writes+cut
    with self.assertRaises(OSError):self.menu.activate()
    self.b.cut=None
    if rollback:self.menu.rollback();self.menu.original(m.DEST)
    else:self.menu.activate();self.menu.exact(m.DEST);self.menu.rollback();self.menu.original(m.DEST)
 def test_every_rollback_cut_resumes(self):
  for cut in range(1,5):
   self.fresh();self.prepare();self.menu.activate();self.b.cut=self.b.writes+cut
   with self.assertRaises(OSError):self.menu.rollback()
   self.b.cut=None;self.menu.rollback();self.menu.original(m.DEST);self.menu.exact(self.menu.retired)
 def test_partial_stage_never_replaces_original(self):
  for cut in range(1,8):
   self.fresh();self.b.cut=self.b.writes+cut
   with self.assertRaises(OSError):self.menu.stage_files()
   self.b.cut=None;self.menu.original(m.DEST)
   if self.b.exists(self.menu.stage) and set(self.b.inventory(self.menu.stage))!=set(m.FILES):
    with self.assertRaises(ValueError):self.menu.stage_files()
 def test_unknown_source_or_recovery_refused(self):
  self.prepare();self.menu.activate();self.b.p(self.menu.backup+'/'+m.FILES[0]).write_bytes(b'unknown')
  writes=self.b.writes
  with self.assertRaises(ValueError):self.menu.rollback()
  self.assertEqual(self.b.writes,writes);self.menu.exact(m.DEST)
 def test_running_or_wrong_worker_refused(self):
  self.menu.stage_files()
  with self.assertRaises(ValueError):self.menu.activate()
  self.u.inhibited=True
  with self.assertRaises(ValueError):self.menu.activate()
  self.menu.original(m.DEST)
 def test_extra_file_and_symlink_refused(self):
  self.prepare();self.menu.activate();p=self.b.p(m.DEST+'/unknown');p.write_bytes(b'unknown')
  with self.assertRaises(ValueError):self.menu.rollback()
  p.unlink();p=self.b.p(m.DEST+'/'+m.FILES[0]);p.unlink();p.symlink_to(self.other)
  with self.assertRaises(ValueError):self.menu.rollback()
  self.assertEqual(self.other.read_bytes(),b'preserve')
 def test_changed_local_recovery_refused(self):
  (self.pkg/'rollback'/m.FILES[0]).write_bytes(b'unknown')
  with self.assertRaises(ValueError):m.load_package(self.pkg)
if __name__=='__main__':unittest.main()
