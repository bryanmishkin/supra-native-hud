#!/usr/bin/env python3
"""Allowlisted closed startup evidence; never copy receiver images or SDK inputs."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('evidence','output'):p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--include',action='append',required=True);a=p.parse_args();e=a.evidence.resolve();repo=Path(__file__).resolve().parents[2];assert not a.output.exists()
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip();files={}
files['source/source.tar']=subprocess.check_output(['git','archive','--format=tar',commit],cwd=repo)
files['source/tracked-changes.patch']=subprocess.check_output(['git','diff','HEAD','--'],cwd=repo)
files['source/archive_startup.py']=Path(__file__).read_bytes()
def put(f):
 if f.is_file() and not f.is_symlink():files['evidence/'+str(f.relative_to(e))]=f.read_bytes()
def boot(d):
 assert (d/'exit.json').is_file(),'Refuse an unclosed emulator'
 for name in ('identity.json','owned-processes.json','exit.json','boot-events.jsonl','boot-stderr.log','hmiemu-diff.patch','supra-mid/run/q_ser0.txt','supra-mid/run/q_ser1.txt','supra-mid/run/gss.txt','supra-mid/run/kss.txt','supra-mid/run/link.in','supra-mid/run/link.out','supra-mid/out/hud.png','supra-mid/out/cluster.png'):put(d/name)
def walk(d):
 if d.name=='boot':boot(d);return
 if (d/'boot').is_dir():boot(d/'boot')
 for f in sorted(d.iterdir()):
  if f.is_dir():
   if f.name in ('first-sustained','guarded','restart-sustained','paired'):walk(f)
   continue
  if f.name.startswith('native-') or f.suffix=='.a':continue
  if f.suffix in ('.json','.jsonl','.c','.h','.patch','.py','.log','.stdout','.stderr','.dylib','.plist','.png') or f.name in ('qemu-system-arm','stdout','stderr','mipi-link','qemu-launch','control','candidate'):put(f)
for name in a.include:
 f=e/name;assert f.exists() and e in f.resolve().parents
 if f.is_dir():walk(f)
 else:
  assert f.suffix in ('.json','.jsonl','.md','.stdout','.stderr') and not f.name.startswith('native-');put(f)
entries=[dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),source_commit=commit,evidence_classification='sanitized-source' if n.startswith('source/') else 'private-offline-startup') for n,b in sorted(files.items())]
files['MANIFEST.json']=(json.dumps(dict(schema=1,source_commit=commit,entries=entries,exclusions=['Receiver images and profiles','SDK/runtime libraries','Native disassembly','Credentials']),indent=2)+'\n').encode()
with zipfile.ZipFile(a.output,'x',zipfile.ZIP_DEFLATED) as z:
 for n,b in files.items():z.writestr(n,b)
with zipfile.ZipFile(a.output) as z:
 assert z.testzip() is None and set(z.namelist())==set(files)
 for x in entries:
  b=z.read(x['path']);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
r=dict(filename=a.output.name,bytes=a.output.stat().st_size,sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),source_commit=commit,members=len(entries),manifest_sha256=hashlib.sha256(files['MANIFEST.json']).hexdigest());a.output.with_suffix('.receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
