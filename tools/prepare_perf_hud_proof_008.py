#!/usr/bin/env python3
"""Build a replayable offline perf-HUD proof bundle; never contacts the car."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--decoded', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    tools = Path(__file__).resolve().parent
    image = a.decoded / '5ffc-49800000.bin'
    data = a.decoded / '5ffc-4a450000.bin'
    aux = a.decoded / '5ffb-01000000-flash.bin'
    jobs = [
        ('verify_hud_asset_package_008.py', ['--image', image, '--output', a.output / 'package']),
        ('verify_hud_perf_bitmap_008.py', ['--image', image, '--output', a.output / 'perf']),
        ('verify_hud_perf_numeric_008.py', ['--image', image, '--output', a.output / 'numeric']),
        ('verify_hud_perf_command_008.py', ['--image', image, '--data', data, '--output', a.output / 'command.json']),
        ('verify_hud_ingress_boundaries_008.py', ['--image', image, '--data', data, '--aux', aux, '--output', a.output / 'ingress.json']),
        ('verify_hud_mode_writes_008.py', ['--aux', aux, '--output', a.output / 'mode-writes.json']),
    ]
    checks = []
    for tool, arguments in jobs:
        command = [sys.executable, str(tools / tool), *map(str, arguments)]
        result = subprocess.run(command, text=True, capture_output=True, timeout=180)
        (a.output / (tool + '.log')).write_text(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError(f'{tool} failed; retain log and stop')
        checks.append({'tool': tool, 'exit_code': result.returncode})
        print(result.stdout.strip(), flush=True)
    # A successful negative test must never become admission to draw.
    command_report = json.loads((a.output / 'command.json').read_text())
    assert command_report['custom_display_selected'] is False
    verdict = {
        'schema': 1, 'offline_checks_passed': checks,
        'performance_fixture': {'size': [408, 132], 'A_rpm_simulated': 4250,
                                'B_rpm_simulated': 6200, 'psi': 'unavailable'},
        'proved': ['owned native package registration and full bitmap construction',
                   'exact A/B pixels and named-provider cache removal',
                   'list aggregation cache and RLE decode of full A/B images',
                   'native command rejection despite registered custom package',
                   'mode-byte writes/readback/restoration in emulated storage'],
        'car_ready': False,
        'missing': ['externally reachable owned upload-to-windshield binding',
                    'selection and withdrawal of that binding through the same external interface',
                    'factory-warning priority and failure recovery for that interface'],
        'do_not_substitute': ['factory patterns', 'strip or Hz trials', 'a mode-byte read',
                              'an internal callback invocation', 'a shared list-state reset'],
        'vehicle_contact': False, 'installed_V1_changed': False,
        'runtime_versions': {name: importlib.metadata.version(name) for name in ('unicorn', 'Pillow')},
    }
    (a.output / 'READINESS.json').write_text(json.dumps(verdict, indent=2) + '\n')
    (a.output / 'START-HERE.txt').write_text(
        'OFFLINE PROOF BUNDLE — NOT A CAR EXECUTION KIT\n'
        'Open perf/perf-0.png and perf/perf-1.png for the original A/B fixtures.\n'
        'READINESS.json distinguishes proved stages from the missing external binding.\n'
        'command.json records native rejection, not successful custom display selection.\n'
        'Do not send CE51 packages, native addresses, or mode writes to the car.\n'
        'V1 remains unchanged. No repeat factory, strip or Hz case is included.\n')
    inventory = {str(f.relative_to(a.output)): hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in sorted(a.output.rglob('*')) if f.is_file()}
    (a.output / 'SHA256.json').write_text(json.dumps(inventory, indent=2) + '\n')
    print('Offline proof bundle complete; external custom windshield selection is not yet proved.')


if __name__ == '__main__':
    main()
