"""Refusal controls against a real prepared package (RAMP_UPGRADE_KIT)."""
import json,os,shutil,tempfile,unittest
from pathlib import Path
from v2_upgrade import load,sha,NAMES
from ramp_menu_upgrade import load_package,FILES
from verify_installed_v241_handoff_baseline import REVISION,PRESERVED
from verify_installed_v241_baseline import contract as released_contract

@unittest.skipUnless(os.getenv('RAMP_UPGRADE_KIT'),'Set RAMP_UPGRADE_KIT for exact-artifact controls')
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.kit=Path(self.temp.name)/'kit';shutil.copytree(os.environ['RAMP_UPGRADE_KIT'],self.kit)
        self.hud=self.kit/'hud-upgrade';self.menu=self.kit/'menu-upgrade'
    def edit(self,p,key,value):
        m=json.loads(p.read_text());m[key]=value;p.write_text(json.dumps(m))
    def test_valid_exact_pair(self):load(self.hud);load_package(self.menu)
    def test_repair_is_pinned_in_both_directions(self):
        m=load(self.hud)
        self.assertEqual(m['baseline_revision'],REVISION)
        self.assertEqual(m['preserved_components'],PRESERVED)
        for n,h in PRESERVED.items():self.assertEqual(m['v1'][n],h)
        self.assertEqual(m['v2'][NAMES[0]],PRESERVED[NAMES[0]])
    def test_removed_revision_cannot_relabel_repaired_bytes_as_old_baseline(self):
        p=self.hud/'manifest.json';m=json.loads(p.read_text());m.pop('baseline_revision');p.write_text(json.dumps(m))
        with self.assertRaises(ValueError):load(self.hud)
    def test_unknown_repair_revision_refused(self):
        self.edit(self.hud/'manifest.json','baseline_revision','unreviewed-repair')
        with self.assertRaises(ValueError):load(self.hud)
    def test_old_supervisor_cannot_be_rollback_or_candidate(self):
        old,_=released_contract();p=self.hud/'manifest.json';original=p.read_text()
        for version in ('v1','v2'):
            m=json.loads(original);m[version][NAMES[0]]=old[NAMES[0]];p.write_text(json.dumps(m))
            with self.assertRaises(ValueError):load(self.hud)
    def test_old_hook_cannot_be_rollback_even_if_preservation_claim_is_rewritten(self):
        old,_=released_contract();p=self.hud/'manifest.json';m=json.loads(p.read_text());n='libsupra-navigation-handoff-experimental.so'
        m['v1'][n]=old[n];m['preserved_components'][n]=old[n];p.write_text(json.dumps(m))
        with self.assertRaises(ValueError):load(self.hud)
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
