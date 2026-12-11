#!/usr/bin/env python3
"""Prepare exact 2.2 rollback and optional-isolation review kit, offline only.

Native handlers accept both owners; live DSI scheduling and the QNX helper
lifecycle remain qualification gates. The packaged CLI refuses target execution.
"""
import argparse,json,shutil,zipfile
from pathlib import Path
from prepare_v2_upgrade import NAMES,sha,package_controller
from verify_installed_v241_handoff_baseline import PRESERVED
from optional_upgrade_contract import FORMAT,VERSION,PUBLIC_VERSION,REVISION,CANDIDATES,INSTALLED,GATES,installed_contract
from rpm_display_upgrade_contract import FORMAT as BASE_FORMAT,VERSION as BASE_VERSION
from recovery_menu_verify import FILES,load_package
from v2_upgrade import load,sync_support

def prepare(installed,worker,runtime,out):
 from audit_target import audit
 if out.exists() or out.with_suffix('.zip').exists():raise ValueError('Refuse existing package or archive')
 old=load(installed);hashes,paths=installed_contract()
 if old['format']!=BASE_FORMAT or old['v2']!=INSTALLED:raise ValueError('Exact installed 2.4.6 package required')
 load_package(installed/'unchanged-menu');sync_support(installed)
 sources={n:installed/('v2' if n in NAMES else 'v1')/n for n in hashes}
 for n,p in sources.items():
  if p.is_symlink() or not p.is_file() or sha(p)!=hashes[n]:raise ValueError('Rollback changed: '+n)
 candidates={NAMES[0]:sources[NAMES[0]],NAMES[1]:worker};audits={}
 for n,p in candidates.items():
  if p.is_symlink() or not p.is_file() or sha(p)!=CANDIDATES[n]:raise ValueError('Unreviewed candidate: '+n)
  audits[n]=audit(p,runtime)
  if not audits[n]['static_gate_passed']:raise ValueError('Static target audit failed: '+n)
 out.mkdir(parents=True,mode=0o700)
 for v in ('v1','v2'):(out/v).mkdir()
 for n,p in sources.items():shutil.copyfile(p,out/'v1'/n)
 for n,p in candidates.items():shutil.copyfile(p,out/'v2'/n)
 manifest=dict(format=FORMAT,baseline_revision=REVISION,baseline_version=BASE_VERSION,candidate_version=VERSION,public_baseline='2.2.0',public_candidate=PUBLIC_VERSION,v1=hashes,paths=paths,v2=CANDIDATES,preserved_components={n:h for n,h in PRESERVED.items() if n not in NAMES},menus_unchanged=True,settings_preserved=True,permanent_startup_preserved=True,review_only=True,qualification_required=GATES,installed=False,firmware_modified=False,released=False)
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(out/'audits.json').write_text(json.dumps(audits,indent=2)+'\n')
 for n in ('support','sync-tool.json','sync-audit.json','unchanged-menu'):
  p=installed/n
  if p.is_dir():shutil.copytree(p,out/n)
  else:shutil.copyfile(p,out/n)
 package_controller(out);load(out);load_package(out/'unchanged-menu')
 shutil.copyfile(Path(__file__).resolve().parents[1]/'docs/NEXT-OPTIONAL-UPGRADE-2026-12-11.md',out/'README.md')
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
 for n in ('installed','worker','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.installed,a.worker,a.runtime,a.output),indent=2))
