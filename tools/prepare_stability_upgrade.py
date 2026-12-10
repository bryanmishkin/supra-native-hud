#!/usr/bin/env python3
"""Prepare an exact paired stabilization upgrade and rollback, offline only."""
import argparse,json,shutil,zipfile
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v241_handoff_baseline import contract,REVISION,PRESERVED
from stability_upgrade_contract import FORMAT,VERSION,PUBLIC_VERSION,CANDIDATES
from v2_upgrade import load,sync_support
from v241_menu_verify import load_package

def prepare(baseline,menu,resident,worker,runtime,out):
    from audit_target import audit
    if out.exists() or out.with_suffix('.zip').exists():raise ValueError('Refuse existing kit/archive')
    old=load(baseline);h,paths=contract()
    if old.get('baseline_revision')!=REVISION or old['v1']!=h:raise ValueError('Not the exact repaired baseline')
    load_package(menu);sync_support(baseline)
    sources={n:baseline/'v1'/n for n in h}
    for n,p in sources.items():
        if p.is_symlink() or sha(p)!=h[n]:raise ValueError('Rollback mismatch: '+n)
    candidates=dict(zip(NAMES,(resident,worker)))
    audits={}
    for n,p in candidates.items():
        if p.is_symlink() or sha(p)!=CANDIDATES[n]:raise ValueError('Unreviewed candidate: '+n)
        audits[n]=audit(p,runtime)
        if not audits[n]['static_gate_passed']:raise ValueError('Target audit failed: '+n)
    out.mkdir(parents=True,mode=0o700)
    for v in ('v1','v2'):(out/v).mkdir(mode=0o700)
    for n,p in sources.items():shutil.copyfile(p,out/'v1'/n)
    for n,p in candidates.items():shutil.copyfile(p,out/'v2'/n)
    m=dict(format=FORMAT,baseline_revision=REVISION,baseline_version='2.4.1',candidate_version=VERSION,
        public_baseline='2.1.1',public_candidate=PUBLIC_VERSION,v1=h,paths=paths,v2=CANDIDATES,
        preserved_components={n:d for n,d in PRESERVED.items() if n not in NAMES},
        menus_unchanged=True,settings_preserved=True,permanent_startup_preserved=True,
        firmware_modified=False,installed=False,released=False,
        changed_installed_files=[paths[n] for n in NAMES],
        qualification='Host recovery and transaction tests; QNX static ABI/import checks. Target execution and road validation pending.')
    (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(out/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
    for n in ('support','sync-tool.json','sync-audit.json'):
        p=baseline/n
        if p.is_dir():shutil.copytree(p,out/n)
        else:shutil.copyfile(p,out/n)
    shutil.copytree(menu,out/'unchanged-menu',ignore=shutil.ignore_patterns('__pycache__'))
    package_controller(out);load(out);load_package(out/'unchanged-menu')
    repo=Path(__file__).resolve().parents[1]
    shutil.copyfile(repo/'docs/NEXT-STABILITY-UPGRADE.md',out/'README.md')
    (out/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
    archive=out.with_suffix('.zip')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.rglob('*')):
            if p.is_file():z.write(p,out.name+'/'+p.relative_to(out).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for p in out.rglob('*'):
            if p.is_file():assert z.read(out.name+'/'+p.relative_to(out).as_posix())==p.read_bytes()
    return dict(manifest=m,archive_sha256=sha(archive),archive_bytes=archive.stat().st_size,archive_readback_verified=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('baseline','menu','resident','worker','runtime','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();print(json.dumps(prepare(a.baseline,a.menu,a.resident,a.worker,a.runtime,a.output),indent=2))
