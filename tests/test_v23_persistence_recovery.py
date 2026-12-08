"""Recovery refuses faults/unknown outcomes and never fabricates radio evidence."""
import sys
import unittest
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from v23_persistence_recovery import Recovery, HELPER, HELPER_SHA, ROOT, STATE, TOKENS
from v2_upgrade import Upgrade
import json


class Backend:
    def __init__(self):
        self.files = {ROOT + '/consumed': TOKENS['consumed'], HELPER: b'pinned'}
        for role in ('nav', 'hmi'):
            self.files[ROOT + '/last-gate-' + role + '.status'] = (
                'role=' + role + '\npid=123\nevent=not-armed-or-enabled\n').encode()
        self.calls = []
        self.outcome = 'ok'
        self.processes = b'123 factory\n'
        self.verify_fault = False

    def exists(self, p): return p in self.files
    def regular(self, p): return self.files[p]
    def run(self, command):
        self.calls.append(command)
        if command == 'uname -a': return b'QNX hu-omap 6.5.0'
        if command == 'df -g /fs/sda0': return b'rdonly'
        if command == 'pidin ar': return self.processes
        if command == HELPER + ' commit':
            if self.outcome == 'partial':
                self.files[ROOT + '/enabled'] = b'SUPRA-'
                raise OSError('partial write')
            self.files[ROOT + '/enabled'] = TOKENS['enabled']
            if self.outcome == 'lost_reply': raise OSError('connection lost after durable write')
            return b'STATE_SAVED\n'
        raise AssertionError(command)


