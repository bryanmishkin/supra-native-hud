#!/usr/bin/env python3
"""Independent evidence analysis for an isolated autonomous receiver experiment.

This reads saved actual scene captures and native-component telemetry. It never
connects to the emulator or the car and does not construct a passing screenshot.
See evidence-schema.md for the input contract and limits.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def image(path):
    return np.asarray(Image.open(path).convert('RGB'))


def difference(left, right):
    if left.shape != right.shape:
        raise ValueError(f'Image shape mismatch: {left.shape} != {right.shape}')
    return int(np.any(left != right, axis=2).sum())


def analyze(manifest_path):
    manifest = json.loads(manifest_path.read_text())
    base = manifest_path.parent
    path = lambda value: base / value
    failures = []
    roi = manifest.get('roi', [36, 54, 444, 186])
    if roi != [36, 54, 444, 186]:
        raise ValueError('Expected the established exact 408x132 HUD ROI')
    captures = []
    for row in manifest.get('frames', []):
        full = image(path(row['hud']))
        if full.shape != (240, 480, 3):
            raise ValueError('HUD capture must contain the complete 480x240 scene')
        expected = image(path(row['expected']))
        if expected.shape != (132, 408, 3):
            raise ValueError('Expected source must be exactly 408x132')
        actual = full[54:186, 36:444]
        changed = difference(actual, expected)
        captures.append(dict(frame=int(row['frame']), monotonic=float(row['monotonic']),
                             changed_pixels=changed, exact=changed == 0,
                             actual_sha256=hashlib.sha256(actual.tobytes()).hexdigest(),
                             expected_sha256=sha(path(row['expected']))))
    minimum = manifest.get('requirements', {})
    minimum_frames = int(minimum.get('exact_unique_frames', 32))
    minimum_duration = float(minimum.get('duration_seconds', 60))
    order = all(b['frame'] > a['frame'] and b['monotonic'] > a['monotonic']
                for a, b in zip(captures, captures[1:]))
    distinct = len({r['actual_sha256'] for r in captures})
    duration = captures[-1]['monotonic'] - captures[0]['monotonic'] if len(captures) > 1 else 0
    observed_hz = (len(captures) - 1) / duration if duration > 0 else 0
    exact = bool(captures) and all(r['exact'] for r in captures)
    render_pass = exact and order and distinct >= minimum_frames and duration >= minimum_duration
    if not render_pass:
        failures.append('Sustained distinct full-area capture requirement not met')

    cleanup = {}
    for display, dimensions in (('hud', (240, 480, 3)), ('cluster', (480, 1280, 3))):
        item = manifest.get('cleanup', {}).get(display)
        if item is None:
            cleanup[display] = dict(verified=False, reason='Missing before/after captures')
            continue
        before, after = image(path(item['before'])), image(path(item['after']))
        if before.shape != dimensions or after.shape != dimensions:
            raise ValueError(f'Cleanup {display} must use complete scene captures')
        changed = difference(before, after)
        cleanup[display] = dict(verified=changed == 0, changed_pixels=changed)
    cleanup_pass = all(r['verified'] for r in cleanup.values())
    if not cleanup_pass:
        failures.append('Exact complete-display cleanup not proved')

    telemetry = [json.loads(line) for line in path(manifest['telemetry']).read_text().splitlines()
                 if line.strip()] if manifest.get('telemetry') else []
    run = [r for r in telemetry if r.get('event') == 'sample' and r.get('phase') == 'running']
    stopped = [r for r in telemetry if r.get('event') == 'stopped']
    memory = dict(verified=False, scope='Native component ownership counters only; not whole guest heap')
    counters = ('allocations', 'frees', 'owned_bytes', 'live_gpu_images', 'private_owners')
    if run and stopped and all(all(k in r for k in counters) for r in run + stopped):
        warmup = float(minimum.get('memory_warmup_seconds', 5))
        steady = [r for r in run if r['monotonic'] >= run[0]['monotonic'] + warmup]
        final = stopped[-1]
        counter_order = all(b['allocations'] >= a['allocations'] and b['frees'] >= a['frees']
                            for a, b in zip(run, run[1:]))
        owned = [r['owned_bytes'] for r in steady]
        memory.update(
            sample_count=len(run), steady_sample_count=len(steady),
            steady_owned_byte_range=[min(owned), max(owned)] if owned else None,
            max_live_gpu_images=max(r['live_gpu_images'] for r in run),
            final={k: final[k] for k in counters},
            verified=len(steady) >= 3 and counter_order and len(set(owned)) == 1
                     and all(0 <= r['live_gpu_images'] <= int(minimum.get('max_live_gpu_images', 3)) for r in run)
                     and all(r['allocations'] >= r['frees'] >= 0 for r in run)
                     and final['allocations'] == final['frees']
                     and final['owned_bytes'] == final['live_gpu_images'] == final['private_owners'] == 0)
    if not memory['verified']:
        failures.append('Native component memory stability/release not proved')

    native_rate = dict(verified=False, source='Native component completed-frame counter; not optical refresh')
    if len(run) > 1 and all('completed_frame' in r and 'monotonic' in r for r in run):
        seconds = run[-1]['monotonic'] - run[0]['monotonic']
        delta = run[-1]['completed_frame'] - run[0]['completed_frame']
        if seconds > 0 and delta >= 0 and all(b['monotonic'] > a['monotonic'] and b['completed_frame'] >= a['completed_frame'] for a,b in zip(run,run[1:])):
            rate = delta / seconds
            target = float(minimum.get('native_completed_hz', 1))
            native_rate.update(hz=rate, seconds=seconds, completed_frames=delta,
                               requested_minimum_hz=target,
                               verified=rate >= target and seconds >= minimum_duration)
    if not native_rate['verified']:
        failures.append('Requested sustained native completion cadence not proved')

    # Scenarios require a complete display equality check while factory content is
    # active, or an explicit expected custom-frame recovery capture afterward.
    scenarios = []
    for row in manifest.get('scenarios', []):
        checks = []
        for check in row.get('comparisons', []):
            changed = difference(image(path(check['actual'])), image(path(check['expected'])))
            checks.append(dict(label=check['label'], changed_pixels=changed, exact=changed == 0))
        matched_events = [r for r in telemetry if r.get('scenario') == row['name']]
        expected_events = row.get('required_events', [])
        cursor = iter(matched_events)
        event_ok = bool(expected_events) and all(any(r.get('event') == event for r in cursor)
                                                for event in expected_events)
        scenarios.append(dict(name=row['name'], kind=row['kind'], checks=checks,
                              event_sequence_verified=event_ok,
                              verified=bool(checks) and all(c['exact'] for c in checks) and event_ok))
    kinds = {s['kind'] for s in scenarios if s['verified']}
    scenario_pass = {'factory-coexistence', 'failure-recovery'} <= kinds
    if not scenario_pass:
        failures.append('Factory coexistence and/or failure recovery not proved')

    preservation = []
    for row in manifest.get('original_files', []):
        actual = sha(path(row['path']))
        preservation.append(dict(path=row['path'], expected=row['sha256'], actual=actual,
                                 unchanged=actual == row['sha256']))
    original_pass = bool(preservation) and all(r['unchanged'] for r in preservation)
    if not original_pass:
        failures.append('Original input image preservation not proved')

    control = manifest.get('execution', {})
    # These are explicit runner records, not a mathematical proof that another
    # unknown process could never attach. Keep that evidentiary boundary visible.
    control_pass = (control.get('debugger_attached') is False
                    and control.get('host_runtime_memory_writes') == 0
                    and control.get('host_directed_native_calls') == 0
                    and control.get('native_loop_in_guest') is True
                    and control.get('physical_vehicle_contact') is False
                    and bool(control.get('launch_record')))
    if control.get('launch_record'):
        launch = json.loads(path(control['launch_record']).read_text())
        control_pass = control_pass and bool(launch.get('argv'))
    if not control_pass:
        failures.append('Debugger-free guest-owned execution provenance incomplete')
    errors = manifest.get('errors', []) + [r for r in telemetry if r.get('event') == 'unexpected_error']
    if errors:
        failures.append('Unexpected experiment errors present')
    return dict(
        accepted=not failures, failures=failures,
        rendering=dict(verified=render_pass, captures=len(captures), distinct_frames=distinct,
                       exact_frames=sum(r['exact'] for r in captures), ordered=order,
                       duration_seconds=duration, sampled_scene_hz=observed_hz),
        native_completion_rate=native_rate, memory=memory, cleanup=cleanup,
        scenarios=scenarios, original_image_preservation=preservation,
        debugger_free_runner_record_verified=control_pass, errors=errors, frames=captures,
        limits=['Sampled scene captures do not prove every presented hardware frame or optical refresh.',
                'Component counters do not establish whole-system heap leak freedom.',
                'Modified-emulator success is not a stock external binding or car installation qualification.',
                'Debugger absence is supported by runner control records, not inferred from correct pixels.'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    result = analyze(args.manifest.resolve())
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'frames'}, indent=2))
    return 0 if result['accepted'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
