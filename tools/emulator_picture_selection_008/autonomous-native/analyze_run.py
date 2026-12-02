#!/usr/bin/env python3
"""Audit saved native-client evidence, including every capture and native heap.

Does not contact emulator. Missing categories stay unverified; observed cache
retention is reported rather than silently allowed as leak-free cleanup.
"""
import argparse
import json
import shlex
from pathlib import Path
import numpy as np
from PIL import Image
from analyze import analyze, difference
from expected import decode_frame, expected_frame

METRICS = ('in_use_bytes', 'used_chunk_count', 'footprint_bytes', 'managed_bytes')


def heap_trend(rows, tolerance=0):
    valid = [r for r in rows if not r.get('error')]
    errors = [r for r in rows if r.get('error')]
    baseline = next((r for r in valid if r['label'] == 'baseline'), None)
    final = next((r for r in reversed(valid) if r['label'] == 'cleared'), None)
    steady = [r for r in valid if r['label'].startswith('running-')]
    result = dict(verified=False, sample_errors=errors, steady_samples=len(steady),
                  allowed_steady_in_use_range_bytes=tolerance,
                  scope='Native HMI allocator; excludes GPU device pools and other heaps',
                  snapshots_atomic=False)
    if baseline and final:
        delta = {k: final[k] - baseline[k] for k in METRICS}
        result.update(final_minus_baseline=delta, exact_final_baseline=all(v == 0 for v in delta.values()))
    if steady:
        result['steady_ranges'] = {k: [min(r[k] for r in steady), max(r[k] for r in steady)] for k in METRICS}
        result['steady_last_minus_first'] = {k: steady[-1][k] - steady[0][k] for k in METRICS}
        result['steady_duration_seconds'] = steady[-1]['monotonic'] - steady[0]['monotonic']
    result['steady_range_verified'] = (len(steady) >= 3 and not errors
                          and result['steady_ranges']['in_use_bytes'][1] - result['steady_ranges']['in_use_bytes'][0] <= tolerance)
    result['verified'] = result['steady_range_verified'] and result.get('exact_final_baseline', False)
    if baseline and final and not result['exact_final_baseline']:
        result['retention_note'] = 'Baseline differs after cleanup. Warmup/cache retention is a hypothesis requiring a repeated warmed-baseline control, not an accepted exception.'
    return result


def execution_record(scene, control):
    launch = json.loads((scene / control['launch']).read_text())
    rows = [json.loads(s) for s in (scene / control['qmp']).read_text().splitlines() if s.strip()]
    violations = []
    argv = launch.get('argv', [])
    if not argv or any(a in ('-gdb', '-s', '-S') or a.startswith('-gdb=') for a in argv):
        violations.append('Missing command or debugger/start-paused option present')
    if launch.get('debugger_attached') is not False:
        violations.append('Launch receipt does not explicitly report debugger absence')
    for i, row in enumerate(rows):
        req = row['request']; command = req['execute']
        allowed = command in ('qmp_capabilities', 'query-status')
        if command == 'human-monitor-command':
            args = shlex.split(req.get('arguments', {}).get('command-line', ''))
            try:
                allowed = args == ['info', 'registers'] or (len(args) == 4 and args[0] == 'pmemsave' and int(args[1], 0) >= 0 and 0 < int(args[2], 0) <= 128 * 1024 * 1024 and Path(args[3]).is_absolute())
            except ValueError:
                allowed = False
        if not allowed or 'error' in row.get('reply', {}):
            violations.append(f'QMP record {i}: disallowed command or failed reply')
    return dict(verified=bool(rows) and not violations, qmp_records=len(rows), violations=violations,
                scope='Recorded launch and observation commands only; not proof against an unrecorded process')


