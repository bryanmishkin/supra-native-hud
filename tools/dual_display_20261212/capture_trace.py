#!/usr/bin/env python3
"""Build and run an observation-only host QEMU plugin, with untouched receiver inputs."""
import argparse,hashlib,json,os,shlex,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--workspace',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--seconds',type=int,default=900)
p.add_argument('--build-only',action='store_true')
a=p.parse_args();root=a.workspace.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
repo=Path(__file__).resolve().parents[2]
qemu=root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3'
real=qemu/'build-x86/qemu-system-arm'
image=root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
assert hashlib.sha256(image.read_bytes()).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
source=Path(__file__).with_suffix('.c');plugin=out/'capture-trace.dylib'
(out/source.name).write_bytes(source.read_bytes())
(out/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
flags=shlex.split(subprocess.check_output(['/usr/local/bin/pkg-config','--cflags','glib-2.0'],text=True))
command=['clang','-arch','x86_64','-std=c11','-O2','-Wall','-Wextra','-Wno-unused-parameter','-dynamiclib','-undefined','dynamic_lookup','-I'+str(qemu/'include/plugins')]+flags+[str(source),'-o',str(plugin)]
compiled=subprocess.run(command,text=True,capture_output=True)
(out/'build.json').write_text(json.dumps(dict(argv=command,returncode=compiled.returncode,stdout=compiled.stdout,stderr=compiled.stderr),indent=2));compiled.check_returncode()
wrapper=out/'qemu-trace-launch'
wrapper.write_text('#!'+sys.executable+'\nimport os,sys,json\na=sys.argv[1:]\n'
 +'if "minidig" in a:a += ["-plugin", '+repr(str(plugin)+',out='+str(out/'capture-events.jsonl'))+']\n'
 +'with open('+repr(str(out/'launches.jsonl'))+',"a") as f:f.write(json.dumps(a)+"\\n")\n'
 +'os.execv('+repr(str(real))+',['+repr(str(real))+']+a)\n');wrapper.chmod(0o700)
files=[source,Path(__file__),plugin,real,image]
kernel=root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-40800000.bin'
assert hashlib.sha256(kernel.read_bytes()).hexdigest()=='39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
files.append(kernel)
(out/'trace-identity.json').write_text(json.dumps(dict(files={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},scope=__doc__,guest_writes=False,debugger=False),indent=2))
if a.build_only:print(plugin);sys.exit(0)
command=[sys.executable,str(repo/'tools/cluster_hud_coexistence_008/boot.py'),'--prepared',str(root/'outputs/hud-full-emulator-008/supra-mid'),'--hmiemu',str(root/'work/hmiemu-reference'),'--qemu',str(wrapper),'--lab',str(out/'boot'),'--seconds',str(a.seconds)]
with (out/'runner.stdout').open('w') as stdout,(out/'runner.stderr').open('w') as stderr:
 child=subprocess.Popen(command,stdout=stdout,stderr=stderr)
 (out/'owned-runner.json').write_text(json.dumps(dict(pid=child.pid,argv=command)))
 try:
  while child.poll() is None:
   if (out/'stop-request').exists():(out/'boot/stop-request').touch()
   time.sleep(.2)
 finally:
  (out/'boot/stop-request').touch();child.wait(timeout=25)
  (out/'result.json').write_text(json.dumps(dict(runner_returncode=child.returncode,original_image_unchanged=hashlib.sha256(image.read_bytes()).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'),indent=2))
