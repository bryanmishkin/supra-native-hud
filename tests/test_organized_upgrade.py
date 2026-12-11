"""Exact new contract with disclosed fixture bytes; no target access."""
import json
import unittest
from unittest.mock import patch
import test_v24_upgrade as previous
from v2_upgrade import Upgrade, ROOT, TOKENS, MARK, load
from organized_upgrade_settings import Settings
from organized_upgrade_contract import FORMAT, VERSION, PUBLIC_VERSION
from verify_installed_minimal_baseline import REVISION
from verify_installed_v241_handoff_baseline import PRESERVED


class Tests(previous.Tests):
    def setUp(self):
        super().setUp()
        self.baseline_patch.stop()
        self.m.update(format=FORMAT, baseline_version='2.4.4-minimal',
                      candidate_version=VERSION, public_baseline='2.2.0-candidate',
                      public_candidate=PUBLIC_VERSION, baseline_revision=REVISION,
                      menu_package='../menu-upgrade', settings_preserved=True,
                      permanent_startup_preserved=True,
                      preserved_components={n: d for n, d in PRESERVED.items() if n not in self.m['v2']})
        self.baseline_patch = patch('v2_upgrade.installed_minimal_contract',
                                    return_value=(self.m['v1'], self.m['paths']))
        self.baseline_patch.start()
        self.addCleanup(self.baseline_patch.stop)
        p = patch('v2_upgrade.ORGANIZED_CANDIDATES', dict(self.m['v2']))
        p.start()
        self.addCleanup(p.stop)
        self.b.regular = self.b.read
        (self.kit / 'manifest.json').write_text(json.dumps(self.m))
        self.u = Upgrade(self.b, self.kit)
        self.menu.u = self.u

    def test_all_eight_styles_and_absence_preserved_both_directions(self):
        initial = dict(self.b.files)
        for style in [None] + [('%d\n' % i).encode() for i in range(1, 9)]:
            with self.subTest(style=style):
                self.b.files = dict(initial)
                if style is not None:
                    self.b.files[ROOT + '/dashboard-style'] = style
                self.b.files[ROOT + '/minimal-display'] = b'original stored bytes\n'
                self.switched()
                self.u.activate(self.menu)
                Settings(self.u).verify()
                self.b.files[ROOT + '/dashboard-style'] = b'8\n'
                self.b.files[ROOT + '/minimal-display'] = b'later owner setting\n'
                self.b.files[ROOT + '/disabled'] = MARK
                self.u.restore(self.menu)
                self.u.verify('v1')
                self.assertEqual(self.b.read(ROOT + '/dashboard-style'), b'8\n')
                self.assertEqual(self.b.read(ROOT + '/minimal-display'), b'later owner setting\n')
                self.assertEqual(self.b.read(ROOT + '/enabled'), TOKENS['enabled'])

    def test_unknown_style_and_foreign_snapshot_refused(self):
        self.b.files[ROOT + '/dashboard-style'] = b'9\n'
        self.u.stage_files()
        self.u.freeze()
        before = self.b.writes
        with self.assertRaises(ValueError):
            self.u.switch('v2')
        self.assertEqual(self.b.writes, before)
        self.b.files[ROOT + '/dashboard-style'] = b'6\n'
        self.u.switch('v2')
        p = Settings(self.u).path
        m = json.loads(self.b.files[p]); m['kit_sha256'] = '0' * 64
        self.b.files[p] = json.dumps(m).encode()
        with self.assertRaises(ValueError):
            self.u.activate(self.menu)
        self.assertEqual(self.b.read(ROOT + '/disabled'), MARK)

    def test_saved_setting_change_blocks_initial_activation(self):
        self.switched()
        self.b.files[ROOT + '/shift-rpm'] = b'6400\n'
        before = self.b.writes
        with self.assertRaises(ValueError):
            self.u.activate(self.menu)
        self.assertEqual(self.b.writes, before)

    def test_historical_baseline_label_is_rejected(self):
        self.m['baseline_revision'] = 'handoff-20261209'
        (self.kit / 'manifest.json').write_text(json.dumps(self.m))
        with self.assertRaises(ValueError):
            load(self.kit)


if __name__ == '__main__':
    unittest.main()