def audit(scene):
    manifest_path = scene / 'acceptance-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    core = analyze(manifest_path)
    control = manifest.get('execution', {})
    if control.get('launch') and control.get('qmp'):
        execution = execution_record(scene, control)
        core['execution_observation_audit'] = execution
        core['debugger_free_runner_record_verified'] = execution['verified']
        if execution['verified']:
            core['failures'] = [s for s in core['failures'] if s != 'Debugger-free guest-owned execution provenance incomplete']
    captures = []
    states = json.loads((scene / 'native-samples.json').read_text()) if (scene / 'native-samples.json').exists() else []
    for path in sorted(scene.glob('native-*-hud.png')):
        if 'cleared' in path.name:
            continue
        crop = Image.open(path).convert('RGB').crop((36,54,444,186))
        index = int(path.name.split('-')[1])
        state = states[index] if index < len(states) else {}
        row = dict(file=path.name, exact=False, native_phase=state.get('phase_name', state.get('phase')), native_frames=state.get('frames'))
        try:
            frame = decode_frame(crop)
            count = difference(np.asarray(crop), np.asarray(expected_frame(frame).convert('RGB')))
            row.update(frame=frame, changed_pixels=count, exact=count == 0)
        except ValueError as exc:
            row['error'] = str(exc)
        captures.append(row)
    core['all_saved_capture_audit'] = dict(verified=bool(captures) and all(r['exact'] for r in captures),
                                         samples=len(captures), exact_samples=sum(r['exact'] for r in captures), phase_counts={str(p):sum(r['native_phase']==p for r in captures) for p in {r['native_phase'] for r in captures}}, mismatches=[r for r in captures if not r['exact']])
    if not core['all_saved_capture_audit']['verified']:
        core['failures'].append('One or more saved custom-scene captures fail the independent exact comparison')
    heap_path = scene / 'heap-samples.json'
    core['native_heap'] = heap_trend(json.loads(heap_path.read_text())) if heap_path.exists() else dict(verified=False, reason='Missing native heap samples')
    core['native_heap']['numerical_stability_verified'] = core['native_heap']['verified']
    core['native_heap']['active_rendering_verified'] = core['rendering']['verified'] and core['native_completion_rate']['verified']
    core['native_heap']['verified'] = core['native_heap']['verified'] and core['native_heap']['active_rendering_verified']
    if not core['native_heap']['verified']:
        core['failures'].append('Native heap steady range and exact baseline cleanup not proved')
    report = scene / 'native-report.json'
    if report.exists():
        errors = json.loads(report.read_text()).get('errors', [])
        if errors:
            core['errors'].extend(errors); core['failures'].append('Native client reports errors')
    factory_path = scene / 'factory-coexistence.json'
    if factory_path.exists():
        factory = json.loads(factory_path.read_text())
        checks = []
        for row in factory.get('comparisons', []):
            actual = np.asarray(Image.open(scene / row['actual']).convert('RGB'))
            expected = np.asarray(Image.open(scene / row['expected']).convert('RGB'))
            count = difference(actual, expected)
            checks.append(dict(label=row['label'], changed_pixels=count, exact=count == 0))
        for display in ('hud', 'cluster'):
            actual = np.asarray(Image.open(scene / f'coexist-cleared-{display}.png').convert('RGB'))
            expected = np.asarray(Image.open(scene / f'coexist-baseline-{display}.png').convert('RGB'))
            count = difference(actual, expected)
            checks.append(dict(label=f'factory-cleanup-{display}', changed_pixels=count, exact=count == 0))
        core['factory_popup_audit'] = dict(verified=bool(checks) and all(r['exact'] for r in checks) and not factory.get('errors'), cooperative_controller=factory.get('cooperative_controller', False), scope=factory.get('scope'), checks=checks, errors=factory.get('errors', []))
        if not core['factory_popup_audit']['verified']:
            core['failures'].append('Recorded factory popup scenario failed independent pixel comparison')
    core['accepted'] = not core['failures']
    return core


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene', type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    r = audit(a.scene.resolve())
    a.output.write_text(json.dumps(r, indent=2) + '\n')
    print(json.dumps(dict(accepted=r['accepted'], failures=r['failures'], rendering=r['rendering'], native_heap=r['native_heap']), indent=2))
    raise SystemExit(0 if r['accepted'] else 2)
