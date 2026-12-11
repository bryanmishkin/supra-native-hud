#!/usr/bin/env python3
"""Build and exercise the offline candidate. Outputs/profile stay outside Git.

Requires the existing host C++ compiler and retained private display profile.
Network fixtures bind loopback only; no vehicle or native QNX service is used.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', required=True, type=lambda p: Path(p).resolve())
    parser.add_argument('--out', required=True, type=lambda p: Path(p).resolve())
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    if args.out == repo or repo in args.out.parents:
        parser.error('Evidence directory must be outside the source checkout')
    args.out.mkdir(parents=True, exist_ok=False)
    manifest = dict(base_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip(),
                    profile_sha256=sha(args.profile), runs=[], sources={})
    for folder in ('src', 'tools', 'tests', 'vendor/nbt/src', 'environment'):
        for path in sorted((repo / folder).rglob('*')):
            if path.is_file() and path.suffix in ('.cpp', '.hpp', '.inc', '.py', '.sh'):
                manifest['sources'][str(path.relative_to(repo))] = sha(path)

    def run(name, command, timeout=180):
        start = time.monotonic()
        (args.out / (name + '-command.json')).write_text(json.dumps(command, indent=2) + '\n')
        env = {k: v for k, v in os.environ.items() if not k.startswith('SUPRA_')}
        with (args.out / (name + '.stdout')).open('wb') as stdout, (args.out / (name + '.stderr')).open('wb') as stderr:
            result = subprocess.run(command, cwd=repo, env=env, stdout=stdout, stderr=stderr, timeout=timeout)
        manifest['runs'].append(dict(name=name, exit_code=result.returncode, seconds=time.monotonic()-start))
        (args.out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        print(name, 'passed' if result.returncode == 0 else 'FAILED', flush=True)
        result.check_returncode()

    common = ['c++', '-std=gnu++98', '-Wall', '-Wextra', '-Werror', '-pthread', '-Ivendor/nbt/src', '-Isrc']
    flags = ['-D' + flag for flag in ('SUPRA_TEST', 'SUPRA_MINIMAL_HUD', 'SUPRA_V24', 'SUPRA_V23',
             'SUPRA_V22', 'SUPRA_FACTORY_RPM', 'SUPRA_FACTORY_RPM_FAST', 'SUPRA_FACTORY_RPM_POLL_MS=10',
             'SUPRA_FACTORY_DIAGNOSTICS', 'SUPRA_DIAGNOSTIC_ISOLATION')]
    sources = ['src/hud_core.cpp', 'src/tach_bitmap.cpp', 'src/standalone_wire.cpp', 'src/navigation_guard.cpp',
               'src/factory_rpm.cpp', 'tests/factory_rpm_timing_boundary.cpp']
    for name, source in (('worker', 'tools/supra_standalone.cpp'), ('snapshot', 'tests/test_diagnostic_snapshot.cpp')):
        run('build-' + name, common + flags + sources + [source, '-lpcap', '-o', str(args.out / name)])
    run('build-control', common + [f for f in flags if f != '-DSUPRA_DIAGNOSTIC_ISOLATION'] + sources +
        ['tools/supra_standalone.cpp', '-lpcap', '-o', str(args.out / 'control')])
    run('snapshot', [str(args.out / 'snapshot')])
    for name, source, extra in (
            ('legacy-factory', 'tests/test_factory_diagnostics.cpp', ['-DSUPRA_FACTORY_DIAGNOSTICS']),
            ('legacy-fast-rpm', 'tests/test_fast_factory_rpm.cpp', ['-DSUPRA_FACTORY_RPM_FAST', '-DSUPRA_FACTORY_RPM_POLL_MS=10']),
            ('async-lifetime', 'tests/test_async_boost_lifetime.cpp', [])):
        run('build-' + name, common + extra + [source, '-o', str(args.out / name)])
        run(name, [str(args.out / name)])
    run('baseline-control', [sys.executable, 'tests/diagnostic_isolation_baseline.py', '--worker', str(args.out / 'control'),
                            '--profile', str(args.profile), '--out', str(args.out / 'baseline')])
    run('worker-cases', [sys.executable, 'tests/diagnostic_isolation_worker.py', '--worker', str(args.out / 'worker'),
                        '--profile', str(args.profile), '--out', str(args.out / 'cases')])
    assert sha(args.profile) == manifest['profile_sha256'], 'Private input changed'
    for name, expected in manifest['sources'].items():
        assert sha(repo / name) == expected, 'Source changed during checks: ' + name
    manifest['inputs_unchanged'] = True
    manifest['artifacts'] = {str(p.relative_to(args.out)): sha(p) for p in sorted(args.out.rglob('*'))
                             if p.is_file() and p.name != 'manifest.json'}
    (args.out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
