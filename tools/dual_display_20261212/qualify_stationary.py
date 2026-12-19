#!/usr/bin/env python3
"""Require a closed, complete receiver run before preparing a bounded car trial.

Host Screen, telemetry and factory-broker boundaries remain fixtures. This is
not physical transport, all-warning, optical-latency or permanent acceptance.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dual_display_20261212.upgrade import PAIR, HELPER, HELPER_HASH, MENU
from dual_display_20261212.trial_qualification import CHECKS

HOST = {'worker': 'ca58db65b5f2c3fe712984f61ed27b5b7f5cfccad2a4c070348b3fc046924fdf', 'producer': '5bf37a2fb15e031f8034d17811e06c202a41a4f8806032f9592707cae7e45b75', 'resident': '7f2b68269361244edd7a3f4386d4864823e217c3384a2bd38976f0873fbd3f3d'}
GUARDED_RESIDENT = 'd035100e5141fdae7d962ab7cb30e82bc0fd84fec2ea385df322b26f493bfc78'


def qualify(run, baseline):
    evidence = {}
    def keep(path):
        assert path.is_file() and not path.is_symlink(), 'Missing regular evidence: ' + str(path)
        data = path.read_bytes()
        key = str(path.relative_to(run)) if path.is_relative_to(run) else 'baseline/' + path.name
        evidence[key] = hashlib.sha256(data).hexdigest()
        return data
    def read(path):
        return json.loads(keep(path))
    closed = read(run/'paired/boot/exit.json')
    assert closed['returncode'] == 0 and all(closed['originals_unchanged'].values())
    result = read(run/'result.json')
    assert result['passed'] is True and result['failure'] is None
    identity = read(run/'paired/identity.json')
    assert identity['debugger'] is False and identity['receiver_patch'] is False
    assert not identity['extra_graphics_arguments'] and not identity['extra_function_processor_arguments'], 'Acceptance must be untraced'
    configuration = {k: identity[k] for k in ('edge_hold_experiment', 'shared_clock',
                     'link_live_from_reset', 'link_initial_delay_ms', 'adaptive_fp_clock',
                     'aligned_fp_clock', 'host_fp_clock')}
    configuration['request_pin'] = identity.get('request_pin', '1.4')
    assert configuration['request_pin'] in ('1.4', '1.0')
    configuration['qemu_sha256'] = [v for k, v in identity['sha256'].items() if Path(k).name == 'qemu-system-arm']
    assert len(configuration['qemu_sha256']) == 1
    phases = ('first-sustained', 'guarded', 'restart-sustained')
    assert [r['name'] for r in result['steps']] == list(phases)
    serial = keep(run/'paired/boot/supra-mid/run/q_ser0.txt').decode(errors='replace')
    for error in ('WDGM RequestReset', 'WDGM supervision failed', 'gh_VC_StartCapture() failed'):
        assert error not in serial, 'Native failure: ' + error
    base = {}
    for display in ('hud', 'cluster'):
        path = baseline/('00-baseline-'+display+'.png'); keep(path)
        base[display] = Image.open(path).convert('RGB')
    measurements = []
    for name, step in zip(phases, result['steps']):
        p = run/name; r = read(p/'result.json')
        assert step['returncode'] == 0 and step['result'] == r
        assert r['passed'] is True and r['errors'] == [] and r['originals_unchanged'] is True
        assert r['events'] == (9 if name == 'guarded' else 23)
        identities = read(p/'identities.json')
        wanted = dict(HOST)
        if name == 'guarded': wanted['resident'] = GUARDED_RESIDENT
        for exe, digest in wanted.items():
            assert [v for k, v in identities.items() if Path(k).name == exe] == [digest], 'Untested application build'
        log = p/('guard-visible-progress.jsonl' if name == 'guarded' else 'hold-visible-progress.jsonl')
        samples = [json.loads(s) for s in keep(log).decode().splitlines()]
        assert len(samples) > 100 and max(x['unchanged_seconds'] for x in samples) < 5
        assert samples[-1]['source_index'] > samples[0]['source_index']
        row = dict(phase=name, posts=r['posts'], visible_samples=len(samples),
                   maximum_observed_unchanged_seconds=max(x['unchanged_seconds'] for x in samples))
        source_result = read(p/'source-result.json')
        source = [json.loads(line) for line in keep(p/'source.jsonl').decode().splitlines()]
        source_hash = hashlib.sha256(keep(p/'telemetry_source.py')).hexdigest()
        assert source_result['simulation'] is True and source_result['stop_observed'] is True
        assert source_result['period_seconds'] == .1 and source_result['samples'] == len(source)
        assert len(source) > 100 and source_result['maximum_sample_gap_ms'] < 300
        assert [x['index'] for x in source] == list(range(len(source)))
        assert all(0 <= x['published_ms']-x['at_ms'] < 300 for x in source)
        assert configuration.setdefault('telemetry_source_sha256', source_hash) == source_hash
        row['simulated_source'] = source_result
        if name != 'guarded':
            hold = read(p/'endurance.json')
            assert hold['requested_seconds'] == 90 and 90 <= hold['observed_seconds'] < 100 and hold['posts'] >= 700
            row['hold'] = {k: v for k, v in hold.items() if k != 'samples'}
        else:
            assert r['normal_boot_guard'] is True and r['guard_deadline_test'] is True
            guard = read(p/'retained/release/dual-trial-evidence/result.json')
            assert guard['limit_seconds'] == 120 and guard['grace_ms'] == 8000
            assert 120000 <= guard['elapsed_ms'] < 128000 and guard['wait_status'] == 0
            assert all(guard[k] is True for k in ('owned_session', 'process_group_gone', 'native_cleanup_recorded', 'evidence_complete', 'request_consumed'))
            assert all(guard[k] is False for k in ('forced_exit', 'automatic_restore', 'permanent_enable_modified'))
            row['guard'] = {k: v for k, v in guard.items() if k not in ('guard_pid', 'child_pid')}
        label = 'guard-deadline-clean' if name == 'guarded' else '13-final'
        for display in base:
            path = p/(label+'-'+display+'.png'); keep(path)
            assert ImageChops.difference(base[display], Image.open(path).convert('RGB')).getbbox() is None, 'Display not restored'
        measurements.append(row)
    checks = dict.fromkeys(CHECKS, True)
    checks['repeated_fresh_boot'] = False
    return dict(schema=1, scope='offline-stationary-trial', checks=checks,
                runtime=dict(PAIR, **{HELPER: HELPER_HASH}), menu=MENU, evidence=evidence,
                measurements=measurements, physical_transport_verified=False,
                emulator_configuration=configuration,
                permanent_install_qualified=False, spi_wait_209=serial.count('gh_SPI_Wait: 209'),
                limitations=__doc__)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('run', 'repeat-run', 'baseline', 'output'): p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists(), 'Refuse evidence overwrite'
    result = qualify(a.run.resolve(), a.baseline.resolve())
    assert a.run.resolve() != a.repeat_run.resolve(), 'Replication must be a separate boot'
    repeat = qualify(a.repeat_run.resolve(), a.baseline.resolve())
    assert result['runtime'] == repeat['runtime'] and result['menu'] == repeat['menu']
    assert result['emulator_configuration'] == repeat['emulator_configuration'], 'Replication changed emulator configuration'
    result['replication'] = dict(run=a.repeat_run.name, measurements=repeat['measurements'], spi_wait_209=repeat['spi_wait_209'])
    result['evidence'].update({'replication/'+k: v for k, v in repeat['evidence'].items()})
    result['checks']['repeated_fresh_boot'] = True
    a.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(offline_receiver_qualification=True, permanent_install_qualified=False,
                         physical_transport_verified=False, measurements=result['measurements'])))
