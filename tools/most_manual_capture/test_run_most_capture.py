"""Offline runner controls. Real host shell/files; no SSH or capture interface."""
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import run_most_capture as runner


class HostRemote:
    def run(self, command, data=None, timeout=15):
        return subprocess.run(['/bin/sh', '-c', command], input=data,
                              capture_output=True, timeout=timeout)


class RunnerControls(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.out = self.root / 'evidence'
        self.out.mkdir()
        self.journal = runner.Journal(HostRemote(), self.out)
        self.token = 'ab' * 16

    def tearDown(self):
        self.temp.cleanup()

    def test_echo_exec_marker_and_independent_exit(self):
        result, row, prefix = self.journal.run(runner.run_command(self.token, ['/bin/sh', '-c', 'exit 7']))
        receipt = runner.completion_receipt(result, row, prefix, self.token)
        self.assertTrue(receipt['completion_observed'])
        self.assertEqual(receipt['observed_returncode'], 7)
        self.assertGreater(receipt['observed_exec_pid'], 0)
        # Known failure is completion, not a successful recording.
        for code, output in [(255, result.stdout), (-9, result.stdout),
                             (0, b''), (0, result.stdout + b'extra\n'),
                             (0, result.stdout.replace(self.token.encode(), b'cd' * 16))]:
            fake = subprocess.CompletedProcess([], code, output, b'')
            self.assertFalse(runner.completion_receipt(fake, row, prefix, self.token)['completion_observed'])

    def test_marker_must_succeed_before_exec(self):
        witness = self.root / 'must-not-exist'
        command = runner.run_command(self.token, ['touch', str(witness)]).replace('echo SUPRA', 'false SUPRA')
        result, _, _ = self.journal.run(command)
        self.assertEqual(result.returncode, 125)
        self.assertFalse(witness.exists())
        with self.assertRaises(ValueError):
            runner.run_command('bad;token', ['/bin/true'])

    def test_existence_status_is_not_printf_or_transport_failure(self):
        path = self.root / 'file'
        self.assertFalse(runner.present_regular(self.journal, path))
        path.write_bytes(b'original')
        self.assertTrue(runner.present_regular(self.journal, path))
        for bad in (self.root, self.root / 'link'):
            if bad != self.root:
                bad.symlink_to(path)
            with self.assertRaises(ValueError):
                runner.present_regular(self.journal, bad)
        class Lost:
            def run(self, *args, **kwargs):
                return subprocess.CompletedProcess([], 255, b'', b'lost'), {}, None
        with self.assertRaises(ValueError):
            runner.present_regular(Lost(), path)

    def test_journal_timeout_preserves_unknown_outcome(self):
        class Timeout:
            def run(self, *args, **kwargs):
                raise subprocess.TimeoutExpired('disclosed test', 1, b'partial', b'error')
        with self.assertRaises(TimeoutError):
            runner.Journal(Timeout(), self.out).run('inert test', timeout=1)
        row = json.loads((self.out / 'command-0001.json').read_text())
        self.assertTrue(row['timed_out'])
        self.assertIsNone(row['returncode'])
        self.assertEqual((self.out / 'command-0001.stdout').read_bytes(), b'partial')

    def test_retrieval_never_overwrites_changed_original(self):
        p = self.out / 'original'
        runner.retain_original(p, b'first')
        runner.retain_original(p, b'first')
        with self.assertRaises(ValueError):
            runner.retain_original(p, b'changed')
        self.assertEqual(p.read_bytes(), b'first')
        self.assertEqual(next(self.out.glob('original.changed-*')).read_bytes(), b'changed')

    def cleanup_fixture(self):
        remote = self.root / 'owned'
        remote.mkdir()
        data = {'owner.txt': (self.token + '\n').encode(),
                'passive_socketipc-qnx': b'inert fixture binary',
                'capture.claim': b'claim', 'capture.pcap': b'pcap',
                'capture.events.jsonl': b'events'}
        for name, raw in data.items():
            (remote / name).write_bytes(raw)
        files = {}
        for name in ('capture.claim', 'capture.pcap', 'capture.events.jsonl'):
            (self.out / name).write_bytes(data[name])
            files[name] = dict(present=True, stable_across_two_reads=True,
                               sha256=runner.sha(data[name]))
        state = dict(session=self.token, remote_dir=str(remote),
                     capture_receipt={'completion_observed': True},
                     post_health={'fixture': True}, collected_files=files)
        return remote, state, runner.sha(data['passive_socketipc-qnx'])

    def test_exact_owned_cleanup_and_unrelated_preservation(self):
        remote, state, digest = self.cleanup_fixture()
        other = self.root / 'unrelated'
        other.write_bytes(b'keep')
        with patch.object(runner, 'BINARY_SHA', digest):
            runner.cleanup_owned(self.journal, state, self.out)
        self.assertFalse(remote.exists())
        self.assertTrue(state['owned_directory_removed'])
        self.assertEqual(other.read_bytes(), b'keep')
        self.assertEqual((self.out / 'capture.pcap').read_bytes(), b'pcap')
        commands = '\n'.join(json.loads(p.read_text())['command'] for p in self.out.glob('command-*.json'))
        self.assertNotIn('rmdir ', commands)
        self.assertNotIn('printf ', commands)

    def test_cleanup_refuses_unknown_without_any_remote_command(self):
        _, state, _ = self.cleanup_fixture()
        state['capture_receipt']['completion_observed'] = False
        with self.assertRaises(ValueError):
            runner.cleanup_owned(self.journal, state, self.out)
        self.assertEqual(self.journal.index, 0)

    def test_cleanup_refuses_changed_evidence_owner_symlink_or_extra_file(self):
        remote, state, digest = self.cleanup_fixture()
        original = {p.name: p.read_bytes() for p in remote.iterdir()}
        for mode in ('extra', 'owner', 'changed', 'unstable', 'local', 'symlink'):
            with self.subTest(mode=mode):
                for p in remote.iterdir():
                    p.unlink()
                for name, raw in original.items():
                    (remote / name).write_bytes(raw)
                (self.out / 'capture.pcap').write_bytes(b'pcap')
                trial = copy.deepcopy(state)
                if mode == 'extra': (remote / 'not-owned').write_bytes(b'keep')
                if mode == 'owner': (remote / 'owner.txt').write_bytes(b'wrong')
                if mode == 'changed': (remote / 'capture.pcap').write_bytes(b'changed')
                if mode == 'unstable': trial['collected_files']['capture.pcap']['stable_across_two_reads'] = False
                if mode == 'local': (self.out / 'capture.pcap').write_bytes(b'changed')
                if mode == 'symlink':
                    (remote / 'capture.pcap').unlink()
                    (remote / 'capture.pcap').symlink_to(self.out / 'capture.pcap')
                with patch.object(runner, 'BINARY_SHA', digest), self.assertRaises(ValueError):
                    runner.cleanup_owned(self.journal, trial, self.out)
                self.assertTrue((remote / 'passive_socketipc-qnx').exists())

    def test_cleanup_partial_failure_is_not_success(self):
        remote, state, digest = self.cleanup_fixture()
        original_checked = self.journal.checked
        def fail_remove(command, *args, **kwargs):
            if command.startswith('rm '): raise TimeoutError('unknown removal outcome')
            return original_checked(command, *args, **kwargs)
        with patch.object(runner, 'BINARY_SHA', digest), patch.object(self.journal, 'checked', fail_remove):
            with self.assertRaises(TimeoutError): runner.cleanup_owned(self.journal, state, self.out)
        self.assertNotIn('owned_directory_removed', state)
        self.assertTrue(remote.exists())

    def test_new_file_after_file_cleanup_prevents_directory_removal(self):
        remote, state, digest = self.cleanup_fixture()
        original_checked = self.journal.checked
        def changed_inventory(command, *args, **kwargs):
            result = original_checked(command, *args, **kwargs)
            if command.startswith('rm '): (remote / 'unexpected').write_bytes(b'keep')
            return result
        with patch.object(runner, 'BINARY_SHA', digest), patch.object(self.journal, 'checked', changed_inventory):
            with self.assertRaises(ValueError): runner.cleanup_owned(self.journal, state, self.out)
        self.assertEqual((remote / 'unexpected').read_bytes(), b'keep')
        self.assertNotIn('owned_directory_removed', state)

    def test_current_manifest_required_before_any_connection(self):
        manifest = self.root / 'manifest.json'
        manifest.write_text('{"candidate_version":"2.0"}')
        with self.assertRaises(ValueError): runner.load_installed_identity(manifest)
        args = type('Args', (), {'installed_manifest': manifest})()
        with patch.object(runner, 'Remote') as remote, self.assertRaises(ValueError): runner.execute(args)
        remote.assert_not_called()


if __name__ == '__main__': unittest.main()
