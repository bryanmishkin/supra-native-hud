#!/usr/bin/env python3
"""Build a pinned worker-only correction kit offline; no target I/O."""
import argparse,json,shutil
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v24_baseline import contract,CORRECTED_WORKER
from v2_upgrade import load,sync_support
from v24_menu_upgrade import load_package as old_menu,CANDIDATE,FILES,DEST
from v241_menu_verify import load_package

def prepare(baseline,menu,worker,runtime,out):
    from audit_target import audit
    if out.exists():raise ValueError('Refuse to overwrite kit')
    original=load(baseline);sync_support(baseline);old_menu(menu)
    if original['format']!='supra-v24-upgrade-1':raise ValueError('Wrong installed candidate package')
    hashes,paths=contract()
    sources={n:baseline/('v2' if n in NAMES else 'v1')/n for n in hashes}
    for n,p in sources.items():
        if p.is_symlink() or sha(p)!=hashes[n]:raise ValueError('Wrong rollback: '+n)
    if worker.is_symlink() or sha(worker)!=CORRECTED_WORKER:raise ValueError('Unreviewed candidate')
    gate=audit(worker,runtime)
    if not gate['static_gate_passed']:raise ValueError('Target static audit failed')
    out.mkdir(parents=True,mode=0o700)
    for n in ('v1','v2','unchanged-menu'):(out/n).mkdir(mode=0o700)
    for n,p in sources.items():shutil.copyfile(p,out/'v1'/n)
    shutil.copyfile(sources[NAMES[0]],out/'v2'/NAMES[0]);shutil.copyfile(worker,out/'v2'/NAMES[1])
    m=dict(format='supra-v241-upgrade-1',baseline_version='2.4',candidate_version='2.4.1',
        public_baseline='2.1-candidate',public_candidate='2.1-corrected-candidate',v1=hashes,paths=paths,
        v2={n:sha(out/'v2'/n) for n in NAMES},changed_installed_files=[paths[NAMES[1]]],
        menus_unchanged=True,supervisor_unchanged=True,settings_preserved=True,
        permanent_startup_preserved=True,firmware_modified=False,installed=False,released=False,
        qualification='Original car service probe plus measured-timing host replay; corrected target binary not yet executed on the head unit.')
    (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    (out/'audit.json').write_text(json.dumps(gate,indent=2)+'\n')
    for n in ('support','sync-tool.json','sync-audit.json'):
        p=baseline/n
        if p.is_dir():shutil.copytree(p,out/n)
        else:shutil.copyfile(p,out/n)
    for n in FILES:shutil.copyfile(menu/n,out/'unchanged-menu'/n)
    (out/'unchanged-menu/menu-install.json').write_text(json.dumps(dict(format='supra-v241-unchanged-menu-1',destination=DEST,sha256=CANDIDATE,instrumented=False),indent=2)+'\n')
    package_controller(out);load(out);load_package(out/'unchanged-menu')
    shutil.copyfile(Path(__file__).resolve().parents[1]/'docs/NEXT-FACTORY-METRICS-UPGRADE.md',out/'README.md')
    (out/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
    return m

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('baseline','menu','worker','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();print(json.dumps(prepare(a.baseline,a.menu,a.worker,a.runtime,a.output),indent=2))
