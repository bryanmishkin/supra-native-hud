"""Minimal settings/startup/rollback checks on disclosed host fixture bytes."""
import json,unittest
from unittest.mock import patch
import test_v24_upgrade as previous
from v2_upgrade import Upgrade,load,ROOT,NAMES,TOKENS,MARK
from minimal_upgrade_settings import Settings

class Tests(previous.Tests):
    def setUp(self):
        super().setUp();self.baseline_patch.stop()
        self.m.update(format='supra-minimal-upgrade-1',baseline_version='2.4.1',candidate_version='2.4.4-minimal',public_baseline='2.1.1',public_candidate='2.2.0-candidate')
        self.baseline_patch=patch('v2_upgrade.installed_handoff_contract',return_value=(self.m['v1'],self.m['paths']))
        self.baseline_patch.start();self.addCleanup(self.baseline_patch.stop)
        p=patch('v2_upgrade.MINIMAL_CANDIDATES',dict(self.m['v2']));p.start();self.addCleanup(p.stop)
        from v2_upgrade import HANDOFF_REVISION,HANDOFF_PRESERVED
        self.m.update(baseline_revision=HANDOFF_REVISION,preserved_components={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},menu_package='../menu-upgrade',settings_preserved=True,permanent_startup_preserved=True)
        self.b.regular=self.b.read
        (self.kit/'manifest.json').write_text(json.dumps(self.m));self.u=Upgrade(self.b,self.kit);self.menu.u=self.u
    def test_rolls_back_unsupported_style_retaining_later_preferences(self):
        self.b.files[ROOT+'/dashboard-style']=b'3\n';self.switched();self.u.activate(self.menu)
        self.b.files.update({ROOT+'/dashboard-style':b'4\n',ROOT+'/tach-color':b'8\n',ROOT+'/minimal-display':b'user minimal settings retained\n',ROOT+'/shift-rpm':b'6500\n',ROOT+'/disabled':MARK})
        self.u.restore(self.menu)
        self.assertEqual(self.b.read(ROOT+'/dashboard-style'),b'3\n')
        self.assertEqual(self.b.read(ROOT+'/minimal-display'),b'user minimal settings retained\n');self.assertEqual(self.b.read(ROOT+'/tach-color'),b'8\n');self.assertEqual(self.b.read(ROOT+'/shift-rpm'),b'6500\n')
        self.assertEqual(self.b.read(self.u.stage+'/selected-new-style'),b'4\n');self.u.verify('v1')
    def test_originally_absent_style_is_removed_for_new_view(self):
        self.switched();self.b.files[ROOT+'/dashboard-style']=b'8\n';self.u.restore(self.menu)
        self.assertFalse(self.b.exists(ROOT+'/dashboard-style'))
    def test_compatible_later_style_is_preserved(self):
        self.b.files[ROOT+'/dashboard-style']=b'1\n';self.switched();self.b.files[ROOT+'/dashboard-style']=b'2\n'
        self.u.restore(self.menu);self.assertEqual(self.b.read(ROOT+'/dashboard-style'),b'2\n')
    def test_unknown_style_blocks_upgrade_before_worker_write(self):
        self.b.files[ROOT+'/dashboard-style']=b'4\n';self.u.stage_files();self.u.freeze();writes=self.b.writes
        with self.assertRaises(ValueError):self.u.switch('v2')
        self.assertEqual(writes,self.b.writes);self.u.verify('v1')
    def test_setting_change_blocks_initial_activation(self):
        self.switched();self.b.files[ROOT+'/shift-rpm']=b'6400\n';writes=self.b.writes
        with self.assertRaises(ValueError):self.u.activate(self.menu)
        self.assertEqual(writes,self.b.writes);self.assertEqual(self.b.read(ROOT+'/disabled'),MARK)
    def test_incompatible_or_partial_rollback_state_is_refused(self):
        self.switched();self.b.files[ROOT+'/dashboard-style']=b'9\n';writes=self.b.writes
        with self.assertRaises(ValueError):self.u.restore(self.menu)
        self.assertEqual(writes,self.b.writes);self.u.verify('v2')
        self.b.files[ROOT+'/dashboard-style']=b'4\n';self.b.files[Settings(self.u).path]=b'{'
        with self.assertRaises(ValueError):self.u.restore(self.menu)
        self.u.verify('v2');self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled'])
    def test_tampered_or_foreign_snapshot_refused(self):
        self.switched();p=Settings(self.u).path;m=json.loads(self.b.files[p]);m['kit_sha256']='0'*64
        self.b.files[p]=json.dumps(m).encode()
        with self.assertRaises(ValueError):self.u.activate(self.menu)
        self.assertEqual(self.b.read(ROOT+'/disabled'),MARK)
    def test_current_preferences_verified_readonly(self):
        self.switched();before=self.b.writes;self.assertTrue(Settings(self.u).verify()['settings_unchanged']);self.assertEqual(before,self.b.writes)
    def test_complete_switch_and_restore_failure_cuts(self):
        self.b.files[ROOT+'/dashboard-style']=b'3\n';self.u.stage_files();self.u.freeze();initial=dict(self.b.files)
        originals={n:getattr(self.b,n) for n in ('put','replace','remove','sync')}
        for branch in ('forward','rollback'):
            self.b.files=dict(initial);self.b.writes=0
            if branch=='rollback':self.u.switch('v2');self.b.files[ROOT+'/dashboard-style']=b'4\n'
            start=dict(self.b.files)
            operation=(lambda:(self.u.switch('v2'),self.u.activate(self.menu))) if branch=='forward' else lambda:self.u.restore(self.menu)
            self.b.writes=0;operation();count=self.b.writes
            for when in ('before','after'):
                for cut in range(1,count+1):
                    with self.subTest(branch=branch,when=when,cut=cut):
                        self.b.files=dict(start);self.b.writes=0;self.b.fail_at=cut if when=='before' else None
                        for n,fn in originals.items():
                            def wrapped(*args,fn=fn):
                                result=fn(*args)
                                if when=='after' and self.b.writes==cut:raise OSError('lost reply')
                                return result
                            setattr(self.b,n,wrapped)
                        with self.assertRaises(OSError):operation()
                        self.assertEqual(self.b.read(ROOT+'/enabled'),TOKENS['enabled']);self.assertFalse(self.b.exists(ROOT+'/armed'))
                        self.b.fail_at=None
                        for n,fn in originals.items():setattr(self.b,n,fn)
                        if branch=='forward':
                            if self.b.exists(ROOT+'/disabled'):self.u.switch('v2')
                            self.u.activate(self.menu);self.u.verify('v2')
                        elif self.b.exists(ROOT+'/disabled'):self.u.restore(self.menu)
                        if branch=='rollback':self.u.verify('v1');self.assertEqual(self.b.read(ROOT+'/dashboard-style'),b'3\n')
                        self.assertFalse(self.b.exists(ROOT+'/disabled'))

if __name__=='__main__':unittest.main()