class Tests(unittest.TestCase):
    def setUp(self):
        self.b = Backend()
        self.identity_ok = True
        def exact(*args):
            if not self.identity_ok: raise ValueError('identity mismatch')
        self.r = Recovery(self.b, SimpleNamespace(verify=exact, staged=exact),
                          SimpleNamespace(verify=exact, original=exact, backup='backup'))
        self.patch = patch('v23_persistence_recovery.sha', return_value=HELPER_SHA)
        self.patch.start(); self.addCleanup(self.patch.stop)

    def test_inspection_never_writes(self):
        self.assertTrue(self.r.inspect()['dormant_missing_enable_verified'])
        self.assertNotIn(HELPER + ' commit', self.b.calls)

    def test_explicit_acceptance_and_identities_required(self):
        with self.assertRaises(ValueError): self.r.enable(False)
        self.identity_ok = False
        with self.assertRaises(ValueError): self.r.enable(True)
        self.assertNotIn(HELPER + ' commit', self.b.calls)

    def test_dormant_commit_changes_only_enable(self):
        before = dict(self.b.files)
        result = self.r.enable(True)
        self.assertTrue(result['persistent_enable_verified'])
        self.assertFalse(result['runtime_verified'])
        self.assertEqual(self.b.files, dict(before, **{ROOT + '/enabled': TOKENS['enabled']}))

    def test_fault_pending_trial_and_unknown_tokens_refused(self):
        for path, value in ((ROOT + '/disabled', b'fault'), (ROOT + '/armed', TOKENS['armed']),
                            (ROOT + '/enabled', b'unknown'), (ROOT + '/consumed', b'unknown')):
            with self.subTest(path=path):
                original = dict(self.b.files); self.b.files[path] = value
                with self.assertRaises(ValueError): self.r.enable(True)
                self.assertEqual(self.b.files[path], value)
                self.b.files = original
        self.assertNotIn(HELPER + ' commit', self.b.calls)

    def test_running_or_unresolved_runtime_refused(self):
        self.b.files[STATE + '/ready'] = b'CAPTURE_READY\n'
        with self.assertRaises(ValueError): self.r.enable(True)
        del self.b.files[STATE + '/ready']
        self.b.processes = b'345 supra-resident-qnx args'
        with self.assertRaises(ValueError): self.r.enable(True)
        self.assertNotIn(HELPER + ' commit', self.b.calls)

    def test_unexpected_gate_reason_refused(self):
        self.b.files[ROOT + '/last-gate-nav.status'] = b'role=nav\npid=123\nevent=resident-readiness-timeout\n'
        with self.assertRaises(ValueError): self.r.enable(True)

    def test_lost_reply_resumes_by_readback_without_second_commit(self):
        self.b.outcome = 'lost_reply'
        with self.assertRaises(OSError): self.r.enable(True)
        self.assertTrue(self.r.enable(True)['already_enabled'])
        self.assertEqual(self.b.calls.count(HELPER + ' commit'), 1)

    def test_partial_write_remains_for_review(self):
        self.b.outcome = 'partial'
        with self.assertRaises(OSError): self.r.enable(True)
        with self.assertRaises(ValueError): self.r.enable(True)
        self.assertEqual(self.b.files[ROOT + '/enabled'], b'SUPRA-')
        self.assertEqual(self.b.calls.count(HELPER + ' commit'), 1)

    def test_running_verification_requires_current_health_and_progress(self):
        self.b.files[ROOT + '/enabled'] = TOKENS['enabled']
        self.b.read = self.b.regular
        health = dict(worker_running=True, quarantined=False, available=True,
                      worker_starts=1, uptime_ms=2000)
        def sample(stamp):
            self.b.files[STATE + '/acceptance.json'] = json.dumps(health).encode()
            self.b.files[STATE + '/active.jsonl'] = (json.dumps({'sample_ms': stamp})+'\n').encode()
            self.b.files[STATE + '/heartbeat'] = str(stamp).encode()
        # Invoke real production health/progress methods on the modeled files.
        u = Upgrade.__new__(Upgrade); u.b = self.b; u.m = {'candidate_version': '2.3'}
        u.verify = self.r.u.verify; u.staged = self.r.u.staged; self.r.u = u
        sample(1000)
        self.b.wait = lambda: sample(2100)
        result = self.r.verify_running()
        self.assertTrue(result['runtime_verified'])
        self.assertFalse(result['target_writes'])
        self.assertFalse(result['restart_verified'])
        self.assertFalse(result['road_endurance_verified'])
        self.assertFalse(result['machine_radio_pass_claimed'])
        for field, value in (('worker_running', False), ('quarantined', True), ('available', False)):
            original = health[field]; health[field] = value; sample(1000)
            with self.subTest(field=field), self.assertRaises(ValueError): self.r.verify_running()
            health[field] = original
        sample(1000); self.b.wait = lambda: None
        with self.assertRaises(ValueError): self.r.verify_running()  # no progression
        self.b.wait = lambda: sample(2100)
        self.b.files[STATE + '/heartbeat'] = b'3000'
        with self.assertRaises(ValueError): self.r.verify_running()  # stale RPM
        sample(1000)
        def changed_worker():
            health['worker_starts'] += 1; sample(2100)
        self.b.wait = changed_worker
        with self.assertRaises(ValueError): self.r.verify_running()
        self.assertNotIn(HELPER + ' commit', self.b.calls)

    def test_existing_native_commit_helper_with_only_root_relocated(self):
        # Host execution of actual helper source; not QNX execution or a new
        # target artifact. Relocate only its hard-coded release path for isolation.
        source = Path(__file__).resolve().parents[1] / 'tools/persistent_state.c'
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td); root = folder / 'release'; root.mkdir(mode=0o700)
            text = source.read_text()
            original = '#define ROOT "/var/opt/supra-hud/v1"'
            self.assertEqual(text.count(original), 1)
            local = folder / 'state.c'
            local.write_text(text.replace(original, '#define ROOT "' + str(root) + '"'))
            executable = folder / 'state'
            subprocess.run(['cc', '-Wall', '-Wextra', '-Werror', str(local), '-o', str(executable)],
                           check=True, capture_output=True)
            def call(): return subprocess.run([str(executable), 'commit'], capture_output=True, timeout=5)
            self.assertNotEqual(call().returncode, 0)
            (root / 'consumed').write_bytes(TOKENS['consumed'])
            (root / 'disabled').write_bytes(b'fault')
            self.assertNotEqual(call().returncode, 0)
            self.assertFalse((root / 'enabled').exists())
            (root / 'disabled').unlink()  # fixture only, never a recovery operation
            result = call(); self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b'STATE_SAVED\n')
            self.assertEqual((root / 'enabled').read_bytes(), TOKENS['enabled'])
            self.assertEqual((root / 'enabled').stat().st_mode & 0o777, 0o600)
            self.assertNotEqual(call().returncode, 0)  # O_EXCL preserves existing state
            self.assertEqual((root / 'enabled').read_bytes(), TOKENS['enabled'])


if __name__ == '__main__': unittest.main()
