#!/usr/bin/env python3
"""Pin the Mac emulator's non-system dynamic dependency closure, without running it."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--binary',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--require-architecture',choices=['arm64','x86_64'],required=True)
a=p.parse_args();assert not a.output.exists()
pending=[a.binary.resolve()];seen={};system=set()
while pending:
 f=pending.pop()
 if str(f) in seen:continue
 fmt=subprocess.check_output(['file',str(f)],text=True).strip()
 assert a.require_architecture in fmt,fmt
 links=subprocess.check_output(['otool','-L',str(f)],text=True)
 deps=[]
 for line in links.splitlines()[1:]:
  name=line.strip().split(' (compatibility version',1)[0]
  if name.startswith(('/usr/lib/','/System/Library/')):system.add(name);continue
  assert name.startswith('/'),'Unresolved relative dynamic dependency: '+name
  dep=Path(name).resolve();assert dep.is_file(),str(dep);deps.append(str(dep))
  if str(dep)!=str(f):pending.append(dep)
 seen[str(f)]={'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'format':fmt,'dependencies':deps}
r={'scope':__doc__,'architecture':a.require_architecture,'binary':str(a.binary.resolve()),'artifacts':seen,'system_dependencies':sorted(system),'passed':True,'receiver_execution':False}
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'artifacts':len(seen),'architecture':a.require_architecture}))
