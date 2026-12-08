#!/usr/bin/env python3
"""Build a portable offline V2.3 HUD + menu kit against exact installed V2.2."""
import argparse,hashlib,json,shutil
from pathlib import Path
from prepare_v222_upgrade import prepare
from v23_menu_upgrade import BASELINE,FILES,DEST,PRODUCTION,load_package
from v2_upgrade import load,sha

def package(baseline,old_menu,menu,target,runtime,out):
 if out.exists():raise ValueError('Refuse to overwrite a release')
 for n,h in BASELINE.items():
  if sha((old_menu/n).read_bytes())!=h:raise ValueError('Wrong installed menu: '+n)
 prototype=json.loads((menu/'prototype.json').read_text())
 if prototype.get('candidate_version')!='2.3' or sha((menu/'libSupraV22Settings.so').read_bytes())!=PRODUCTION:raise ValueError('Wrong menu candidate')
 out.mkdir(parents=True)
 prepare(baseline,target/'supra-v23-resident-qnx',target/'supra-v23-sport-worker-qnx',runtime,out/'hud-upgrade',version='2.3')
 dest=out/'menu-upgrade';dest.mkdir();(dest/'rollback').mkdir()
 for n in FILES:
  shutil.copyfile(menu/n,dest/n);shutil.copyfile(old_menu/n,dest/'rollback'/n)
 manifest=dict(format='supra-v23-menu-upgrade-1',destination=DEST,baseline=BASELINE,sha256={n:sha((dest/n).read_bytes()) for n in FILES},instrumented=False,entry='Media/Radio',preferences_retained=True,rollback='Restore the exact saved five-file V2.2 menu directory; retain V2.3 files outside Plugins. Separately restore installed V2.2 supervisor/worker.',installed=False)
 (dest/'menu-install.json').write_text(json.dumps(manifest,indent=2)+'\n');load_package(dest);load(out/'hud-upgrade')
 repo=Path(__file__).resolve().parents[1]
 for n in ('v22_menu_install.py','v23_menu_upgrade.py'):shutil.copyfile(repo/'tools'/n,out/'hud-upgrade/tools'/n)
 shutil.copyfile(repo/'docs/V2-3-INSTALL-KIT-README.md',out/'README.md')
 shutil.copyfile(repo/'docs/V2-3-LAYOUTS-2026-12-08.md',out/'V2-3-LAYOUTS-2026-12-08.md')
 for folder in (out/'hud-upgrade',out):
  (folder/'SHA256SUMS').write_text(''.join(sha(p.read_bytes())+'  '+str(p.relative_to(folder))+'\n' for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
 return dict(candidate='2.3',baseline='2.2',files=7,installed=False,menu=manifest)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('baseline','old-menu','menu','target','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(package(a.baseline,a.old_menu,a.menu,a.target,a.runtime,a.output),indent=2))
