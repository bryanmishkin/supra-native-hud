#!/usr/bin/env python3
"""Prepare repaired public 2.1.0 -> Ramp worker/menu kit offline, no target I/O."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v241_baseline import contract as released_contract,RAMP_WORKER
from verify_installed_v241_handoff_baseline import contract,REVISION,PRESERVED
from ramp_menu_upgrade import BASELINE,CANDIDATE,FILES,DEST,load_package
from v241_menu_verify import load_package as baseline_menu
from v2_upgrade import load,sync_support
RAMP_SOURCE_COMMIT='e1bcb53e2919564aad46832c80825136f9d99f38'

def evidence(repo,folder):
    identities=json.loads((folder/'final-source-identities.json').read_text())
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only',RAMP_SOURCE_COMMIT,'--','src'],cwd=repo,text=True).splitlines()
    required=set(paths)|{'tools/supra_standalone.cpp','tools/v2_native_settings.cpp'}
    if not required<=set(identities):raise ValueError('Incomplete compiled source provenance')
    for n,h in identities.items():
        p=Path(n)
        if p.is_absolute() or '..' in p.parts:raise ValueError('Invalid compiled source path: '+n)
        original=subprocess.check_output(['git','show',RAMP_SOURCE_COMMIT+':'+p.as_posix()],cwd=repo)
        if hashlib.sha256(original).hexdigest()!=h:raise ValueError('Pinned compiled source differs: '+n)
    proof=json.loads((repo/'docs/evidence/ramp-layout-20261209.json').read_text())
    if proof['target']['worker/supra-cablefree-candidate-qnx']!=RAMP_WORKER or proof['native_menu']['identity']!=CANDIDATE:
        raise ValueError('Qualification artifact differs')
    if not (proof['native_menu']['passed'] and proof['native_menu']['back_and_reopen_retained'] and
            proof['native_menu']['cleanup']['owned_hmi_qemu_or_angle_running'] is False and
            proof['receiver']['unchanged_receiver_inputs'] and len(proof['receiver']['cases'])==2 and
            all(c['both_displays_exactly_restored'] and c['matched_complete_frame_observations']>0 for c in proof['receiver']['cases'])):
        raise ValueError('Incomplete Ramp menu/receiver evidence')
    return proof

def checksums(folder):
    (folder/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(folder).as_posix()+'\n'
       for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts))

def prepare(baseline,handoff,menu,worker,qualified,runtime,out):
    from audit_target import audit
    from audit_v2_settings import audit_settings
    from audit_handoff_recovery import check as audit_handoff
    if out.exists():raise ValueError('Refuse to overwrite upgrade kit')
    prior=load(baseline)
    if prior['format']!='supra-v241-upgrade-1' or sync_support(baseline) is None:raise ValueError('Exact installed 2.1 correction kit with sync support required')
    baseline_menu(baseline/'unchanged-menu')
    repo=Path(__file__).resolve().parents[1];proof=evidence(repo,qualified)
    hashes,paths=contract();released,_=released_contract()
    repair=json.loads((handoff/'manifest.json').read_text())
    if (repair.get('format')!='supra-handoff-review-1' or repair.get('candidates')!=PRESERVED or
        repair.get('baseline')!={n:released[n] for n in PRESERVED} or
        repair.get('paths')!={n:paths[n] for n in PRESERVED}):raise ValueError('Wrong installed handoff repair kit')
    for n in PRESERVED:
        for version,expected in (('candidate',PRESERVED[n]),('rollback',released[n])):
            p=handoff/version/n
            if p.is_symlink() or not p.is_file() or sha(p)!=expected:raise ValueError('Changed repair artifact: '+n)
    sources={n:(handoff/'candidate'/n if n in PRESERVED else baseline/('v2' if n in NAMES else 'v1')/n) for n in hashes}
    for n,p in sources.items():
        if p.is_symlink() or not p.is_file() or sha(p)!=hashes[n]:raise ValueError('Wrong 2.1 rollback: '+n)
    if worker.is_symlink() or not worker.is_file() or sha(worker)!=RAMP_WORKER:raise ValueError('Not the qualified Ramp worker')
    for n,h in CANDIDATE.items():
        p=menu/n
        if p.is_symlink() or not p.is_file() or sha(p)!=h:raise ValueError('Wrong Ramp menu: '+n)
    audits={NAMES[0]:audit(sources[NAMES[0]],runtime),NAMES[1]:audit(worker,runtime),
            'libSupraV22Settings.so':audit_settings(menu/'libSupraV22Settings.so',runtime)}
    hook='libsupra-navigation-handoff-experimental.so'
    audits[hook]=audit_handoff(sources[hook],handoff/'rollback'/hook,runtime,True)
    if not all(x['static_gate_passed'] for x in audits.values()):raise ValueError('Target audit failed')
    out.mkdir(parents=True,mode=0o700);hud=out/'hud-upgrade';hud.mkdir(mode=0o700)
    for n in ('v1','v2'):(hud/n).mkdir(mode=0o700)
    for n,p in sources.items():shutil.copyfile(p,hud/'v1'/n)
    shutil.copyfile(sources[NAMES[0]],hud/'v2'/NAMES[0]);shutil.copyfile(worker,hud/'v2'/NAMES[1])
    manifest=dict(format='supra-ramp-upgrade-1',baseline_version='2.4.1',candidate_version='2.4.2-ramp',
      public_baseline='2.1.0',public_candidate='next-Ramp-candidate',v1=hashes,paths=paths,
      baseline_revision=REVISION,preserved_components=PRESERVED,
      ramp_compiled_source_commit=RAMP_SOURCE_COMMIT,
      v2={n:sha(hud/'v2'/n) for n in NAMES},supervisor_unchanged=True,
      settings_preserved=True,permanent_startup_preserved=True,firmware_modified=False,
      menu_package='../menu-upgrade',installed=False,released=False,
      rollback_style_policy='If current style is Ramp, restore pre-upgrade style or its original absence; preserve all other current settings.',
      qualification='Offline menu and receiver rendering passed; target worker ABI/import checks passed. Physical candidate worker execution and restart remain untested.')
    (hud/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (hud/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
    for n in ('support','sync-tool.json','sync-audit.json'):
        p=baseline/n
        if p.is_dir():shutil.copytree(p,hud/n)
        else:shutil.copyfile(p,hud/n)
    dest=out/'menu-upgrade';dest.mkdir();(dest/'rollback').mkdir()
    for n in FILES:
        shutil.copyfile(menu/n,dest/n);shutil.copyfile(baseline/'unchanged-menu'/n,dest/'rollback'/n)
    (dest/'menu-install.json').write_text(json.dumps(dict(format='supra-ramp-menu-upgrade-1',destination=DEST,
      baseline=BASELINE,sha256=CANDIDATE,instrumented=False,entry='Media/Radio',preferences_retained=True,
      rollback='Restore exact 2.1 menu first, restore read-only storage, then HUD rollback with this package and saved compatible layout.'),indent=2)+'\n')
    package_controller(hud);load(hud);load_package(dest)
    q=out/'qualification';q.mkdir()
    (q/'ramp-evidence.json').write_text(json.dumps(proof,indent=2)+'\n')
    shutil.copyfile(qualified/'final-source-identities.json',q/'compiled-source-identities.json')
    shutil.copyfile(repo/'docs/evidence/handoff-repair-installed-20261209.json',q/'installed-handoff-evidence.json')
    for n in ('prepare_ramp_upgrade.py','audit_target.py','audit_v2_settings.py','audit_handoff_recovery.py'):shutil.copyfile(repo/'tools'/n,hud/'tools'/n)
    for p in (out/'README.md',hud/'README.md'):shutil.copyfile(repo/'docs/NEXT-RAMP-UPGRADE.md',p)
    for p in (hud,dest,out):checksums(p)
    archive=out.parent/(out.name+'.zip')
    if archive.exists():raise ValueError('Refuse to overwrite archive')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.rglob('*')):
            if p.is_file():z.write(p,out.name+'/'+p.relative_to(out).as_posix())
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise ValueError('ZIP readback failed')
        for p in out.rglob('*'):
            if p.is_file() and z.read(out.name+'/'+p.relative_to(out).as_posix())!=p.read_bytes():raise ValueError('Archived file differs')
    return dict(manifest=manifest,archive_sha256=sha(archive),archive_bytes=archive.stat().st_size,archive_readback_verified=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('baseline','handoff','menu','worker','qualified','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();print(json.dumps(prepare(a.baseline,a.handoff,a.menu,a.worker,a.qualified,a.runtime,a.output),indent=2))
