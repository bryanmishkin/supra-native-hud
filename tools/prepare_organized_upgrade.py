#!/usr/bin/env python3
"""Package the recovery/organized menu against installed minimal/My Vehicle, with exact rollback offline."""
import argparse,json,shutil,zipfile
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_minimal_baseline import contract,REVISION
from verify_installed_v241_handoff_baseline import PRESERVED
from organized_upgrade_contract import FORMAT,VERSION,PUBLIC_VERSION,CANDIDATES
from organized_menu_upgrade import BASELINE,CANDIDATE,FILES,DEST,load_package
from minimal_menu_upgrade import load_package as installed_menu
from v2_upgrade import load,sync_support

def prepare(installed,menu,resident,worker,runtime,qualification,out):
 from audit_target import audit
 from audit_v2_settings import audit_settings
 if out.exists() or out.with_suffix('.zip').exists():raise ValueError('Refuse existing kit/archive')
 old=load(installed/'hud-upgrade');hashes,paths=contract()
 if old['format']!='supra-minimal-upgrade-1' or old['v2']!={n:hashes[n] for n in NAMES}:raise ValueError('Exact installed minimal kit required')
 installed_menu(installed/'menu-upgrade');sync_support(installed/'hud-upgrade')
 sources={n:installed/'hud-upgrade'/('v2' if n in NAMES else 'v1')/n for n in hashes}
 candidates={NAMES[0]:resident,NAMES[1]:worker}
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
 if proof.get('menu')!=CANDIDATE or any(proof['artifacts'][n]['sha256']!=CANDIDATES[n] for n in NAMES):raise ValueError('Wrong candidate qualification')
 native=proof.get('native_hmi',{})
 if not native.get('passed') or native.get('identity')!=CANDIDATE or not all(native.get(k) for k in ('ordinary_knob','all_eight_views','six_scoped_pages','shift_controls','shared_minimal_settings','back_and_reopen')):raise ValueError('Incomplete native menu qualification')
 if not proof.get('prior_diagnostic_recovery_preserved') or not all(proof.get('host_validation',{}).get(k) for k in ('renderer','native_callback_optimized','native_callback_sanitized')):raise ValueError('Incomplete recovery/renderer qualification')
 out.mkdir(parents=True,mode=0o700);hud=out/'hud-upgrade';hud.mkdir()
 for v in ('v1','v2'):(hud/v).mkdir()
 for n,p in sources.items():shutil.copyfile(p,hud/'v1'/n)
 for n,p in candidates.items():shutil.copyfile(p,hud/'v2'/n)
 m=dict(format=FORMAT,baseline_revision=REVISION,baseline_version='2.4.4-minimal',candidate_version=VERSION,
  public_baseline='2.2.0-candidate',public_candidate=PUBLIC_VERSION,v1=hashes,paths=paths,v2=CANDIDATES,
  preserved_components={n:h for n,h in PRESERVED.items() if n not in NAMES},menu_package='../menu-upgrade',
  settings_preserved=True,permanent_startup_preserved=True,firmware_modified=False,installed=False,released=False,
  rollback_style_policy='Both versions support styles 1 through 8. Preserve all eight current preferences and absences during upgrade and rollback.',
  qualification='Reused native menu/renderer and recovery tests; no new paired receiver run. Target artifacts statically audited, not executed on the vehicle. Physical restart and incident diagnosis remain pending.')
 (hud/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(hud/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 for n in ('support','sync-tool.json','sync-audit.json'):
  p=installed/'hud-upgrade'/n
  if p.is_dir():shutil.copytree(p,hud/n)
  else:shutil.copyfile(p,hud/n)
 dest=out/'menu-upgrade';dest.mkdir();(dest/'rollback').mkdir()
 for n in FILES:
  shutil.copyfile(menu/n,dest/n);shutil.copyfile(installed/'menu-upgrade'/n,dest/'rollback'/n)
 (dest/'menu-install.json').write_text(json.dumps(dict(format='supra-organized-menu-upgrade-1',destination=DEST,baseline=BASELINE,sha256=CANDIDATE,instrumented=False,entry='My Vehicle',preferences_retained=True,rollback='Exact original menu first, read-only protection, then matched HUD rollback preserving all styles/settings.'),indent=2)+'\n')
 package_controller(hud);load(hud);load_package(dest)
 shutil.copyfile(qualification,out/'qualification.json')
 repo=Path(__file__).resolve().parents[1]
 for p in (out/'README.md',hud/'README.md'):shutil.copyfile(repo/'docs/NEXT-INCIDENT-UPGRADE-2026-12-11.md',p)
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
 for n in ('installed','menu','resident','worker','runtime','qualification','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.installed,a.menu,a.resident,a.worker,a.runtime,a.qualification,a.output),indent=2))
