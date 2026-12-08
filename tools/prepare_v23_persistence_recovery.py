#!/usr/bin/env python3
"""Make a private, self-contained host recovery kit; never contacts the car."""
import argparse
import json
from pathlib import Path
import shutil
from v23_persistence_recovery import KIT_SHA, MENU_SHA
from v2_upgrade import load, need, sha
from v23_menu_upgrade import load_package

REPO = Path(__file__).resolve().parents[1]
TOOLS = ('v23_persistence_recovery.py', 'v2_upgrade.py', 'v22_menu_install.py',
         'v23_menu_upgrade.py', 'run_v1_validation.py', 'verify_current_v1_test_baseline.py',
         'verify_installed_v2_baseline.py', 'verify_installed_v21_baseline.py',
         'verify_installed_v22_baseline.py')


def prepare(hud, menu, out):
    need(sha((hud/'manifest.json').read_bytes()) == KIT_SHA, 'Wrong V2.3 HUD manifest')
    need(sha((menu/'menu-install.json').read_bytes()) == MENU_SHA, 'Wrong V2.3 menu manifest')
    load(hud); load_package(menu)  # Verify every candidate and exact rollback byte.
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    for folder in ('tools', 'docs', 'hud-upgrade', 'menu-upgrade'):
        (out/folder).mkdir(mode=0o700)
    paths = [('tools/'+name, REPO/'tools'/name) for name in TOOLS]
    paths += [('docs/'+name, REPO/'docs'/name) for name in
              ('V1-BASELINE.json', 'V1-CURRENT-RECOVERY.json',
               'V2-3-PERSISTENCE-RECOVERY-2026-12-08.md',
               'PERSISTENT-UPGRADES-2026-12-08.md')]
    # Only files required by the exact verifier/rollback are included. No
    # installation, remount, startup edit or target binary upload is performed.
    paths.append(('hud-upgrade/manifest.json', hud/'manifest.json'))
    manifest = load(hud)
    for version in ('v1', 'v2'):
        paths += [('hud-upgrade/'+version+'/'+name, hud/version/name)
                  for name in manifest[version]]
    metadata = load_package(menu)
    paths.append(('menu-upgrade/menu-install.json', menu/'menu-install.json'))
    for name in metadata['sha256']:
        paths.append(('menu-upgrade/'+name, menu/name))
        paths.append(('menu-upgrade/rollback/'+name, menu/'rollback'/name))
    for relative, source in paths:
        target = out/relative; target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        shutil.copy2(source, target)
    (out/'recover.py').write_text('''#!/usr/bin/env python3
"""Offline unless --execute is explicitly supplied; uses an existing SSH master."""
import sys
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'tools'))
from v23_persistence_recovery import main
sys.argv[1:1]=['--hud-kit',str(base/'hud-upgrade'),'--menu-package',str(base/'menu-upgrade')]
main()
''')
    (out/'README.md').write_text('''# V2.3 persistence recovery, not a reinstall

Prepared offline. No vehicle setting has been changed by creating this kit.
The recorded owner-accepted V2.3 trial was never permanently enabled. Exact
V2.3 programs/menus and V2.2 rollback are included for identity verification.
The recovery never uploads them, rearms a trial, clears a fault or restarts.

All three commands below are OFFLINE PLANS by default:

```sh
python3 recover.py inspect
python3 recover.py enable --owner-accepted-recorded-trial
python3 recover.py verify-running
```

At a newly authorized parked ENET session, establish the usual verified SSH
master first. Preserve the new inspection output. Add `--execute`,
`--ssh-socket PATH` and a new `--output DIRECTORY` to each approved phase.
Inspection requires the exact dormant missing-enable state, complete exact
identities/rollback, no fault and both native gates reporting no activation.
If it differs, preserve the specific failure; never erase it or reinstall
automatically. Enable uses the installed native commit helper and exact readback.

After enable is saved, the owner performs one ordinary iDrive restart. This
kit does not restart the car or retrofit running factory processes. With the
dashboard On and ordinary navigation/radio popups closed, use verify-running:
exact enabled bytes, healthy worker, advancing RPM/heartbeat, no quarantine.
It is read-only and contains no five-minute or repeated-radio trial requirement.
Record the owner's visible return separately. Runtime health does not by itself
prove a reboot, windshield pixels or real-world driving reliability.

Do not declare the car completed from this kit's offline tests or a saved marker
alone. Keep the previous V2.2 rollback and any unknown/fault state intact.
Detailed refusal/recovery semantics are in docs/V2-3-PERSISTENCE-RECOVERY-2026-12-08.md.
''')
    # Do not include timestamps or pyc caches in the identity of this portable kit.
    identities = {str(p.relative_to(out)): sha(p.read_bytes())
                  for p in sorted(out.rglob('*')) if p.is_file()}
    (out/'files.json').write_text(json.dumps(identities, indent=2)+'\n')
    return {'files': len(identities), 'files_manifest_sha256': sha((out/'files.json').read_bytes()),
            'target_changed': False, 'runtime_artifacts_replaced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('hud', 'menu', 'out'): p.add_argument(name, type=Path)
    a = p.parse_args(); print(json.dumps(prepare(a.hud, a.menu, a.out)))
