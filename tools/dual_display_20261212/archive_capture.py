#!/usr/bin/env python3
"""Archive permitted capture-diagnosis artifacts; exclude firmware and SDK inputs."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert not a.output.exists();repo=Path(__file__).resolve().parents[2];e=a.evidence
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();files={}
files['source/source.tar']=subprocess.check_output(['git','archive','--format=tar',commit],cwd=repo)
for d in sorted(e.iterdir()):
 if not d.is_dir():continue
 if d.name.startswith(('capture-rootcause-','capture-build-')):
  for f in d.iterdir():
   if f.is_file() and not f.is_symlink() and (f.suffix in ('.json','.jsonl','.py','.c','.dylib','.stdout','.stderr') or f.name.startswith('qemu-')):files['evidence/'+str(f.relative_to(e))]=f.read_bytes()
  for name in ('identity.json','owned-processes.json','exit.json','boot-events.jsonl','boot-stderr.log','hmiemu-diff.patch','supra-mid/run/q_ser0.txt','supra-mid/run/q_ser1.txt'):
   f=d/'boot'/name
   if f.is_file():files['evidence/'+str(f.relative_to(e))]=f.read_bytes()
 if d.name.startswith(('worker-receiver-capture-probe-','worker-receiver-restart-','worker-receiver-handoff-')):
  for f in d.rglob('*'):
   if f.is_file() and not f.is_symlink():files['evidence/'+str(f.relative_to(e))]=f.read_bytes()
for pattern in ('regression-capture-*.json','regression-title-*.json'):
 for f in e.glob(pattern):files['evidence/'+f.name]=f.read_bytes()
for name in ('m09-readback.json',):
 f=e/'archive-receipts'/name
 if f.is_file():files['evidence/archive-receipts/'+name]=f.read_bytes()
entries=[dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),source_commit=commit,
 evidence_classification='sanitized-source' if n.startswith('source/') else 'private-offline-capture-diagnosis') for n,b in sorted(files.items())]
manifest=dict(schema=1,source_commit=commit,entries=entries,exclusions=['Original/prepared receiver firmware','Profiles','Licensed SDK/runtime libraries','Credentials','Signed transfer URLs'])
files['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
 for n,b in sorted(files.items()):z.writestr(n,b)
with zipfile.ZipFile(a.output) as z:
 assert z.testzip() is None and set(z.namelist())==set(files)
 for x in entries:
  b=z.read(x['path']);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
r=dict(filename=a.output.name,bytes=a.output.stat().st_size,sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),source_commit=commit,members=len(files),manifest_sha256=hashlib.sha256(files['MANIFEST.json']).hexdigest())
a.output.with_suffix('.receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
