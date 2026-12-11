"""Actual worker/helper processes; modeled DSI and loopback display only.

No vehicle access. Lost/late callbacks are fixture inputs, not ECU behavior.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import tempfile
import time
from v22_integration import V22Server


def rows(path):
    if not path.exists():
        return []
    result = []
    for line in path.read_text().splitlines():
        try:
            result.append(json.loads(line))
        except json.JSONDecodeError:
            pass  # Live file may end in an incomplete buffered record.
    return result


def wait(test, timeout=4):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if test():
            return
        time.sleep(.01)
    raise AssertionError('Condition did not arrive within the bounded wait')


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def run(a, case):
    root = Path(tempfile.mkdtemp(prefix='diag-iso-'))
    (root / 'dsi').mkdir()
    control = root / 'control'
    control.write_text('normal\n')
    (root / 'style').write_text('1\n')
    (root / 'display').write_text('SUPRA-DISPLAY-21\ncolor=3\nslots=0,1,2,3,4\n')
    (root / 'display').chmod(0o600)
    server = V22Server('gears', root)
    server.start()
    env = {k: v for k, v in os.environ.items() if not k.startswith('SUPRA_')}
    env.update(SUPRA_TEST_DSI_DIR=str(root / 'dsi'), SUPRA_TEST_DSI_CONTROL=str(control),
               SUPRA_V23_STYLE_FILE=str(root / 'style'), SUPRA_V24_DISPLAY_FILE=str(root / 'display'))
    proc = None
    child = None
    stdout = (root / 'stdout').open('wb')
    stderr = (root / 'stderr').open('wb')
    try:
        proc = subprocess.Popen([str(a.worker), '--parked-v2-wide-combined-candidate', str(a.profile),
                                 *(['127.0.0.1'] * 3), 'test-only', '15', str(root / 'journal')],
                                env=env, stdout=stdout, stderr=stderr)
        wait(lambda: len(list((root / 'dsi').glob('*.jsonl'))) == 2)
        child = next(int(p.stem) for p in (root / 'dsi').glob('*.jsonl') if int(p.stem) != proc.pid)
        mainlog = root / 'dsi' / (str(proc.pid) + '.jsonl')
        childlog = root / 'dsi' / (str(child) + '.jsonl')
        wait(lambda: any(r.get('boost_visible') for r in rows(root / 'journal')))
        assert not [r for r in rows(mainlog) if 'diagnostic' in r['event']]
        assert not [r for r in rows(childlog) if r['event'] == 'request' and r['function'] == 0xcd0]
        assert all(r['function'] == 0xcd0 for r in rows(mainlog) if r['event'] == 'request')
        # The two processes register different controller sets. There is only
        # one diagnostic owner; this is not duplicate polling on two routes.
        assert next(r['bytes'] for r in rows(mainlog) if r['event'] == 'controllers')[8:10] == [0, 5]
        assert next(r['bytes'] for r in rows(childlog) if r['event'] == 'controllers')[8:] == [0, 5, 240, 6]
        started = time.clock_gettime(time.CLOCK_MONOTONIC) * 1000
        before = server.uploads
        mode = {'lost-reply': 'drop-diagnostic', 'persistent-loss': 'drop-diagnostic',
                'late-drain': 'late-drain', 'blocked-send': 'block-diagnostic',
                'uncertain-send': 'uncertain-diagnostic', 'malformed-reply': 'malformed-diagnostic',
                'provider-loss': 'lose-diagnostic-provider', 'factory-yield': 'block-diagnostic',
                'signal-stop': 'block-diagnostic', 'parent-death': 'block-diagnostic',
                'uncertain-cleanup': 'block-diagnostic', 'rpm-loss': 'drop-rpm',
                'frozen-helper': 'normal', 'helper-crash': 'normal', 'view-switch': 'drop-diagnostic'}[case]
        control.write_text(mode + '\n')
        if case == 'helper-crash':
            os.kill(child, signal.SIGKILL)
        if case == 'frozen-helper':
            os.kill(child, signal.SIGSTOP)
        if mode not in ('normal', 'drop-rpm'):
            wait(lambda: any(r.get('mode') == mode and r['request_ms'] >= started for r in rows(childlog)))
        if case == 'rpm-loss':
            proc.wait(timeout=3)
            result = rows(root / 'stdout')[-1]
            assert proc.returncode == 2 and result['reason'] == 'rpm_transport:factory feed stale'
            assert result['cleanup_verified'] and not server.resources and not alive(child)
            assert any(r['event'] == 'dropped_rpm' for r in rows(mainlog))
            assert server.connections == 0 and not server.errors
            return dict(case=case, passed=True, rpm_freshness_guard_preserved=True, cleanup=True)
        wait(lambda: server.uploads >= before + 10)
        if case == 'parent-death':
            proc.kill()
            proc.wait(timeout=2)
            wait(lambda: not alive(child), 3)
            return dict(case=case, passed=True, orphan_helper=False,
                        display_cleanup='Not claimed after intentional SIGKILL; fixture disposes its own state.')
        if case in ('blocked-send', 'late-drain', 'persistent-loss', 'lost-reply', 'view-switch'):
            time.sleep(3.7)  # Exceed the old whole-HUD restart threshold.
        else:
            time.sleep(.65)
        assert proc.poll() is None, (case, rows(root / 'stdout'))
        assert server.uploads > before + 20
        during = [r for r in rows(root / 'journal') if r.get('frame_selected') and r['ack_ms'] > started]
        assert len(during) >= 10
        diagnostic_requests = [r for r in rows(childlog) if r['event'] in ('diagnostic_request', 'dropped_diagnostic') and r['request_ms'] > started + 150]
        if case in ('lost-reply', 'persistent-loss', 'malformed-reply', 'provider-loss', 'view-switch'):
            # No second request consumes a late response to an abandoned one.
            assert len(diagnostic_requests) <= 1, diagnostic_requests
        if case in ('blocked-send', 'late-drain', 'uncertain-send'):
            released = time.clock_gettime(time.CLOCK_MONOTONIC) * 1000
            control.write_text('normal\n')
            wait(lambda: len([r for r in rows(childlog) if r['event'] == 'diagnostic_reply' and r['at_ms'] > released]) >= 4, 5)
            wait(lambda: any(r.get('v2_frame') and r.get('boost_visible') and r['absolute_ms'] > released and r['ambient_ms'] > released for r in rows(root / 'journal')[-50:]), 2)
        elif case == 'view-switch':
            (root / 'style').write_text('5\n')
            time.sleep(.3)
            (root / 'style').write_text('1\n')
            time.sleep(.4)
            assert len([r for r in rows(childlog) if r['event'] in ('diagnostic_request', 'dropped_diagnostic') and r['request_ms'] > started + 150]) <= 1
        else:
            tail = [r for r in rows(root / 'journal') if r.get('v2_frame')][-10:]
            if case not in ('factory-yield', 'signal-stop'):
                assert tail and not any(r['boost_visible'] for r in tail), (case, tail)
        stopped = time.monotonic()
        if case == 'uncertain-cleanup':
            server.mode = 'lost-cleanup-remove-ack'
        if case == 'factory-yield':
            with socket.socket(socket.AF_UNIX) as s:
                s.settimeout(3)
                s.connect(str(root / 'journal') + '.handoff')
                s.sendall(b'YIELD1\n')
                assert s.recv(64) == b'CLEAN\n'
        else:
            proc.terminate()
        proc.wait(timeout=4)
        cleanup_ms = (time.monotonic() - stopped) * 1000
        result = rows(root / 'stdout')[-1]
        if case == 'uncertain-cleanup':
            assert proc.returncode == 2 and not result['cleanup_verified'] and server.resources
        else:
            assert proc.returncode == 0 and result['cleanup_verified'] and not server.resources, (case, result)
        assert not server.errors, server.errors
        assert not alive(child), 'Diagnostic helper survived verified cleanup'
        assert server.connections == 0, 'Unexpected diagnostic Ethernet fallback'
        data = rows(root / 'journal')
        samples = [r['sample_ms'] for r in data if 'rpm' in r and 'sample_ms' in r]
        gap = max(b-a for a, b in zip(samples, samples[1:]))
        age = max(r['source_to_ack_ms'] for r in data if r.get('frame_selected'))
        assert gap < 100 and age < 100, (case, gap, age)
        assert len(list((root / 'dsi').glob('*.jsonl'))) == 2, 'Unexpected helper restart'
        return dict(case=case, passed=True, uploads=server.uploads, rpm_max_consumed_gap_ms=gap,
                    rpm_max_receipt_to_ack_ms=age, cleanup_ms=cleanup_ms, hud_restarts=0, helper_restarts=0,
                    diagnostic_ethernet_connections=server.connections, cleanup=result['cleanup_verified'])
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=4)
            except subprocess.TimeoutExpired:
                proc.kill(); proc.wait()
        if child and alive(child):
            os.kill(child, signal.SIGKILL)
        server.close()
        stdout.close(); stderr.close()
        (root / 'server.json').write_text(json.dumps(dict(uploads=server.uploads, errors=server.errors, resources=list(server.resources))))
        shutil.copytree(root, a.out / case, ignore=shutil.ignore_patterns('*.handoff'))
        shutil.rmtree(root)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for k in ('worker', 'profile', 'out'):
        p.add_argument('--' + k, type=lambda x: Path(x).resolve(), required=True)
    p.add_argument('--cases', nargs='+')
    a = p.parse_args(); a.out.mkdir(parents=True, exist_ok=False); summary = []
    for case in a.cases or ('lost-reply', 'persistent-loss', 'late-drain', 'blocked-send', 'uncertain-send',
                           'malformed-reply', 'provider-loss', 'helper-crash', 'frozen-helper', 'view-switch',
                           'factory-yield', 'signal-stop', 'parent-death', 'rpm-loss', 'uncertain-cleanup'):
        summary.append(run(a, case))
        (a.out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        print(case, 'passed', flush=True)
