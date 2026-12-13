#!/usr/bin/env python3
"""Private host clock control over an already qualified peripheral build.

Replaces only a copied QEMU timer object/archive. Receiver inputs and original
host build remain byte-identical. This does not establish physical clock rates.
"""
import argparse,difflib,hashlib,json,shlex,shutil,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','peripheral','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();root=a.workspace.resolve();base=a.peripheral.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
repo=Path(__file__).resolve().parents[2];identity=json.loads((base/'identity.json').read_text());build=Path(identity['base_build']);q=root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
original=q/'util/qemu-timer.c';archive=build/'libqemuutil.a';before={str(f):sha(f) for f in (original,archive,build/'qemu-system-arm',base/'qemu-system-arm')}
text=original.read_text();needle='int64_t qemu_clock_get_ns(QEMUClockType type)'
assert text.count(needle)==1
text=text.replace(needle,(repo/'tools/dual_display_20261212/shared_virtual_clock.h').read_text()+'\n'+needle)
assert text.count('        return cpus_get_virtual_clock();')==1
text=text.replace('        return cpus_get_virtual_clock();','        return supra_virtual_clock_ns();')
source=out/'qemu-timer.c';source.write_text(text)
(out/'timer.patch').write_text(''.join(difflib.unified_diff(original.read_text().splitlines(True),text.splitlines(True),fromfile='original/qemu-timer.c',tofile='experiment/qemu-timer.c')))
target='libqemuutil.a.p/util_qemu-timer.c.o';obj=out/'util_qemu-timer.c.o'
cmd=shlex.split(subprocess.check_output([str(root/'work/analysis-venv/bin/ninja'),'-t','commands',target],cwd=build,text=True).splitlines()[-1])
cmd=[str(source) if x.endswith('/util/qemu-timer.c') else str(obj) if x==target else str(obj)+'.d' if x==target+'.d' else x for x in cmd]
assert cmd[cmd.index('-o')+1]==str(obj)
commands=[cmd]
with (out/'compile.log').open('w')as f:subprocess.run(cmd,cwd=build,stdout=f,stderr=subprocess.STDOUT,check=True)
private=out/'libqemuutil.a';shutil.copy2(archive,private)
cmd=['ar','r',str(private),str(obj)];commands.append(cmd);subprocess.run(cmd,check=True,capture_output=True)
binary=out/'qemu-system-arm';cmd=json.loads((base/'commands.json').read_text())[-1]
assert 'libqemuutil.a' in cmd and str(base/'qemu-system-arm') in cmd
cmd=[str(private) if x=='libqemuutil.a' else str(binary) if x==str(base/'qemu-system-arm') else x for x in cmd];commands.append(cmd)
with (out/'link.log').open('w')as f:subprocess.run(cmd,cwd=build,stdout=f,stderr=subprocess.STDOUT,check=True)
cmd=['codesign','--force','--sign','-']
entitlements=subprocess.run(['codesign','-d','--entitlements',':-',str(base/'qemu-system-arm')],capture_output=True)
if entitlements.returncode==0 and entitlements.stdout.strip():
 ef=out/'base-entitlements.plist';ef.write_bytes(entitlements.stdout);cmd+=['--entitlements',str(ef)]
cmd+=[str(binary)];commands.append(cmd);subprocess.run(cmd,check=True,capture_output=True)
assert all(sha(Path(f))==h for f,h in before.items())
(out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
(out/'identity.json').write_text(json.dumps(dict(originals_unchanged=before,qemu_sha256=sha(binary),source_sha256=sha(source),header_sha256=sha(repo/'tools/dual_display_20261212/shared_virtual_clock.h'),peripheral_qemu_sha256=identity['qemu_sha256'],receiver_changes=False,scope=__doc__),indent=2)+'\n')
print(binary)
