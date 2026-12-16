#!/usr/bin/env python3
"""Read-only audit of the existing 14 December logs; never contacts a vehicle.

Results are private evidence. Zero engine speed is not an ignition/sleep witness;
the retained iAP2 battery updates are phone accessory messages, not vehicle SoC.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--recording', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    base = a.recording / 'logs-before'
    manifest = json.loads((base / 'manifest.json').read_text())
    result = {'source_manifest_sha256': digest((base / 'manifest.json').read_bytes()),
              'verified_outputs': 0, 'zero_rpm_files': [], 'system_records': [],
              'limits': ['No identified warning event or undisturbed locked-sleep window.',
                         'Zero RPM does not establish ignition, sleep, or battery drain.',
                         'Phone accessory battery reports do not establish vehicle state of charge.']}
    for record in manifest['files']:
        for field, checksum in (('stdout', 'sha256'), ('stderr', 'stderr_sha256')):
            data = (base / 'raw' / record[field]).read_bytes()
            assert digest(data) == record[checksum], record[field]
            result['verified_outputs'] += 1
        zero = []
        data = (base / 'raw' / record['stdout']).read_bytes()
        for line_no, line in enumerate(data.decode('utf-8', 'replace').splitlines(), 1):
            try:
                row = json.loads(line)
            except (ValueError, TypeError):
                continue
            if isinstance(row, dict) and row.get('rpm') == 0:
                zero.append({'line': line_no, 'sample_ms': row.get('sample_ms'),
                             'monotonic_ms': row.get('monotonic_ms'), 'frame': row.get('frame')})
        if zero:
            result['zero_rpm_files'].append({'source_path': record.get('source_path'),
                'file': record['stdout'], 'sha256': record['sha256'], 'count': len(zero),
                'first': zero[0], 'last': zero[-1], 'rows': zero})
    system = a.recording / 'reboot-evidence'
    commands = json.loads((system / 'commands.json').read_text())
    selected = {'system-log', 'processes', 'system-directory'}
    for record in commands:
        if record['name'] not in selected:
            continue
        data = (system / (record['name'] + '.stdout')).read_bytes()
        assert digest(data) == record['sha256'] and len(data) == record['bytes']
        hits = []
        for n, line in enumerate(data.decode('utf-8', 'replace').splitlines(), 1):
            if re.search(r'battery|OnOffHuOmapApp|DSYSLifecycleControl', line, re.I):
                hits.append({'line': n, 'text': line})
        result['system_records'].append(dict(record, selected_hits=hits))
    (a.out / 'retained-power-evidence.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'verified_outputs': result['verified_outputs'],
                      'zero_rpm_files': len(result['zero_rpm_files']),
                      'zero_rpm_rows': sum(r['count'] for r in result['zero_rpm_files']),
                      'system_records_verified': len(result['system_records'])}))


if __name__ == '__main__':
    main()
