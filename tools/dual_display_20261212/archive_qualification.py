#!/usr/bin/env python3
"""Archive permitted, closed qualification evidence, excluding receiver/SDK inputs."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--include',action='append',required=True);a=p.parse_args()
assert not a.output.exists();repo=Path(__file__).resolve().parents[2];e=a.evidence.resolve()
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();files={}
files['source/source.tar']=subprocess.check_output(['git','archive','--format=tar',commit],cwd=repo)
files['source/archive_qualification.py']=Path(__file__).read_bytes()
boot_names=['identity.json','owned-processes.json','exit.json','boot-events.jsonl','boot-stderr.log','hmiemu-diff.patch','gdc.jsonl','mipi-link','link-edges.jsonl','link-requests.jsonl','spi-ready.jsonl','supra-mid/run/q_ser0.txt','supra-mid/run/q_ser1.txt','supra-mid/run/gss.txt','supra-mid/run/kss.txt','supra-mid/run/link.in','supra-mid/run/link.out','supra-mid/out/hud.png','supra-mid/out/cluster.png']
def keep(f):
 if f.is_file() and not f.is_symlink() and f.name not in ('native-source.json','supra-profile.bin'):
  files['evidence/'+str(f.relative_to(e))]=f.read_bytes()
for name in a.include:
 d=e/name;assert d.exists() and e in d.resolve().parents
 if d.is_file():keep(d);continue
 boot=d/'boot' if (d/'boot').is_dir() else d if (d/'supra-mid').is_dir() else None
 if boot:
  assert (boot/'exit.json').is_file(),'Refuse running emulator archive'
  for n in boot_names:keep(boot/n)
  if boot!=d:
   for f in d.iterdir():keep(f)
 else:
  for f in d.rglob('*'):keep(f)
entries=[dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),source_commit=commit,evidence_classification='sanitized-source' if n.startswith('source/') else 'private-offline-qualification') for n,b in sorted(files.items())]
files['MANIFEST.json']=(json.dumps(dict(schema=1,source_commit=commit,entries=entries,exclusions=['Receiver firmware/profile','SDK/runtime libraries','Native disassembly excerpts retained locally','Credentials']),indent=2)+'\n').encode()
with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
 for n,b in sorted(files.items()):z.writestr(n,b)
with zipfile.ZipFile(a.output) as z:
 assert z.testzip() is None and set(z.namelist())==set(files)
 for x in entries:
  b=z.read(x['path']);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
r=dict(filename=a.output.name,bytes=a.output.stat().st_size,sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),source_commit=commit,members=len(files),manifest_sha256=hashlib.sha256(files['MANIFEST.json']).hexdigest())
a.output.with_suffix('.receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
