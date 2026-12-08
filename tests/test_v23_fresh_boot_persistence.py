"""Actual commit helper and boot gates across discarded host RAM directories.

Factory and supervisor are inert host stand-ins. No target execution, vehicle
connection, HUD pixels or real head-unit restart is established by this test.
"""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

REPO = Path(__file__).resolve().parents[1]


class FreshBoots(unittest.TestCase):
    def test_native_commit_survives_two_fresh_boots_without_trial(self):
        with tempfile.TemporaryDirectory(prefix='v23boot-') as td:
            work = Path(td); release = work / 'release'; ram = work / 'ram'
            release.mkdir(mode=0o700)
            factory = work / 'factory'
            factory.write_text('#!' + sys.executable + '\nimport os,sys,json\n'
                               'print(json.dumps(dict(args=sys.argv[1:],'
                               'role=os.getenv("SUPRA_HUD_FACTORY_ROLE"),'
                               'broker=os.getenv("SUPRA_HUD_BROKER_SOCKET"))))\n')
            factory.chmod(0o700)
            noop = work / 'noop.c'; noop.write_text('int harmless(void){return 0;}\n')
            subprocess.run(['cc', '-shared', '-fPIC', str(noop), '-o',
                            str(release / 'libsupra-navigation-handoff-experimental.so')],
                           check=True, capture_output=True)
            supervisor = release / 'supra-resident-qnx'
            supervisor.write_text('#!' + sys.executable + '\n'
                'import os,sys,socket,signal,time\nfrom pathlib import Path\n'
                'p=Path(sys.argv[2]);s=socket.socket(socket.AF_UNIX);'
                's.bind(str(p/"factory.sock"));s.listen()\n'
                '(p/"owned-pid").write_text(str(os.getpid()))\n'
                '(p/"ready").write_text("CAPTURE_READY\\n")\n'
                'def stop(*args):\n s.close();(p/"owned-pid").unlink();sys.exit(0)\n'
                'signal.signal(signal.SIGTERM,stop)\ntime.sleep(30)\n')
            supervisor.chmod(0o700)
            for name in ('supra-standalone-parked-qnx', 'supra-profile.bin'):
                (release / name).write_bytes(b'inert fixture')
            # Only compile-time filesystem/factory locations and role differ.
            gates = {}
            for role in ('nav', 'hmi'):
                gates[role] = work / ('gate-' + role)
                subprocess.run(['cc', '-Wall', '-Wextra', '-Werror',
                    '-Wno-misleading-indentation', '-DSUPRA_RELEASE="'+str(release)+'"',
                    '-DSUPRA_RUNTIME="'+str(ram)+'"', '-DSUPRA_FACTORY="'+str(factory)+'"',
                    '-DSUPRA_ROLE="'+role+'"', str(REPO/'tools/persistent_boot_gate.c'),
                    '-o', str(gates[role])], check=True, capture_output=True)
            source = (REPO / 'tools/persistent_state.c').read_text()
            original = '#define ROOT "/var/opt/supra-hud/v1"'
            self.assertEqual(source.count(original), 1)
            relocated = work / 'state.c'
            relocated.write_text(source.replace(original, '#define ROOT "'+str(release)+'"'))
            helper = work / 'state'
            subprocess.run(['cc', '-Wall', '-Wextra', '-Werror', str(relocated), '-o', str(helper)],
                           check=True, capture_output=True)
            env = dict(os.environ)
            for key in list(env):
                if key.startswith('SUPRA_') or key == 'LD_PRELOAD': del env[key]
            def call(role):
                r = subprocess.run([str(gates[role]), 'argument with spaces', '--unchanged'],
                                   env=env, capture_output=True, timeout=4, check=True)
                result = json.loads(r.stdout)
                self.assertEqual(result['args'], ['argument with spaces', '--unchanged'])
                return result
            def clear_host_boot():
                pidfile = ram / 'owned-pid'
                if pidfile.exists():
                    os.kill(int(pidfile.read_text()), signal.SIGTERM)
                    deadline = time.monotonic() + 2
                    while pidfile.exists() and time.monotonic() < deadline: time.sleep(.01)
                    self.assertFalse(pidfile.exists(), 'owned stand-in did not stop')
                if ram.exists(): shutil.rmtree(ram)
            try:
                # Reproduce the reported absent-HUD state on an entirely fresh boot.
                (release / 'consumed').write_bytes(b'SUPRA-TRIAL-1\n')
                for role in gates:
                    self.assertIsNone(call(role)['role'])
                    self.assertIn('event=not-armed-or-enabled',
                                  (release / ('last-gate-'+role+'.status')).read_text())
                self.assertFalse((ram/'owned-pid').exists())
                # The existing native commit, not a handwritten enabled marker.
                result = subprocess.run([str(helper), 'commit'], check=True,
                                        capture_output=True, timeout=5)
                self.assertEqual(result.stdout, b'STATE_SAVED\n')
                for boot in range(2):
                    clear_host_boot()
                    self.assertFalse(ram.exists())
                    pids = []
                    for role in gates:
                        result = call(role)
                        self.assertEqual(result['role'], role)
                        self.assertEqual(result['broker'], str(ram/'factory.sock'))
                        self.assertIn('event=hook-environment-selected',
                                      (release / ('last-gate-'+role+'.status')).read_text())
                        pids.append((ram/'owned-pid').read_text())
                    self.assertEqual(pids[0], pids[1], 'gates launched duplicate supervisor')
                    self.assertFalse((ram/'trial-boot').exists())
                    self.assertFalse((release/'armed').exists())
                    self.assertEqual((release/'enabled').read_bytes(), b'SUPRA-PERSISTENT-1\n')
                    self.assertEqual((release/'enabled').stat().st_mode & 0o777, 0o600)
                clear_host_boot()
                # Persistent enable must never override a later fault inhibition.
                (release/'disabled').write_bytes(b'fixture fault\n')
                for role in gates:
                    self.assertIsNone(call(role)['role'])
                    self.assertIn('event=persistent-disable-present',
                                  (release/('last-gate-'+role+'.status')).read_text())
                self.assertFalse((ram/'owned-pid').exists())
            finally:
                clear_host_boot()


if __name__ == '__main__': unittest.main()
