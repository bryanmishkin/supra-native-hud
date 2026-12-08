"""Actual local filesystem transaction, fault cuts and refusal controls; no car."""
import json,os,sys,tempfile,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import v22_menu_install as m

class Disk:
    def __init__(self,root): self.root=root; self.writes=0; self.cut=None
    def p(self,s): return self.root/s.lstrip('/')
    def change(self):
        self.writes+=1
        if self.writes==self.cut: raise OSError('Injected interruption before filesystem operation')
    def exists(self,s): return self.p(s).exists() or self.p(s).is_symlink()
    def regular(self,s):
        p=self.p(s)
        if not p.is_file() or p.is_symlink(): raise ValueError('Not an owned regular file')
        return p.read_bytes()
    def inventory(self,s):
        p=self.p(s)
        if not p.is_dir() or p.is_symlink(): raise ValueError('Not an owned directory')
        return [x.name for x in p.iterdir()]
    def parent_evidence(self): return b'LOCAL HOST REHEARSAL ONLY'
    def mkdir(self,s): self.change(); self.p(s).mkdir(mode=0o755)
    def put(self,s,data,mode):
        self.change()
        with self.p(s).open('xb') as f: f.write(data)
        self.p(s).chmod(mode)
    def sync(self): self.change()
    def move_absent(self,a,b):
        self.change()
        if self.exists(b): raise ValueError('Destination exists')
        self.p(a).rename(self.p(b))

