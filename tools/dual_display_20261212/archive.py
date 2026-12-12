#!/usr/bin/env python3
"""Private milestone bundle with exact member verification; never bundles firmware/SDK inputs."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
repo=Path(__file__).resolve().parents[2];ev=a.evidence.resolve();dest=a.output.resolve()
if dest.exists():raise SystemExit('Refuse existing archive')
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
files={}
for name in ['ledger.md','artifact-index.json','inputs/index.json']:
 f=ev/name
 if f.is_file():files['evidence/'+name]=f.read_bytes()
for f in sorted(ev.iterdir()):
 if f.is_file() and (f.suffix in ('.log','.json','.md') or f.name in ('review-kit.zip','source-engineering.tar')):files['evidence/'+f.name]=f.read_bytes()
 if f.is_dir() and f.name.startswith(('lifecycle-','geometry-','render-','regression-','build-','worker-receiver-','archive-receipts','review-kit','presentation')):
  for x in sorted(f.rglob('*')):
   if x.is_file() and not x.is_symlink() and x.suffix!='.zip':files['evidence/'+str(x.relative_to(ev))]=x.read_bytes()
 if f.is_dir() and f.name.startswith('screen-native-'):
  # Explicit allowlist: copied runtime/rootfs/IFS remain local licensed inputs.
  for name in ['result.json','identity.json','input-identities.json','configuration-change.json','owned-process.json','profile.json','graphics.conf','graphics.diff','launcher.log','launch.stdout','launch.stderr','cache/runs/inventory/serial.log']:
   x=f/name
   if x.is_file():files['evidence/'+str(x.relative_to(ev))]=x.read_bytes()
 if f.is_dir() and f.name.startswith('menu-native-'):
  for pattern in ('*.json','*.stdout','*.stderr','cache/runs/*/*.png','cache/runs/*/serial.log','cache/runs/*/input-events.jsonl','cache/runs/*/run-manifest.json'):
   for x in sorted(f.glob(pattern)):
    if x.is_file() and not x.is_symlink():files['evidence/'+str(x.relative_to(ev))]=x.read_bytes()
 if f.is_dir() and f.name=='menu-development':
  for x in sorted(f.rglob('*')):
   if x.is_file() and not x.is_symlink():files['evidence/'+str(x.relative_to(ev))]=x.read_bytes()
 if f.is_dir() and f.name.startswith('boot-'):
  for name in ['identity.json','owned-processes.json','exit.json','boot-events.jsonl','boot-stderr.log','hmiemu-diff.patch','supra-mid/run/q_ser0.txt','supra-mid/run/q_ser1.txt']:
   x=f/name
   if x.is_file():files['evidence/'+str(x.relative_to(ev))]=x.read_bytes()
for f in sorted((repo/'tools/dual_display_20261212').rglob('*')):
 if f.is_file() and '__pycache__' not in f.parts:files['source/'+str(f.relative_to(repo))]=f.read_bytes()
for f in sorted((repo/'tools/cluster_hud_coexistence_008').glob('*')):
 if f.is_file():files['source/'+str(f.relative_to(repo))]=f.read_bytes()
for name in ['src/cluster_dashboard.hpp','src/cluster_dashboard_preference.hpp','src/cluster_settings.inc','src/dual_display_contract.hpp','src/dual_display_process.hpp','tests/dual_cluster_child.cpp','tests/dual_screen_boundary.cpp','tests/test_dual_display_process.cpp','tests/test_dual_displaysink_transport.py','tests/test_cluster_dashboard.cpp','tests/test_cluster_native_settings.cpp','docs/DUAL-DISPLAY-2026-12-12.md','docs/DUAL-DISPLAY-REVIEW-2026-12-12.md']:
 f=repo/name
 if f.is_file():files['source/'+name]=f.read_bytes()
files['source/tracked-changes.patch']=subprocess.check_output(['git','diff','HEAD','--'],cwd=repo)
files['source/baseline.json']=(json.dumps(dict(source_commit=commit,branch=subprocess.check_output(['git','branch','--show-current'],cwd=repo,text=True).strip(),recovery='Git source commit plus included new source and tracked patch; firmware and licensed SDK retained separately'),indent=2)+'\n').encode()
entries=[dict(path=k,bytes=len(v),sha256=hashlib.sha256(v).hexdigest(),source_commit=commit,evidence_classification='source' if k.startswith('source/') else 'offline-emulator-development') for k,v in sorted(files.items())]
manifest=(json.dumps(dict(schema=1,source_commit=commit,entries=entries,exclusions=['Original/prepared firmware','Private profile','Licensed SDK/runtime dependencies','Credentials and signed transfer URLs']),indent=2)+'\n').encode()
files['MANIFEST.json']=manifest
with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
 for name,b in sorted(files.items()):z.writestr(name,b)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None;assert set(z.namelist())==set(files)
 for e in entries:
  b=z.read(e['path']);assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256']
r=dict(filename=dest.name,bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),source_commit=commit,members=len(files),manifest_sha256=hashlib.sha256(manifest).hexdigest())
dest.with_suffix('.receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
