#!/usr/bin/env python3
"""Package the stabilized minimal-view worker/menu and exact installed rollback offline."""
import argparse,json,shutil,zipfile
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v241_handoff_baseline import contract,REVISION,PRESERVED
from minimal_upgrade_contract import FORMAT,VERSION,PUBLIC_VERSION,CANDIDATES
from minimal_menu_upgrade import BASELINE,CANDIDATE,FILES,DEST,load_package
from v241_menu_verify import load_package as baseline_menu
from v2_upgrade import load,sync_support

def prepare(stability,menu,worker,runtime,qualification,out):
 from audit_target import audit
 from audit_v2_settings import audit_settings
 if out.exists() or out.with_suffix('.zip').exists():raise ValueError('Refuse existing kit/archive')
 old=load(stability);hashes,paths=contract()
 if old['format']!='supra-stability-upgrade-1' or old.get('baseline_revision')!=REVISION or old['v1']!=hashes:raise ValueError('Exact qualified stabilization kit required')
 if old['v2'][NAMES[0]]!=CANDIDATES[NAMES[0]]:raise ValueError('Wrong stabilization supervisor')
 baseline_menu(stability/'unchanged-menu');sync_support(stability)
 sources={n:stability/'v1'/n for n in hashes}
 candidates={NAMES[0]:stability/'v2'/NAMES[0],NAMES[1]:worker}
 audits={}
 for n,p in sources.items():
  if p.is_symlink() or not p.is_file() or sha(p)!=hashes[n]:raise ValueError('Changed rollback: '+n)
 for n,p in candidates.items():
  if p.is_symlink() or not p.is_file() or sha(p)!=CANDIDATES[n]:raise ValueError('Unreviewed candidate: '+n)
  audits[n]=audit(p,runtime)
 for n,h in CANDIDATE.items():
  if (menu/n).is_symlink() or sha(menu/n)!=h:raise ValueError('Changed production menu: '+n)
 audits['libSupraV22Settings.so']=audit_settings(menu/'libSupraV22Settings.so',runtime)
 if not all(v['static_gate_passed'] for v in audits.values()):raise ValueError('Target static gate failed')
 proof=json.loads(qualification.read_text())
 if not proof.get('passed') or proof.get('target_worker')!=CANDIDATES[NAMES[1]] or proof.get('production_menu')!=CANDIDATE:raise ValueError('Wrong or incomplete qualification')
 if not proof.get('combined',{}).get('passed') or not proof.get('native_production',{}).get('passed') or proof['native_production'].get('identity')!=CANDIDATE or len(proof.get('host_recovery',[]))!=10:raise ValueError('Incomplete native/receiver/recovery qualification')
 if proof['native_production'].get('entry')!='My Vehicle' or not proof['native_production'].get('back_and_reopen_retained'):raise ValueError('My Vehicle entry/return qualification required')
 out.mkdir(parents=True,mode=0o700);hud=out/'hud-upgrade';hud.mkdir()
 for v in ('v1','v2'):(hud/v).mkdir()
 for n,p in sources.items():shutil.copyfile(p,hud/'v1'/n)
 for n,p in candidates.items():shutil.copyfile(p,hud/'v2'/n)
 m=dict(format=FORMAT,baseline_revision=REVISION,baseline_version='2.4.1',candidate_version=VERSION,
  public_baseline='2.1.1',public_candidate=PUBLIC_VERSION,v1=hashes,paths=paths,v2=CANDIDATES,
  preserved_components={n:h for n,h in PRESERVED.items() if n not in NAMES},menu_package='../menu-upgrade',
  settings_preserved=True,permanent_startup_preserved=True,firmware_modified=False,installed=False,released=False,
  rollback_style_policy='Restore pre-upgrade style or absence only if current style is 4 through 8; preserve other later settings including minimal-display.',
  qualification='Native menu, host worker and stock receiver emulator qualified with simulated telemetry; target worker ABI/import checks only. Physical execution/restart pending.')
 (hud/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(hud/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 for n in ('support','sync-tool.json','sync-audit.json'):
  p=stability/n
  if p.is_dir():shutil.copytree(p,hud/n)
  else:shutil.copyfile(p,hud/n)
 dest=out/'menu-upgrade';dest.mkdir();(dest/'rollback').mkdir()
 for n in FILES:
  shutil.copyfile(menu/n,dest/n);shutil.copyfile(stability/'unchanged-menu'/n,dest/'rollback'/n)
 (dest/'menu-install.json').write_text(json.dumps(dict(format='supra-minimal-menu-upgrade-1',destination=DEST,baseline=BASELINE,sha256=CANDIDATE,instrumented=False,entry='My Vehicle',preferences_retained=True,rollback='Exact original menu first, read-only protection, then matched HUD rollback with compatible saved style.'),indent=2)+'\n')
 package_controller(hud);load(hud);load_package(dest)
 shutil.copyfile(qualification,out/'qualification.json')
 repo=Path(__file__).resolve().parents[1]
 for p in (out/'README.md',hud/'README.md'):shutil.copyfile(repo/'docs/NEXT-MINIMAL-UPGRADE.md',p)
 for folder in (hud,dest,out):
  (folder/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(folder).as_posix()+'\n' for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts))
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
 for n in ('stability','menu','worker','runtime','qualification','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.stability,a.menu,a.worker,a.runtime,a.qualification,a.output),indent=2))
