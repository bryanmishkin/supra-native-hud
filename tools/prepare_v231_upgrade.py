#!/usr/bin/env python3
"""Offline worker-only2.0 ->2.0.1 candidate; preserve the exact2.3 supervisor/menu."""
import argparse,json,shutil
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v23_baseline import contract
from v2_upgrade import load,sync_support
from v23_menu_upgrade import load_package

BASELINE_MANIFEST='6d375d20339d297e68ddf3d05608da33ef3c1119129428cbe84d469d5ddf10cd'
MENU_MANIFEST='ae4ed5cdbf679eb0d86d8259e26458225651a5758ddf0bf67d7a92c11be482ab'
def prepare(baseline,menu,worker,runtime,out):
 from audit_target import audit
 if sha(baseline/'manifest.json')!=BASELINE_MANIFEST:raise ValueError('Wrong released2.0 kit')
 if sha(menu/'menu-install.json')!=MENU_MANIFEST:raise ValueError('Wrong unchanged production menu')
 load(baseline);load_package(menu);sync_support(baseline)
 hashes,paths=contract()
 sources={n:baseline/('v2' if n in NAMES else 'v1')/n for n in hashes}
 for n,p in sources.items():
  if sha(p)!=hashes[n]:raise ValueError('Wrong released rollback: '+n)
 if sha(worker)==hashes[NAMES[1]]:raise ValueError('Worker is still the released build')
 audits={NAMES[0]:audit(sources[NAMES[0]],runtime),NAMES[1]:audit(worker,runtime)}
 if not all(x['static_gate_passed'] for x in audits.values()):raise ValueError('Target static audit failed')
 out.mkdir(parents=True,exist_ok=False)
 for v in ('v1','v2'):(out/v).mkdir(mode=0o700)
 for n,p in sources.items():shutil.copyfile(p,out/'v1'/n)
 shutil.copyfile(sources[NAMES[0]],out/'v2'/NAMES[0]);shutil.copyfile(worker,out/'v2'/NAMES[1])
 m=dict(format='supra-v231-upgrade-1',baseline_version='2.3',candidate_version='2.3.1',
  public_baseline='2.0.0',public_candidate='2.0.1-candidate',v1=hashes,paths=paths,
  v2={n:sha(out/'v2'/n) for n in NAMES},rpm_minimum_poll_ms=10,rpm_response_paced=True,
  changed_installed_files=[paths[NAMES[1]]],supervisor_unchanged=True,menus_unchanged=True,
  settings_preserved=True,firmware_modified=False,installed=False,
  timing_scope='Vehicle-tested10ms precursor; rebuilt candidate additionally fixes one-clock ACK logging. Not physical engine-to-visible qualification.')
 (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(out/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 for n in ('support','sync-tool.json','sync-audit.json'):
  p=baseline/n
  if p.is_dir():shutil.copytree(p,out/n)
  else:shutil.copyfile(p,out/n)
 # Verification only: do not install, stage or activate this unchanged menu.
 shutil.copytree(menu,out/'unchanged-menu')
 package_controller(out);load(out)
 repo=Path(__file__).resolve().parents[1]
 shutil.copyfile(repo/'docs/NEXT-V2-RPM-UPGRADE.md',out/'README.md')
 (out/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
 return m
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('baseline','menu','worker','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.baseline,a.menu,a.worker,a.runtime,a.output),indent=2))