class Upgrade:
    def __init__(self): self.version='v1'; self.inhibited=False
    def verify(self,v,mixed=False):
        if not mixed and self.version!=v: raise ValueError('Wrong installed HUD version')
    def disabled(self):
        if not self.inhibited: raise ValueError('Not cleanly stopped and inhibited')

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.package=self.root/'package'; self.package.mkdir()
        for n in m.FILES: (self.package/n).write_bytes(('fake-local-fixture-'+n).encode())
        self.manifest=dict(format='supra-v22-menu-1',destination=m.DEST,sha256={n:m.sha((self.package/n).read_bytes()) for n in m.FILES})
        (self.package/'menu-install.json').write_text(json.dumps(self.manifest))
        self.fakehash=patch.object(m,'PRODUCTION',self.manifest['sha256']['libSupraV22Settings.so']); self.fakehash.start(); self.addCleanup(self.fakehash.stop)
        self.b=Disk(self.root/'target'); self.b.p(m.PARENT+'/Plugins/Factory').mkdir(parents=True)
        self.factory=self.b.p(m.PARENT+'/Plugins/Factory/original'); self.factory.write_bytes(b'preserve factory')
        self.u=Upgrade(); self.menu=m.Menu(self.b,self.package,self.u)
        self.menu.runtime=lambda: None  # No proprietary runtime in host test.
    def activate(self):
        self.menu.stage_files(); self.u.version='v2'; self.u.inhibited=True; self.menu.activate()
    def test_install_and_rollback_exact_owned_directory(self):
        self.assertEqual(self.menu.preflight(),b'LOCAL HOST REHEARSAL ONLY'); self.assertEqual(self.b.writes,0)
        self.activate(); self.menu.exact(m.DEST); self.menu.rollback()
        self.assertFalse(self.b.exists(m.DEST)); self.menu.exact(self.menu.retired)
        self.assertEqual(self.factory.read_bytes(),b'preserve factory')
    def test_partial_stage_never_discovered_or_silently_repaired(self):
        for cut in range(1,8):
            with self.subTest(cut=cut):
                self.b.cut=self.b.writes+cut
                try:self.menu.stage_files()
                except OSError:pass
                self.assertFalse(self.b.exists(m.DEST))
                self.b.cut=None
                if self.b.exists(self.menu.stage):
                    if set(self.b.inventory(self.menu.stage))!=set(m.FILES):
                        with self.assertRaises(ValueError):self.menu.stage_files()
                    # Remove only this synthetic test sandbox between fault cuts.
                    import shutil; shutil.rmtree(self.b.p(self.menu.stage))
    def test_missing_plugins_parent_created_and_empty_parent_retained_on_rollback(self):
        self.factory.unlink(); self.factory.parent.rmdir(); self.b.p(m.PARENT+'/Plugins').rmdir()
        self.activate(); self.menu.exact(m.DEST); self.menu.rollback()
        self.assertEqual(self.b.inventory(m.PARENT+'/Plugins'),[])
    def test_interrupted_parent_creation_can_resume_without_partial_plugin(self):
        self.factory.unlink(); self.factory.parent.rmdir(); self.b.p(m.PARENT+'/Plugins').rmdir()
        self.menu.stage_files(); self.u.version='v2'; self.u.inhibited=True
        self.b.cut=self.b.writes+2
        with self.assertRaises(OSError):self.menu.activate()
        self.assertEqual(self.b.inventory(m.PARENT+'/Plugins'),[])
        self.b.cut=None; self.menu.activate(); self.menu.exact(m.DEST)
    def test_activation_cut_before_and_after_rename_is_recoverable(self):
        self.menu.stage_files(); self.u.version='v2'; self.u.inhibited=True
        self.b.cut=self.b.writes+1
        with self.assertRaises(OSError):self.menu.activate()
        self.assertFalse(self.b.exists(m.DEST)); self.menu.exact(self.menu.stage)
        self.b.cut=self.b.writes+2
        with self.assertRaises(OSError):self.menu.activate()
        self.menu.exact(m.DEST); self.b.cut=None; self.menu.activate(); self.menu.rollback()
    def test_rollback_after_rename_interruption_can_resume(self):
        self.activate(); self.b.cut=self.b.writes+2
        with self.assertRaises(OSError):self.menu.rollback()
        self.assertFalse(self.b.exists(m.DEST)); self.b.cut=None; self.menu.rollback()
    def test_unknown_destination_and_partial_stage_preserved(self):
        self.b.p(m.DEST).mkdir(); (self.b.p(m.DEST)/'unknown').write_bytes(b'x')
        with self.assertRaises(ValueError):self.menu.stage_files()
        self.assertEqual(self.b.writes,0)
    def test_extra_or_changed_file_prevents_rollback(self):
        self.activate(); extra=self.b.p(m.DEST)/'unowned'; extra.write_bytes(b'x')
        with self.assertRaises(ValueError):self.menu.rollback()
        extra.unlink(); file=self.b.p(m.DEST)/m.FILES[0]; file.write_bytes(b'changed')
        with self.assertRaises(ValueError):self.menu.rollback()
        self.assertTrue(self.b.exists(m.DEST))
    def test_symlink_cannot_be_treated_as_owned_file(self):
        self.activate(); file=self.b.p(m.DEST)/m.FILES[0]; file.unlink(); file.symlink_to(self.factory)
        with self.assertRaises(ValueError):self.menu.rollback()
        self.assertEqual(self.factory.read_bytes(),b'preserve factory')
    def test_fault_or_running_worker_cannot_activate(self):
        self.menu.stage_files(); self.u.version='v2'
        with self.assertRaises(ValueError):self.menu.activate()
        self.assertFalse(self.b.exists(m.DEST))
    def test_baseline_cannot_activate_even_if_inhibited(self):
        self.menu.stage_files(); self.u.inhibited=True
        with self.assertRaises(ValueError):self.menu.activate()
    def test_changed_local_package_and_wrong_library_refused(self):
        (self.package/m.FILES[0]).write_bytes(b'changed')
        with self.assertRaises(ValueError):m.load_package(self.package)
        self.fakehash.stop()
        with self.assertRaises(ValueError):m.load_package(self.package)

class ShellTests(unittest.TestCase):
    def test_real_shell_inventory_exclusive_write_and_rename(self):
        class Remote:
            def run(self,command,data=None):return subprocess.run(['/bin/sh','-c',command],input=data,capture_output=True)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);b=m.MenuTarget(Remote(),p/'evidence'); stage=str(p/'new'); live=str(p/'live')
            b.mkdir(stage);b.put(stage+'/a',b'original',0o644)
            self.assertEqual(b.inventory(stage),['a']);self.assertEqual(b.regular(stage+'/a'),b'original')
            with self.assertRaises(ValueError):b.put(stage+'/a',b'replace',0o644)
            b.move_absent(stage,live);self.assertFalse(b.exists(stage))
            b.mkdir(stage)
            with self.assertRaises(ValueError):b.move_absent(stage,live)
            self.assertEqual(b.regular(live+'/a'),b'original')
            (p/'link').symlink_to(p/'live/a')
            with self.assertRaises(ValueError):b.regular(str(p/'link'))

if __name__=='__main__':unittest.main()
