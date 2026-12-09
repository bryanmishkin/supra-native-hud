#!/usr/bin/env python3
"""Prepare a private review kit; no network, target writes or fault clearing.

This is deliberately not a v2_upgrade manifest: that controller does not replace
the existing factory handoff library or authorize recovery of this fault latch.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from verify_installed_v241_baseline import contract

CANDIDATES = {
    'libsupra-navigation-handoff-experimental.so': 'e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676',
    'supra-resident-qnx': '29e7e82a480877ef97478612d4db302c1705b4d7266a65be8e81fda355b3a6cf',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def prepare(candidate, baseline, audit, output, rehearsal=None):
    accepted, paths = contract()
    report = json.loads(audit.read_text())
    assert len(report) == 2 and all(r['static_gate_passed'] for r in report)
    assert {Path(r['candidate']['file']).name: r['candidate']['sha256'] for r in report} == CANDIDATES
    rehearsed = None
    if rehearsal is not None:
        rehearsed = json.loads(rehearsal.read_text())
        assert rehearsed['candidate_sha256'] == CANDIDATES
        assert rehearsed['transaction_source_sha256'] == sha(Path(__file__).with_name('handoff_repair_transaction.py'))
        assert rehearsed['actual_candidate_bytes'] and rehearsed['actual_filesystem']
        assert rehearsed['passed'] == len(rehearsed['cases']) and all(r['passed'] for r in rehearsed['cases'])
    for name, digest in CANDIDATES.items():
        assert sha(candidate / name) == digest, 'Candidate changed: ' + name
        assert sha(baseline / name) == accepted[name], 'Rollback changed: ' + name
    output.mkdir(exist_ok=False)
    for directory, source in [('candidate', candidate), ('rollback', baseline)]:
        (output / directory).mkdir()
        for name in CANDIDATES:
            shutil.copyfile(source / name, output / directory / name)
    shutil.copyfile(audit, output / 'static-audit.json')
    if rehearsed:
        shutil.copyfile(rehearsal, output / 'transaction-rehearsal.json')
    manifest = dict(format='supra-handoff-review-1', baseline_public_version='2.1.0',
                    candidates=CANDIDATES, baseline={n: accepted[n] for n in CANDIDATES},
                    paths={n: paths[n] for n in CANDIDATES},
                    unchanged_contract={n: d for n, d in accepted.items() if n not in CANDIDATES},
                    observed_fault='factory send without pre-send coverage',
                    observed_cleanup_proven=True, target_execution=False,
                    transaction_core_host_cases=rehearsed['passed'] if rehearsed else 0,
                    installation_controller_qualified=False, installed_files_changed=False,
                    firmware_changes=False, settings_changes=False, startup_changes=False)
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (output / 'README.md').write_text('''# Private handoff correction review kit

Only the existing handoff library and supervisor change. The 2.1 worker,
menus, saved settings, original factory executables and startup configuration
remain outside this replacement inventory. The permanent enable token must
remain intact. This kit includes the byte-exact current two-file rollback.

The binaries compiled and passed static retained-library checks. Local socket
tests and supervisor evidence tests passed; these binaries have not run on the
head unit. The Linux backlog test does not identify the car's original errno.

Do not feed this manifest to the normal worker/menu upgrade or remove the fault
marker by hand. The current car remains persistently inhibited after the owner
canceled restoration. The pinned transaction core has an optional attached host
filesystem rehearsal. Its process/runtime/receiver-ownership gates are modeled
there and must be implemented against the verified target session before use.
Remaining physical qualification: fresh baseline and clean-ownership checks; isolated target loading
and handoff checks; preservation/archiving of the specific fault; normal owner
restart to load the changed library; then health and factory-return checks.
Unknown ownership, changed files or a different fault must stop that repair.

No connection, installation, fault reset, restart or settings change was made
to produce this kit. It is a review artifact, not a release or deployment claim.
''')
    for version, expected in [('candidate', CANDIDATES), ('rollback', manifest['baseline'])]:
        assert all(sha(output / version / n) == h for n, h in expected.items())
    return manifest

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('candidate', 'baseline', 'audit', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--rehearsal', type=Path)
    args = parser.parse_args()
    result = prepare(args.candidate, args.baseline, args.audit, args.output, args.rehearsal)
    print(json.dumps(dict(output=str(args.output), replacements=list(result['candidates']),
                          exact_rollback_verified=True, target_execution=False)))
