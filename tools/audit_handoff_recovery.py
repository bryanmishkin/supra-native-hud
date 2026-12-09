#!/usr/bin/env python3
"""Static audit of the existing hook/supervisor replacements; no target execution."""
import argparse
import hashlib
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from audit_target import audit, inspect
from verify_installed_v241_baseline import contract

def flags(path):
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        return dict(flags=elf['e_flags'], osabi=elf['e_ident']['EI_OSABI'])

def check(candidate, baseline, runtime, shared):
    accepted, _ = contract()
    assert hashlib.sha256(baseline.read_bytes()).hexdigest() == accepted[candidate.name]
    previous = inspect(baseline)
    report = audit(candidate, runtime)
    current = report['candidate']
    checks = [c for c in report['checks'] if c['check'] != 'dynamic executable with interpreter']
    checks.append(dict(check='expected ELF loading mode',
                       **{'pass': current['type'] == ('ET_DYN' if shared else 'ET_EXEC')
                          and (current['interpreter'] is None if shared else
                               current['interpreter'] == previous['interpreter'])}))
    checks.append(dict(check='same ABI flags as accepted component',
                       **{'pass': flags(candidate) == flags(baseline)}))
    if shared:
        checks.append(dict(check='same exported hook symbols',
                           **{'pass': set(current['exports']) == set(previous['exports'])}))
    report.update(checks=checks, static_gate_passed=all(c['pass'] for c in checks),
                  baseline_sha256=previous['sha256'], abi=flags(candidate),
                  added_imports=sorted({s['name'] for s in current['imports']} -
                                       {s['name'] for s in previous['imports']}),
                  target_execution=False,
                  limits='Symbol-name/ELF checks against retained libraries, not head-unit loading or road qualification.')
    return report

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate', 'baseline', 'runtime', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    rows = [check(args.candidate / name, args.baseline / name, args.runtime, name.endswith('.so'))
            for name in ('libsupra-navigation-handoff-experimental.so', 'supra-resident-qnx')]
    args.output.write_text(json.dumps(rows, indent=2) + '\n')
    print(json.dumps([dict(file=r['candidate']['file'], sha256=r['candidate']['sha256'],
                           passed=r['static_gate_passed'], added_imports=r['added_imports']) for r in rows]))
    raise SystemExit(0 if all(r['static_gate_passed'] for r in rows) else 1)
