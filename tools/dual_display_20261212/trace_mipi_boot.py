#!/usr/bin/env python3
"""Owned MIPI-linked paired boot with observation plugin, no debugger stops."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','qemu','plugin','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();root=a.workspace.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
repo=Path(__file__).resolve().parents[2];qemu=a.qemu.resolve();plugin=a.plugin.resolve()
w=out/'qemu-launch';w.write_text('#!'+sys.executable+'\nimport os,sys\na=sys.argv[1:]\nif "minidig" in a:a += ["-plugin", '+repr(str(plugin)+',out='+str(out/'plugin-events.jsonl'))+']\nos.execv('+repr(str(qemu))+',['+repr(str(qemu))+']+a)\n');w.chmod(0o700)
env=dict(os.environ,SUPRA_MIPI_LINK=str(out/'mipi-link'),SUPRA_GDC_LOG=str(out/'gdc.jsonl'))
cmd=[sys.executable,str(repo/'tools/cluster_hud_coexistence_008/boot.py'),'--prepared',str(root/'outputs/hud-full-emulator-008/supra-mid'),'--hmiemu',str(root/'work/hmiemu-reference'),'--qemu',str(w),'--lab',str(out/'boot'),'--seconds','900']
(out/'identity.json').write_text(json.dumps(dict(scope=__doc__,argv=cmd,sha256={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in (Path(__file__),qemu,plugin)},debugger=False,receiver_patch=False),indent=2)+'\n')
with (out/'stdout').open('w') as stdout,(out/'stderr').open('w') as stderr:
 r=subprocess.run(cmd,env=env,stdout=stdout,stderr=stderr)
(out/'result.json').write_text(json.dumps(dict(returncode=r.returncode))+'\n');r.check_returncode()
