#!/usr/bin/env python3
"""Host worker characterization, not simulated ignition or electrical sleep.

Run the released worker with modeled, valid zero-RPM Status replies and loopback
display ownership. Then signal only the experiment-owned worker and retain its
actual cleanup result. No vehicle endpoint, native power-state event or battery
current is represented. The source build receipt is supplied separately.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import time

from v22_integration import V22Server


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('worker', 'profile', 'out'):
        parser.add_argument('--' + key, type=lambda x: Path(x).resolve(), required=True)
    parser.add_argument('--demand-gated', action='store_true',
                        help='Expect no HP/TQ Gets in minimal layouts; not a sleep gate')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    summary = {
        'scope': 'actual host worker; modeled DSI and loopback display, no power signal',
        'worker_sha256': hashlib.sha256(args.worker.read_bytes()).hexdigest(),
        'profile_sha256': hashlib.sha256(args.profile.read_bytes()).hexdigest(),
        'cases': [],
    }
    for style, name in ((1, 'dashboard'), (5, 'shift-cue'), (6, 'shift-cue-ramp')):
        root = Path(tempfile.mkdtemp(prefix='power-lifecycle-'))
        peer = V22Server('gears', root)
        process = None
        case = {'case': name, 'style': style, 'passed': False}
        try:
            (root / 'style').write_text(str(style) + '\n')
            (root / 'control').write_text('zero-rpm\n')
            env = {k: v for k, v in os.environ.items() if not k.startswith('SUPRA_')}
            env.update(SUPRA_TEST_DSI_CONTROL=str(root / 'control'),
                       SUPRA_TEST_DSI_LOG=str(root / 'dsi.jsonl'),
                       SUPRA_V23_STYLE_FILE=str(root / 'style'))
            cmd = [str(args.worker), '--parked-v2-wide-combined-candidate',
                   str(args.profile), *(['127.0.0.1'] * 3), 'test-only', '8',
                   str(root / 'journal')]
            (root / 'command.json').write_text(json.dumps(cmd, indent=2) + '\n')
            peer.start()
            started = time.monotonic()
            process = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE)
            # Fixed bounded observation. Zero RPM is deliberately not STOP.
            time.sleep(3)
            assert process.poll() is None, 'worker exited before explicit stop'
            stop_at = time.monotonic()
            process.send_signal(signal.SIGTERM)
            stdout, stderr = process.communicate(timeout=5)
            exit_at = time.monotonic()
            (root / 'stdout').write_bytes(stdout)
            (root / 'stderr').write_bytes(stderr)
            outcome = json.loads(stdout)
            events = rows(root / 'dsi.jsonl')
            requests = [e for e in events if e['event'] == 'request']
            rpm = [e for e in requests if e['function'] == 0xcd0]
            sport = [e for e in requests if e['function'] in (0xc1f, 0xc7a, 0xc7b)]
            replies = [e for e in events if e['event'] == 'reply' and e['function'] == 0xcd0]
            diagnostic = [e for e in events if e['event'] == 'diagnostic_request']
            assert len(rpm) > 50 and replies
            if args.demand_gated and style != 1:
                assert not sport, 'hidden HP/TQ must not be polled'
            else:
                assert len(sport) > 5
            assert all(e['rpm'] == 0 for e in replies)
            assert rpm[-1]['at_ms'] - rpm[0]['at_ms'] >= 2500
            assert bool(diagnostic) == (style != 5), (name, len(diagnostic))
            assert outcome['reason'] == 'signal' and outcome['cleanup_verified'], outcome
            assert not peer.resources and not peer.errors, (peer.resources, peer.errors)
            assert process.returncode == 0
            before = (root / 'dsi.jsonl').read_bytes()
            time.sleep(.1)
            assert (root / 'dsi.jsonl').read_bytes() == before
            case.update(passed=True, zero_rpm_replies=len(replies),
                        rpm_requests=len(rpm), sport_requests=len(sport),
                        diagnostic_requests=len(diagnostic),
                        request_span_ms=rpm[-1]['at_ms'] - rpm[0]['at_ms'],
                        observed_ms=round((stop_at-started)*1000, 3),
                        signal_to_exit_ms=round((exit_at-stop_at)*1000, 3),
                        outcome=outcome, resources_remaining=len(peer.resources),
                        traffic_ended_with_process=True)
            print(json.dumps(case), flush=True)
        except BaseException as exc:
            case['failure'] = repr(exc)
            raise
        finally:
            if process is not None and process.poll() is None:
                process.terminate()
                try:
                    stdout, stderr = process.communicate(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    stdout, stderr = process.communicate(timeout=3)
                (root / 'aborted-stdout').write_bytes(stdout)
                (root / 'aborted-stderr').write_bytes(stderr)
            peer.close()
            (root / 'peer.json').write_text(json.dumps({
                'errors': peer.errors, 'remaining': list(peer.resources),
                'uploads': peer.uploads}, indent=2) + '\n')
            shutil.copytree(root, args.out / name, ignore=shutil.ignore_patterns('*.handoff'))
            shutil.rmtree(root)
            summary['cases'].append(case)
            (args.out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')


if __name__ == '__main__':
    main()
