#!/usr/bin/env python3
"""Exact Dec 16 baseline to offline recovery-record pair; unchanged menus."""
import argparse,json,shutil,zipfile
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v241_handoff_baseline import PRESERVED
from recovery_records_upgrade_contract import FORMAT,VERSION,PUBLIC_VERSION,PUBLIC_BASELINE,BASELINE_VERSION,REVISION,CANDIDATES,INSTALLED,installed_contract
from recovery_menu_verify import CANDIDATE,FILES,DEST,load_package
from recovery_menu_verify import load_package as installed_menu
from v2_upgrade import load,sync_support

def prepare(installed,resident,worker,runtime,out):
 from audit_target import audit
 if out.exists() or out.with_suffix('.zip').exists():raise ValueError('Refuse existing package or archive')
 old=load(installed);hashes,paths=installed_contract()
 if old['format']!='supra-frame-stability-upgrade-1' or old['v2']!=INSTALLED:raise ValueError('Exact installed December 16 correction package required')
 installed_menu(installed/'unchanged-menu');sync_support(installed)
 sources={n:installed/('v2' if n in NAMES else 'v1')/n for n in hashes}
 for n,p in sources.items():
  if p.is_symlink() or not p.is_file() or sha(p)!=hashes[n]:raise ValueError('Rollback changed: '+n)
 candidates=dict(zip(NAMES,(resident,worker)));audits={}
 for n,p in candidates.items():
  if p.is_symlink() or not p.is_file() or sha(p)!=CANDIDATES[n]:raise ValueError('Unreviewed candidate: '+n)
  audits[n]=audit(p,runtime)
  if not audits[n]['static_gate_passed']:raise ValueError('Static target audit failed: '+n)
 out.mkdir(parents=True,mode=0o700)
 for v in ('v1','v2'):(out/v).mkdir()
 for n,p in sources.items():shutil.copyfile(p,out/'v1'/n)
 for n,p in candidates.items():shutil.copyfile(p,out/'v2'/n)
 manifest=dict(format=FORMAT,baseline_revision=REVISION,baseline_version=BASELINE_VERSION,candidate_version=VERSION,public_baseline=PUBLIC_BASELINE,public_candidate=PUBLIC_VERSION,v1=hashes,paths=paths,v2=CANDIDATES,preserved_components={n:h for n,h in PRESERVED.items() if n not in NAMES},menus_unchanged=True,settings_preserved=True,permanent_startup_preserved=True,installed=False,firmware_modified=False,released=False)
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(out/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 for n in ('support','sync-tool.json','sync-audit.json'):
  p=installed/n
  if p.is_dir():shutil.copytree(p,out/n)
  else:shutil.copyfile(p,out/n)
 menu=out/'unchanged-menu';menu.mkdir()
 for n in FILES:shutil.copyfile(installed/'unchanged-menu'/n,menu/n)
 (menu/'menu-install.json').write_text(json.dumps(dict(format='supra-organized-unchanged-menu-1',destination=DEST,sha256=CANDIDATE,instrumented=False),indent=2)+'\n')
 package_controller(out)
 for name in ('collect_restart_evidence.py','collect_hud_stability_logs.py'):
  shutil.copyfile(Path(__file__).resolve().parent/name,out/'tools'/name)
 load(out);load_package(menu)
 shutil.copyfile(Path(__file__).resolve().parents[1]/'docs/NEXT-RECOVERY-RECORDS-2026-12-16.md',out/'README.md')
 (out/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS' and '__pycache__' not in p.parts))
 archive=out.with_suffix('.zip')
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
  for p in sorted(out.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts:z.write(p,out.name+'/'+p.relative_to(out).as_posix())
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  for p in out.rglob('*'):
   if p.is_file() and '__pycache__' not in p.parts:assert z.read(out.name+'/'+p.relative_to(out).as_posix())==p.read_bytes()
 return dict(manifest=manifest,archive_sha256=sha(archive),archive_bytes=archive.stat().st_size,archive_readback_verified=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('installed','resident','worker','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.installed,a.resident,a.worker,a.runtime,a.output),indent=2))
