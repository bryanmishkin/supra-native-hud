#!/usr/bin/env python3
"""Repackage exact installed handoff repair; no rebuild, network or car I/O."""
import argparse
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path
from package_public_v21 import write_archive
from package_public_v2 import COMMON, CURRENT, MENU, read, sha
from verify_installed_v241_handoff_baseline import contract, PRESERVED

PRIOR_ARCHIVE = '3570a4b907bbbafbb43dc1f54c5ef4998cccc75b4edc82d9e0f17bb564762ad9'
REPAIR_COMMIT = '6dff68597c5e680c32a8006d20dd697cd2aa3688'


def package(repo, previous, repair, source_hashes, out):
    if out.exists():
        raise ValueError('Refuse existing release output')
    if sha(read(previous)) != PRIOR_ARCHIVE:
        raise ValueError('Not the verified original public2.1.0 archive')
    identities = json.loads(read(source_hashes))
    required = {'tools/navigation_handoff_hook.cpp', 'src/factory_lease.cpp',
                'src/factory_lease.hpp', 'tools/supra_resident.cpp',
                'environment/build-handoff-recovery.sh', 'environment/test-broker-recovery.sh'}
    if set(identities) != required:
        raise ValueError('Incomplete repair source provenance')
    for name, expected in identities.items():
        original = subprocess.check_output(['git', 'show', REPAIR_COMMIT+':'+name], cwd=repo)
        if sha(original) != expected:
            raise ValueError('Repair source mismatch: '+name)
    accepted, _ = contract()
    payload = {}
    with zipfile.ZipFile(previous) as z:
        prefix = 'Supra-HUD-2.1.0-Runtime/'
        manifest = json.loads(z.read(prefix+'manifest.json'))
        for name in COMMON+CURRENT:
            content = read(repair/name) if name in PRESERVED else z.read(prefix+'runtime/'+name)
            if sha(content) != accepted[name]:
                raise ValueError('Installed component mismatch: '+name)
            payload['runtime/'+name] = content
        for name in MENU:
            key = 'menu/SupraV22Settings/'+name
            content = z.read(prefix+key)
            if sha(content) != manifest['sha256'][key]:
                raise ValueError('Menu mismatch: '+name)
            payload[key] = content
        for name in ('production-source-sha256.json','THIRD_PARTY_NOTICES.md','vendor/nbt/LICENSE.md'):
            payload[name] = z.read(prefix+name)
            if sha(payload[name]) != manifest['sha256'][name]:
                raise ValueError('Original provenance mismatch')
    for name, source in [('README.md','RELEASE-2.1.1.md'),('INSTALL.md','INSTALL-2.1.1.md'),('UPGRADE.md','UPGRADE-2.1.1.md')]:
        payload[name] = read(repo/'docs'/source)
    payload['handoff-source-sha256.json'] = read(source_hashes)
    metadata = dict(format='supra-public-runtime-2',release_version='2.1.1',
        internal_version='2.4.1+handoff-20261209',tag='v2.1.1',
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),
        compiled_worker_source_commit=manifest['source_commit'],compiled_handoff_source_commit=REPAIR_COMMIT,
        binary_rebuild=False,geometry=[230,36],internal_names_preserved=True,
        owner_reports_two_completed_drives=True,known_intermittent_dropouts=True,
        further_stabilization_included=False,ramp_included=False,
        scope='Exact installed repaired runtime; bounded road improvement, not fault-free endurance; matched private installation/repair required')
    out.mkdir(parents=True)
    result=write_archive(out,'Supra-HUD-2.1.1-Runtime',payload,
        {'runtime/'+n for n in COMMON+CURRENT}|{'menu/SupraV22Settings/libSupraV22Settings.so'},metadata)
    (out/'SHA256SUMS.txt').write_text(result['sha256']+'  '+result['archive']+'\n')
    report=dict(metadata,archive=result,components={n:accepted[n] for n in COMMON+CURRENT},
                changed_components=list(PRESERVED),private_inputs_included=False)
    (out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('previous','repair','source-hashes','output'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(package(Path(__file__).resolve().parents[1],a.previous,a.repair,a.source_hashes,a.output),indent=2))
