#!/usr/bin/env python3
"""Assemble reviewed HUD pair, repaired-V2.1 rollback and production menu offline."""
import argparse,hashlib,json,shutil
from pathlib import Path
from v2_upgrade import load
from v22_menu_install import FILES,DEST,PRODUCTION,FRAMEWORK,HMI,load_package

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare(hud,menu,evidence,production_evidence,out):
    m=load(hud)
    if m['format']!='supra-v22-upgrade-1':raise ValueError('Requires the exact V2.2/repaired-V2.1 kit')
    if sha(menu/'libSupraV22Settings.so')!=PRODUCTION:raise ValueError('Wrong production library; never install the rehearsal')
    analysis=json.loads((evidence/'analysis.json').read_text())
    if not analysis.get('passed') or analysis.get('controls')!=4:raise ValueError('Combined evidence has not passed')
    production=json.loads(production_evidence.read_text())
    if not production.get('passed') or not production.get('native_factory_entry') or production.get('added_rehearsal_events'):
        raise ValueError('Exact production menu entry has not passed')
    if production['production_package']!={n:sha(menu/n) for n in FILES}:raise ValueError('Production native check used different files')
    out.mkdir(parents=True,exist_ok=False);repo=Path(__file__).resolve().parents[1]
    shutil.copytree(hud,out/'hud-upgrade',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for n in ('v22_menu_install.py','v2_upgrade.py'):
        shutil.copyfile(repo/'tools'/n,out/'hud-upgrade/tools'/n)
    shutil.copyfile(repo/'docs/V2-2-INSTALL-KIT-README.md',out/'hud-upgrade/README.md')
    dest=out/'native-menu';dest.mkdir()
    for n in FILES:shutil.copyfile(menu/n,dest/n)
    contract=dict(format='supra-v22-menu-1',destination=DEST,sha256={n:sha(dest/n) for n in FILES},
        entry='Media/Radio',instrumented=False,firmware_or_startup_change=False,
        expected_runtime={'/opt/hmi/ID5/bin/HmiMain3D':HMI,'/opt/hmi/ID5/lib/libAppFramework.A.so':FRAMEWORK},
        production_package_executed_in_emulator=True,target_runtime_executed=False,physical_controller_verified=False,
        combined_evidence_sha256=sha(evidence/'analysis.json'),
        deployment_gates=['Fresh runtime and repaired V2.1 identities','Absent plugin destination and no concurrent plugin installer',
                          'Fresh plugin filesystem mount/space/permissions review; no automatic remount',
                          'Authorized parked trial and owner normal restart','Physical menu input, shared preference writes and full-reboot persistence'],
        rollback='Rename exact five-file owned directory outside Plugins, preserving preferences; separately restore repaired V2.1 pair')
    (dest/'menu-install.json').write_text(json.dumps(contract,indent=2)+'\n');load_package(dest)
    shutil.copyfile(menu/'abi-audit.json',dest/'abi-audit.json')
    shutil.copyfile(evidence/'analysis.json',out/'combined-menu-hud-evidence.json')
    shutil.copyfile(production_evidence,out/'production-menu-evidence.json')
    shutil.copyfile(repo/'docs/V2-2-INSTALL-REVIEW-2026-12-07.md',out/'README.md')
    for parent in (out,out/'hud-upgrade'):
        for n in ('V2-2-INSTALL-REVIEW-2026-12-07.md','V2-2-MENU-HUD-COMBINED-2026-12-07.md'):
            shutil.copyfile(repo/'docs'/n,parent/n)
    # Regenerate the copied HUD checksum list after refreshing only its tools/docs.
    for directory in (out/'hud-upgrade',out):
        (directory/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(directory).as_posix()+'\n' for p in sorted(directory.rglob('*')) if p.is_file() and p!=directory/'SHA256SUMS'))
    return dict(output=str(out),menu_library=PRODUCTION,hud=m['v2'],rollback_version=m['baseline_version'],files=sum(p.is_file() for p in out.rglob('*')),car_changed=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('hud','menu','evidence','production-evidence','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();print(json.dumps(prepare(a.hud,a.menu,a.evidence,a.production_evidence,a.output),indent=2))
