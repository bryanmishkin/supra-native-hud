#!/usr/bin/env python3
"""Build the reduced read-only native lifecycle probe using retained host flags."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','build-receipt','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();o=a.output.resolve();o.mkdir(exist_ok=False);r=Path(__file__).resolve().parents[2]
native=a.workspace.resolve()/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
assert hashlib.sha256(native.read_bytes()).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
source=r/'tools/dual_display_20261212/capture_trace.c';copy=o/source.name;copy.write_bytes(source.read_bytes());binary=o/'lifecycle-probe.dylib'
cmd=json.loads(a.build_receipt.read_text())['argv'];old=[i for i,v in enumerate(cmd)if v.endswith('/capture_trace.c')];assert len(old)==1
cmd[old[0]]=str(copy);cmd[cmd.index('-o')+1]=str(binary);cmd.insert(1,'-DSUPRA_TRACE_LIFECYCLE_ONLY')
result=subprocess.run(cmd,capture_output=True,text=True)
(o/'build.json').write_text(json.dumps(dict(argv=cmd,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr),indent=2)+'\n');result.check_returncode()
(o/'identity.json').write_text(json.dumps(dict(scope=__doc__,source_sha256=hashlib.sha256(copy.read_bytes()).hexdigest(),binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),native_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),ordinary_frame_callbacks=False,object_reads=False,guest_writes=False,debugger=False),indent=2)+'\n');print(binary)
