#!/usr/bin/env python3
"""Prepare the exact 2.0.1 -> 2.1.0 worker/menu upgrade offline.

Reuses the existing transaction and its exact menu-before-worker rollback.
Private baseline/configuration/runtime inputs are required and never published.
"""
import argparse,json,shutil
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v231_baseline import contract
from verify_installed_v24_baseline import CORRECTED_WORKER
from v24_menu_upgrade import BASELINE,CANDIDATE,FILES,DEST,load_package
from v2_upgrade import load,sync_support

def prepare(baseline,menu,worker,runtime,out):
    from audit_target import audit
    from audit_v2_settings import audit_settings
    if out.exists():raise ValueError('Refuse to overwrite upgrade kit')
    prior=load(baseline);sync_support(baseline)
    if prior['format']!='supra-v231-upgrade-1':raise ValueError('Exact public2.0.1 baseline kit required')
    hashes,paths=contract()
    sources={n:baseline/('v2' if n in NAMES else 'v1')/n for n in hashes}
    for n,p in sources.items():
        if p.is_symlink() or not p.is_file() or sha(p)!=hashes[n]:raise ValueError('Wrong rollback: '+n)
    if worker.is_symlink() or not worker.is_file() or sha(worker)!=CORRECTED_WORKER:raise ValueError('Not the installed released worker')
    old_menu=baseline/'unchanged-menu'
    for folder,expected in ((old_menu,BASELINE),(menu,CANDIDATE)):
        for n,h in expected.items():
            p=folder/n
            if p.is_symlink() or not p.is_file() or sha(p)!=h:raise ValueError('Wrong menu: '+n)
    audits={NAMES[0]:audit(sources[NAMES[0]],runtime),NAMES[1]:audit(worker,runtime),
            'libSupraV22Settings.so':audit_settings(menu/'libSupraV22Settings.so',runtime)}
    if not all(x['static_gate_passed'] for x in audits.values()):raise ValueError('Target audit failed')
    out.mkdir(parents=True,mode=0o700);hud=out/'hud-upgrade';hud.mkdir()
    for v in ('v1','v2'):(hud/v).mkdir()
    for n,p in sources.items():shutil.copyfile(p,hud/'v1'/n)
    shutil.copyfile(sources[NAMES[0]],hud/'v2'/NAMES[0]);shutil.copyfile(worker,hud/'v2'/NAMES[1])
    manifest=dict(format='supra-public21-upgrade-1',baseline_version='2.3.1',candidate_version='2.4.1',
        public_baseline='2.0.1',public_candidate='2.1.0',v1=hashes,paths=paths,
        v2={n:sha(hud/'v2'/n) for n in NAMES},supervisor_unchanged=True,
        settings_preserved=True,permanent_startup_preserved=True,firmware_modified=False,
        menu_package='../menu-upgrade',installed=False,
        qualification='Exact reference-installed worker/menu. Preparation is not target execution or acceptance on another car.')
    (hud/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (hud/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
    for n in ('support','sync-tool.json','sync-audit.json'):
        p=baseline/n
        if p.is_dir():shutil.copytree(p,hud/n)
        else:shutil.copyfile(p,hud/n)
    dest=out/'menu-upgrade';dest.mkdir();(dest/'rollback').mkdir()
    for n in FILES:
        shutil.copyfile(menu/n,dest/n);shutil.copyfile(old_menu/n,dest/'rollback'/n)
    mm=dict(format='supra-v24-menu-upgrade-1',destination=DEST,baseline=BASELINE,sha256=CANDIDATE,
        instrumented=False,entry='Media/Radio',preferences_retained=True,
        rollback='Restore exact old menu while inhibited, restore read-only protection, then restore worker with this companion package.')
    (dest/'menu-install.json').write_text(json.dumps(mm,indent=2)+'\n')
    package_controller(hud);load(hud);load_package(dest)
    repo=Path(__file__).resolve().parents[1]
    for p in (out/'README.md',hud/'README.md'):shutil.copyfile(repo/'docs/UPGRADE-2.1.md',p)
    for folder in (hud,dest,out):
        (folder/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(folder).as_posix()+'\n'
            for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts))
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('baseline','menu','worker','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();print(json.dumps(prepare(a.baseline,a.menu,a.worker,a.runtime,a.output),indent=2))
