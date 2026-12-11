import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import collect_hud_stability_logs as c


class FakeRemote:
    def __init__(self, overrides=None):
        self.overrides = overrides or {}
        self.commands = []

    def run(self, command, timeout):
        self.commands.append(command)
        value = self.overrides.get(command)
        if isinstance(value, BaseException):
            raise value
        if value is not None:
            code, stdout, stderr = value
        elif command == 'uname -a':
            code, stdout, stderr = 0, b'QNX hu-omap 6.5.0 armle\n', b''
        elif command.startswith('if ['):
            code, stdout, stderr = 3, b'', b''
        else:
            code, stdout, stderr = 0, b'fixture only\n', b''
        return subprocess.CompletedProcess([], code, stdout, stderr)


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name) / 'new'

    def test_default_cli_never_initializes_remote(self):
        with patch.object(sys, 'argv', ['collector']), patch('builtins.print') as emit:
            c.main()
        result = json.loads(emit.call_args.args[0])
        self.assertTrue(result['offline'])
        self.assertFalse(result['target_writes'])
        self.assertEqual(result['baseline_revision'], 'handoff-20261209')

    def test_existing_output_refused_before_session(self):
        self.out.mkdir()
        (self.out / 'original').write_bytes(b'keep')
        with self.assertRaises(FileExistsError):
            c.collect(lambda: self.fail('Session must not open'), self.out)
        self.assertEqual((self.out / 'original').read_bytes(), b'keep')

    def test_current_minimal_baseline_and_all_settings(self):
        from verify_installed_minimal_baseline import contract
        from minimal_menu_upgrade import CANDIDATE
        p = c.plan('my-vehicle-20261210')
        hashes, paths = contract()
        self.assertEqual({r['source_path']: r['expected_sha256'] for r in p if r['group'] == 'installed-identity'},
                         {paths[n]: h for n, h in hashes.items()})
        self.assertEqual({r['source_path']: r['expected_sha256'] for r in p if r['group'] == 'menu-identity'},
                         {c.DEST + '/' + n: h for n, h in CANDIDATE.items()})
        self.assertEqual(sum(r['source_path'] == c.ROOT + '/minimal-display' for r in p), 2)

    def test_current_faulted_state_is_preserved_without_health_gate(self):
        cmd = c.read_command(c.ROOT + '/fault-first.json')
        remote = FakeRemote({cmd: (0, b'{"fault":"fixture quarantine"}\n', b'')})
        m = c.collect(lambda: remote, self.out, baseline='my-vehicle-20261210')
        self.assertTrue(m['collection_finished'])
        self.assertEqual(m['baseline_revision'], 'my-vehicle-20261210')
        self.assertFalse(m['target_writes'])
        self.assertTrue(any(r['source_path'] == c.ROOT + '/trips-v22/trip-15.critical.previous.jsonl' for r in m['files']))

    def test_unknown_baseline_refused_before_open_or_output(self):
        with self.assertRaises(ValueError):
            c.collect(lambda: self.fail('must stay offline'), self.out, baseline='unknown')
        self.assertFalse(self.out.exists())

    def test_faulted_and_missing_worker_do_not_block_logs(self):
        remote = FakeRemote({c.read_command(c.ROOT + '/disabled'): (0, b'fault\n', b'')})
        m = c.collect(lambda: remote, self.out)
        self.assertTrue(m['collection_finished'])
        self.assertFalse(m['identity_matches'])
        self.assertTrue(m['all_expected_identities_read'])
        self.assertGreater(m['incomplete_or_unavailable_reads'], 0)
        self.assertIn(c.read_command(c.ROOT + '/trips-v22/trip-15.jsonl'), remote.commands)

    def test_new_repair_evidence_and_identity_order(self):
        p = c.plan()
        for name in ('coverage-failure.json', 'failed-factory-observed.bin', 'failed-factory-presend.bin'):
            self.assertTrue(any(x['source_path'] == c.STATE + '/' + name for x in p))
        identities = [x for x in p if x['group'] == 'installed-identity']
        expected, paths = c.contract()
        self.assertEqual({x['source_path']: x['expected_sha256'] for x in identities},
                         {paths[n]: h for n, h in expected.items()})
        self.assertLess(max(i for i, x in enumerate(p) if x['group'] == 'trips'),
                        min(i for i, x in enumerate(p) if x['group'] == 'installed-identity'))

    def test_command_allowlist_no_target_writes_or_special_files(self):
        for row in c.plan():
            if row['source_path']:
                self.assertEqual(row['command'], c.read_command(row['source_path']))
                self.assertNotIn('/dev/', row['source_path'])
                self.assertNotIn('.sock', row['source_path'])
                self.assertNotIn('.handoff', row['source_path'])
                self.assertIn('[ -f ', row['command'])
                self.assertIn('[ ! -L ', row['command'])
            else:
                self.assertTrue(row['command'].startswith(('uname ', 'date; pidin info',
                    'pidin ar', 'ls -lan ', 'ifconfig -a', 'netstat -', 'df -')))

    def test_all_trip_slots_and_both_segments(self):
        paths = {x['source_path'] for x in c.plan()}
        for i in range(16):
            for suffix in ('.start.json', '.previous.jsonl', '.jsonl', '.critical.previous.jsonl', '.critical.jsonl'):
                self.assertIn(c.ROOT + '/trips-v22/trip-%d%s' % (i, suffix), paths)

    def test_timeout_preserves_partial_bytes_and_unattempted_inventory(self):
        cmd = c.read_command(c.ROOT + '/last-resident.status')
        remote = FakeRemote({cmd: subprocess.TimeoutExpired(cmd, 20, output=b'partial\x00', stderr=b'late')})
        m = c.collect(lambda: remote, self.out)
        self.assertFalse(m['collection_finished'])
        self.assertIsNone(m['identity_matches'])
        self.assertTrue(m['remaining_records'])
        row = m['files'][-1]
        self.assertEqual(row['read_status'], 'partial_timeout')
        self.assertEqual((self.out / 'raw' / row['stdout']).read_bytes(), b'partial\x00')
        self.assertEqual((self.out / 'raw' / row['stderr']).read_bytes(), b'late')

    def test_transport_loss_stops_after_retaining_failure(self):
        remote = FakeRemote({'date; pidin info': (255, b'', b'disconnected')})
        m = c.collect(lambda: remote, self.out)
        self.assertFalse(m['collection_finished'])
        self.assertEqual(len(remote.commands), 2)
        self.assertEqual(m['files'][-1]['returncode'], 255)

    def test_unexpected_target_is_not_collected(self):
        remote = FakeRemote({'uname -a': (0, b'Other OS\n', b'')})
        m = c.collect(lambda: remote, self.out)
        self.assertEqual(remote.commands, ['uname -a'])
        self.assertFalse(m['collection_finished'])

    def test_refused_special_file_and_partial_line_are_preserved(self):
        path = c.STATE + '/worker.result'
        remote = FakeRemote({c.read_command(path): (4, b'', b''),
            c.read_command(c.STATE + '/active.jsonl'): (0, b'{"incomplete":', b'')})
        m = c.collect(lambda: remote, self.out)
        self.assertTrue(m['collection_finished'])
        for row in m['files']:
            if row['source_path'] == path:
                self.assertEqual(row['read_status'], 'not_regular_or_symlink')
            for field in ('stdout', 'stderr'):
                data = (self.out / 'raw' / row[field]).read_bytes()
                self.assertEqual(c.digest(data), row['sha256' if field == 'stdout' else 'stderr_sha256'])
            self.assertLessEqual(row['monotonic_before_ns'], row['monotonic_after_ns'])

    def test_session_failure_and_invalid_timeout_do_not_claim_success(self):
        def fail():
            raise ValueError('No verified master')
        m = c.collect(fail, self.out)
        self.assertFalse(m['collection_finished'])
        self.assertEqual(m['files'], [])
        with self.assertRaises(ValueError):
            c.collect(fail, Path(self.tmp.name) / 'bad', deadline_seconds=0)

    def test_deadline_does_not_start_another_read(self):
        remote = FakeRemote()
        with patch.object(c.time, 'monotonic', side_effect=[10, 131, 132]):
            m = c.collect(lambda: remote, self.out)
        self.assertEqual(remote.commands, [])
        self.assertFalse(m['collection_finished'])
        self.assertIn('deadline', m['failure'])

    def test_interruption_saves_unfinished_manifest(self):
        remote = FakeRemote({'date; pidin info': KeyboardInterrupt()})
        m = c.collect(lambda: remote, self.out)
        self.assertFalse(m['collection_finished'])
        self.assertIn('interrupted', m['failure'])
        self.assertEqual(len(m['files']), 1)


if __name__ == '__main__':
    unittest.main()
