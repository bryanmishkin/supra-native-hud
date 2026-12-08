"""Permanent upgrades, exact companion verification and every mutation boundary.

Executes production Upgrade/MenuUpgrade with a disclosed in-memory filesystem.
Cuts model command failures/lost replies, not QNX filesystem power-loss behavior.
"""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import test_v23_upgrade as fixtures
import v23_menu_upgrade as menus
import v22_menu_install as menu_base
from v2_upgrade import ROOT, TOKENS, MARK, NAMES, sha


class PermanentStartup(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.V23Tests()
        self.fixture.setUp(); self.addCleanup(self.fixture.doCleanups)
        self.u, self.b, self.kit = self.fixture.u, self.fixture.b, self.fixture.kit
        self.b.regular = self.b.read
        self.readonly = True
        self.b.run = lambda command: (b'rdonly' if self.readonly else b'rw') if command == 'df -g /fs/sda0' else self.fail(command)
        def inventory(path):
            prefix = path + '/'
            return [p[len(prefix):] for p in self.b.files if p.startswith(prefix) and '/' not in p[len(prefix):]]
        self.b.inventory = inventory
        def move(a, b):
            self.b.mutation(); self.assertNotIn(b, self.b.files)
            found = {p: v for p, v in self.b.files.items() if p == a or p.startswith(a+'/')}
            self.assertTrue(found)
            for p, v in found.items(): self.b.files[b+p[len(a):]] = v; del self.b.files[p]
        self.b.move_absent = move
        package = self.kit/'menu'; package.mkdir(); (package/'rollback').mkdir()
        old, new = {}, {}
        for n in menus.FILES:
            a, b = ('old-'+n).encode(), ('new-'+n).encode()
            (package/'rollback'/n).write_bytes(a); (package/n).write_bytes(b)
            old[n], new[n] = sha(a), sha(b)
        for module, name, value in ((menus, 'BASELINE', old), (menus, 'PRODUCTION', new['libSupraV22Settings.so']),
                                    (menu_base, 'HMI', sha(b'hmi')), (menu_base, 'FRAMEWORK', sha(b'framework'))):
            p = patch.object(module, name, value); p.start(); self.addCleanup(p.stop)
        (package/'menu-install.json').write_text(json.dumps(dict(format='supra-v23-menu-upgrade-1',
            destination=menus.DEST, baseline=old, sha256=new)))
        self.menu = menus.MenuUpgrade(self.b, package, self.u)
        self.b.files['/opt/hmi/ID5/bin/HmiMain3D'] = b'hmi'
        self.b.files['/opt/hmi/ID5/lib/libAppFramework.A.so'] = b'framework'
        self.b.files[menus.DEST] = None; self.b.files[self.menu.backup] = None
        for n in menus.FILES:
            self.b.files[menus.DEST+'/'+n] = (package/n).read_bytes()
            self.b.files[self.menu.backup+'/'+n] = (package/'rollback'/n).read_bytes()
        self.u.stage_files(); self.u.freeze()

    def check_enabled(self):
        self.assertEqual(self.b.read(ROOT+'/enabled'), TOKENS['enabled'])
        self.assertFalse(self.b.exists(ROOT+'/armed'))

    def test_upgrade_keeps_permanent_setting_without_a_later_commit(self):
        events = []; remove = self.b.remove; put = self.b.put
        self.b.remove = lambda p: (events.append(('remove', p)), remove(p))[-1]
        self.b.put = lambda p, data, mode: (events.append(('put', p)), put(p, data, mode))[-1]
        self.u.switch('v2'); self.check_enabled()
        self.assertEqual(self.b.read(ROOT+'/disabled'), MARK)
        result = self.u.activate(self.menu)
        self.check_enabled(); self.assertFalse(self.b.exists(ROOT+'/disabled'))
        self.assertTrue(result['permanent_startup_preserved'])
        self.assertFalse(result['runtime_verified'])
        self.assertNotIn(('put', ROOT+'/enabled'), events)
        self.assertNotIn(('remove', ROOT+'/enabled'), events)
        self.assertTrue(self.u.activate(self.menu)['already_activated'])

    def test_old_arm_command_cannot_downgrade_a_permanent_upgrade(self):
        self.u.switch('v2'); before = dict(self.b.files); writes = self.b.writes
        with self.assertRaisesRegex(ValueError, 'explicit opt-in'): self.u.arm()
        self.assertEqual(self.b.files, before); self.assertEqual(self.b.writes, writes)

    def test_companion_runtime_backup_and_readonly_required(self):
        self.u.switch('v2')
        with self.assertRaises(ValueError): self.u.activate()
        for path in (menus.DEST+'/'+menus.FILES[0], self.menu.backup+'/'+menus.FILES[0],
                     '/opt/hmi/ID5/lib/libAppFramework.A.so'):
            original = self.b.files[path]; self.b.files[path] = b'changed'; writes = self.b.writes
            with self.subTest(path=path), self.assertRaises(ValueError): self.u.activate(self.menu)
            self.assertEqual(self.b.writes, writes); self.check_enabled()
            self.assertEqual(self.b.read(ROOT+'/disabled'), MARK); self.b.files[path] = original
        self.readonly = False
        with self.assertRaises(ValueError): self.u.activate(self.menu)
        self.assertEqual(self.b.read(ROOT+'/disabled'), MARK)

    def test_absent_changed_or_unbacked_enable_is_never_created_by_activate(self):
        self.u.switch('v2'); baseline = dict(self.b.files)
        for path, value in ((ROOT+'/enabled', None), (ROOT+'/enabled', b'unknown'),
                            (self.u.stage+'/saved-enabled', b'unknown'), (ROOT+'/armed', TOKENS['armed'])):
            self.b.files = dict(baseline)
            if value is None: del self.b.files[path]
            else: self.b.files[path] = value
            before = dict(self.b.files); writes = self.b.writes
            with self.assertRaises((ValueError, KeyError)): self.u.activate(self.menu)
            self.assertEqual(self.b.files, before); self.assertEqual(self.b.writes, writes)

    def test_new_fault_during_flush_is_not_removed(self):
        self.u.switch('v2')
        sync = self.b.sync
        def fault(): sync(); self.b.files[ROOT+'/disabled'] = b'new fault'
        self.b.sync = fault
        with self.assertRaises(ValueError): self.u.activate(self.menu)
        self.assertEqual(self.b.read(ROOT+'/disabled'), b'new fault'); self.check_enabled()

    def failure_matrix(self, operation, finish):
        initial = dict(self.b.files); methods = ('put', 'remove', 'replace', 'sync', 'move_absent')
        originals = {name: getattr(self.b, name) for name in methods}
        # Count actual production mutation calls, then inject on both sides.
        self.b.writes = 0; operation(); count = self.b.writes
        self.assertGreater(count, 0)
        for when in ('before', 'after'):
            for cut in range(1, count+1):
                with self.subTest(when=when, cut=cut):
                    self.b.files = dict(initial); self.b.writes = 0
                    self.b.fail_at = cut if when == 'before' else None
                    for name, original in originals.items():
                        def wrapped(*args, original=original):
                            result = original(*args)
                            if when == 'after' and self.b.writes == cut: raise OSError('lost successful reply')
                            return result
                        setattr(self.b, name, wrapped)
                    try:
                        with self.assertRaises(OSError): operation()
                    finally:
                        self.b.fail_at = None
                        for name, original in originals.items(): setattr(self.b, name, original)
                    self.check_enabled()
                    finish()
                    self.check_enabled(); self.assertFalse(self.b.exists(ROOT+'/disabled'))
        self.mutation_cuts = count*2
        return self.mutation_cuts

    def test_every_switch_and_activation_cut_preserves_enable_and_resumes(self):
        def operation(): self.u.switch('v2'); self.u.activate(self.menu)
        def finish():
            if self.b.exists(ROOT+'/disabled'): self.u.switch('v2')
            self.u.activate(self.menu); self.u.verify('v2'); self.menu.verify()
        self.failure_matrix(operation, finish)

    def test_every_combined_rollback_cut_preserves_enable_and_restores_both(self):
        self.u.switch('v2')
        def operation(): self.menu.rollback(); self.u.restore()
        def finish():
            if self.b.exists(ROOT+'/disabled'): self.menu.rollback(); self.u.restore()
            # A lost final reply can leave an already completed restoration.
            self.u.verify('v1'); self.menu.original(menus.DEST)
        self.failure_matrix(operation, finish)

    def test_real_shell_upgrade_keeps_enabled_inode_and_bytes(self):
        # Real host file creation/rename/flush through the same shell backend.
        # Only the two-binary core is exercised here; the complete V2.3 menu
        # checks above execute separately with the disclosed model filesystem.
        import v2_upgrade
        from test_v2_upgrade import LocalRemote
        live = self.kit/'live'; live.mkdir(mode=0o700)
        stage = live/'stage'; stage.mkdir(mode=0o700)
        manifest = (self.kit/'manifest.json').read_bytes()
        (stage/'manifest.json').write_bytes(manifest)
        for version in ('v1', 'v2'):
            (stage/version).mkdir()
            for name in NAMES:
                data = (self.kit/version/name).read_bytes(); (stage/version/name).write_bytes(data)
                if version == 'v1': (live/name).write_bytes(data)
        (live/'disabled').write_bytes(MARK); (live/'enabled').write_bytes(TOKENS['enabled'])
        (live/'enabled').chmod(0o600)
        before = (live/'enabled').stat()
        backend = v2_upgrade.Target(LocalRemote(), self.kit/'shell-evidence')
        u = v2_upgrade.Upgrade.__new__(v2_upgrade.Upgrade)
        u.b = backend; u.kit = self.kit; u.stage = str(stage)
        u.m = dict(self.u.m, format='supra-v2-upgrade-1',
                   paths={name: str(live/name) for name in NAMES})
        with patch.object(v2_upgrade, 'ROOT', str(live)):
            u.switch('v2')
            self.assertTrue((live/'disabled').exists())
            u.activate(); self.assertTrue(u.activate()['already_activated'])
        after = (live/'enabled').stat()
        self.assertEqual((before.st_ino, before.st_mtime_ns, before.st_mode),
                         (after.st_ino, after.st_mtime_ns, after.st_mode))
        self.assertEqual((live/'enabled').read_bytes(), TOKENS['enabled'])
        self.assertFalse((live/'armed').exists()); self.assertFalse((live/'disabled').exists())
        for name in NAMES: self.assertEqual((live/name).read_bytes(), (self.kit/'v2'/name).read_bytes())


if __name__ == '__main__': unittest.main()
