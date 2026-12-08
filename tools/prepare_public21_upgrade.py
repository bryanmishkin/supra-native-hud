#!/usr/bin/env python3
"""Assemble the exact public2.1 review kit offline; no target I/O or rebuild."""
import argparse,json,shutil
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v231_baseline import contract,CANDIDATE_WORKER
from v24_menu_upgrade import BASELINE,CANDIDATE,FILES,DEST,load_package
from v2_upgrade import load,sync_support

BASELINE_MANIFEST='1729de54ccfcdcbbfdacfcf9c66d58a377e0cfe78cf9cd96e5953d009160bdbd'

def sums(folder):
 (folder/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(folder).as_posix()+'\n'
  for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))

def prepare(baseline,menu,worker,native_evidence,runtime,out):
 from audit_target import audit
 from audit_v2_settings import audit_settings
 if out.exists():raise ValueError('Refuse to overwrite an upgrade kit')
 if sha(baseline/'manifest.json')!=BASELINE_MANIFEST:raise ValueError('Wrong installed2.0.1 kit')
 load(baseline);sync_support(baseline)
 hashes,paths=contract()
 sources={n:baseline/('v2' if n in NAMES else 'v1')/n for n in hashes}
 for n,p in sources.items():
  if p.is_symlink() or sha(p)!=hashes[n]:raise ValueError('Wrong installed rollback: '+n)
 if sha(worker)!=CANDIDATE_WORKER:raise ValueError('Not the reviewed public2.1 worker')
 old_menu=baseline/'unchanged-menu'
 for folder,expected in ((old_menu,BASELINE),(menu,CANDIDATE)):
  for n,h in expected.items():
   if (folder/n).is_symlink() or sha(folder/n)!=h:raise ValueError('Wrong menu bytes: '+n)
 native=json.loads((native_evidence/'verification.json').read_text())
 cleanup=json.loads((native_evidence/'cleanup.json').read_text())
 if not (native.get('passed') is True and native.get('identity')==CANDIDATE and
         native.get('selections')==39 and native.get('reopen_persistence') is True and
         cleanup.get('owned_emulator_stopped') is True):raise ValueError('Native menu evidence differs')
 audits={NAMES[0]:audit(sources[NAMES[0]],runtime),NAMES[1]:audit(worker,runtime),
         'libSupraV22Settings.so':audit_settings(menu/'libSupraV22Settings.so',runtime)}
 if not all(v['static_gate_passed'] for v in audits.values()):raise ValueError('Target audit failed')
 out.mkdir(parents=True,mode=0o700);hud=out/'hud-upgrade';hud.mkdir()
 for v in ('v1','v2'):(hud/v).mkdir(mode=0o700)
 for n,p in sources.items():shutil.copyfile(p,hud/'v1'/n)
 shutil.copyfile(sources[NAMES[0]],hud/'v2'/NAMES[0]);shutil.copyfile(worker,hud/'v2'/NAMES[1])
 manifest=dict(format='supra-v24-upgrade-1',baseline_version='2.3.1',candidate_version='2.4',
  public_baseline='2.0.1',public_candidate='2.1-candidate',v1=hashes,paths=paths,
  v2={n:sha(hud/'v2'/n) for n in NAMES},supervisor_unchanged=True,
  settings_preserved=True,permanent_startup_preserved=True,firmware_modified=False,
  installed=False,released=False,menu_package='../menu-upgrade',
  qualification='Review kit: native menu, host callbacks/renderers/worker and static target audit are distinct evidence scopes; QNX worker runtime and physical installation remain unexecuted.')
 (hud/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 (hud/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 for n in ('support','sync-tool.json','sync-audit.json'):
  source=baseline/n
  if source.is_dir():shutil.copytree(source,hud/n)
  else:shutil.copyfile(source,hud/n)
 dest=out/'menu-upgrade';dest.mkdir();(dest/'rollback').mkdir()
 for n in FILES:
  shutil.copyfile(menu/n,dest/n);shutil.copyfile(old_menu/n,dest/'rollback'/n)
 mm=dict(format='supra-v24-menu-upgrade-1',destination=DEST,baseline=BASELINE,sha256=CANDIDATE,
  instrumented=False,entry='Media/Radio',preferences_retained=True,installed=False,
  rollback='While inhibited restore the exact five-file2.0.1 menu, restore read-only storage, then invoke HUD rollback with this same menu package; retain all preferences.')
 (dest/'menu-install.json').write_text(json.dumps(mm,indent=2)+'\n')
 proof=out/'qualification';proof.mkdir()
 for n in ('verification.json','cleanup.json','package-identity.json'):
  shutil.copyfile(native_evidence/n,proof/('native-menu-'+n))
 package_controller(hud);load(hud);load_package(dest)
 repo=Path(__file__).resolve().parents[1]
 for destination in (out/'README.md',hud/'README.md'):
  shutil.copyfile(repo/'docs/PUBLIC-2.1-UPGRADE-KIT.md',destination)
 shutil.copyfile(repo/'docs/PUBLIC-2.1-PACKAGE-2026-12-08.md',out/'QUALIFICATION.md')
 sums(hud);sums(dest);sums(out)
 return manifest

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('baseline','menu','worker','native-evidence','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.baseline,a.menu,a.worker,a.native_evidence,a.runtime,a.output),indent=2))
