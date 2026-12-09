"""Refusal controls against a real prepared package (RAMP_UPGRADE_KIT)."""
import json,os,shutil,tempfile,unittest
from pathlib import Path
from v2_upgrade import load,sha,NAMES
from ramp_menu_upgrade import load_package,FILES

@unittest.skipUnless(os.getenv('RAMP_UPGRADE_KIT'),'Set RAMP_UPGRADE_KIT for exact-artifact controls')
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.kit=Path(self.temp.name)/'kit';shutil.copytree(os.environ['RAMP_UPGRADE_KIT'],self.kit)
        self.hud=self.kit/'hud-upgrade';self.menu=self.kit/'menu-upgrade'
    def edit(self,p,key,value):
        m=json.loads(p.read_text());m[key]=value;p.write_text(json.dumps(m))
    def test_valid_exact_pair(self):load(self.hud);load_package(self.menu)
    def test_older_worker_even_with_consistent_manifest_refused(self):
        p=self.hud/'v2'/NAMES[1];p.write_bytes((self.hud/'v1'/NAMES[1]).read_bytes())
        m=json.loads((self.hud/'manifest.json').read_text());m['v2'][NAMES[1]]=sha(p.read_bytes());(self.hud/'manifest.json').write_text(json.dumps(m))
        with self.assertRaises(ValueError):load(self.hud)
    def test_unknown_baseline_refused(self):
        p=self.hud/'manifest.json';m=json.loads(p.read_text());m['v1'][NAMES[1]]='0'*64;p.write_text(json.dumps(m))
        with self.assertRaises(ValueError):load(self.hud)
    def test_changed_supervisor_refused(self):
        p=self.hud/'manifest.json';m=json.loads(p.read_text());m['v2'][NAMES[0]]='0'*64;p.write_text(json.dumps(m))
        with self.assertRaises(ValueError):load(self.hud)
    def test_altered_rollback_input_refused(self):
        (self.hud/'v1'/NAMES[1]).write_bytes(b'partial')
        with self.assertRaises(ValueError):load(self.hud)
    def test_changed_menu_even_with_consistent_manifest_refused(self):
        p=self.menu/FILES[1];p.write_bytes(b'other menu');m=json.loads((self.menu/'menu-install.json').read_text());m['sha256'][FILES[1]]=sha(p.read_bytes());(self.menu/'menu-install.json').write_text(json.dumps(m))
        with self.assertRaises(ValueError):load_package(self.menu)
    def test_unknown_rollback_menu_refused(self):
        (self.menu/'rollback'/FILES[0]).write_bytes(b'partial')
        with self.assertRaises(ValueError):load_package(self.menu)
    def test_menu_symlink_refused_even_to_matching_bytes(self):
        p=self.menu/FILES[0];p.unlink();p.symlink_to(self.menu/'rollback'/FILES[0])
        with self.assertRaises(ValueError):load_package(self.menu)
    def test_instrumented_menu_refused(self):
        self.edit(self.menu/'menu-install.json','instrumented',True)
        with self.assertRaises(ValueError):load_package(self.menu)

if __name__=='__main__':unittest.main()
