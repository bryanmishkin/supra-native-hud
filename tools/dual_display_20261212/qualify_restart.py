#!/usr/bin/env python3
"""Serial paired-receiver qualification: sustained run, deadline stop, restart.

Owns only its emulator boot and host application fixtures. No vehicle I/O.
Optional plugin observes native execution; untraced acceptance is separate.
"""
import argparse,hashlib,json,signal,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','output','qemu','build','baseline','reference','guard'):p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--request-pin',choices=('1.4','1.0'),default='1.4')
p.add_argument('--plugin',type=Path)
p.add_argument('--fp-plugin',type=Path)
p.add_argument('--normal-boot-build',type=Path,help='Use actual embedded120s guard in the middle phase; host paths remain explicitly substituted')
p.add_argument('--fp-clock',choices=('host','original','adaptive','aligned'),default='host',help='Explicit FP timing control; original retains the existing shift=2 instruction clock')
p.add_argument('--baseline-timeout',type=int,default=70,choices=(70,120),help='Initialization only; retained emulator notes require at least80seconds for retry-dependent startup')
p.add_argument('--observe-capture',action='store_true')
p.add_argument('--observe-fp-ready',action='store_true')
p.add_argument('--observe-spi',action='store_true')
p.add_argument('--observe-timer-config',action='store_true')
p.add_argument('--link-live-from-reset',action='store_true')
p.add_argument('--shared-clock',action='store_true')
p.add_argument('--ready-edge-policy',choices=('retained-hold','level'),default='retained-hold',help='Explicit peripheral control: level removes the experimental interrupt-pending backpressure; native IRQ/port handling is unchanged')
a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);repo=Path(__file__).resolve().parents[2]
def save(name,v):(out/name).write_text(json.dumps(v,indent=2)+'\n')
def execute(command,name,timeout):
 with (out/(name+'.stdout')).open('w') as so,(out/(name+'.stderr')).open('w') as se:
  child=subprocess.Popen(command,stdout=so,stderr=se,start_new_session=True)
  save(name+'-owner.json',dict(pid=child.pid,argv=command))
  try:return child.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   # Let the Python harness execute its native-stop/owned-thread finally block.
   child.send_signal(signal.SIGINT)
   try:child.wait(timeout=20)
   except subprocess.TimeoutExpired:
    save(name+'-cleanup-unknown.json',dict(pid=child.pid,reason='Harness did not finish graceful cleanup; no subsequent application run permitted'))
   raise RuntimeError('Harness exceeded its bounded window: '+name)
boot=out/'paired';cmd=[sys.executable,str(repo/'tools/dual_display_20261212/trace_mipi_boot.py'),'--workspace',str(a.workspace.resolve()),'--qemu',str(a.qemu.resolve()),'--output',str(boot),'--observe-link-edges','--request-pin',a.request_pin]
if a.ready_edge_policy=='retained-hold':cmd+=['--hold-link-edges']
if a.fp_clock=='host':cmd+=['--host-fp-clock']
if a.fp_clock=='adaptive':cmd+=['--adaptive-fp-clock']
if a.fp_clock=='aligned':cmd+=['--aligned-fp-clock']
if a.observe_capture:cmd+=['--observe-capture']
if a.observe_fp_ready:cmd+=['--observe-fp-ready']
if a.observe_spi:cmd+=['--observe-spi']
if a.observe_timer_config:cmd+=['--observe-timer-config']
if a.link_live_from_reset:cmd+=['--link-live-from-reset']
if a.shared_clock:cmd+=['--shared-clock']
if a.plugin:cmd+=['--plugin',str(a.plugin.resolve())]
if a.fp_plugin:cmd+=['--fp-plugin',str(a.fp_plugin.resolve())]
save('identity.json',dict(scope=__doc__,argv=sys.argv,boot_command=cmd,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),receiver_modified=False))
steps=[];failure=None
with (out/'boot.stdout').open('w') as so,(out/'boot.stderr').open('w') as se:owner=subprocess.Popen(cmd,stdout=so,stderr=se)
save('owner.json',dict(pid=owner.pid,boot=str(boot)))
try:
 deadline=time.monotonic()+120
 while not (boot/'boot/supra-mid/run/ports.json').exists():
  if owner.poll() is not None or time.monotonic()>deadline:raise RuntimeError('Owned boot did not publish ports')
  time.sleep(.2)
 middle=['--normal-boot-trial'] if a.normal_boot_build else ['--trial-guard',str(a.guard.resolve())]
 for name,extra in [('first-sustained',['--hold-seconds','90']),('guarded',middle),('restart-sustained',['--hold-seconds','90'])]:
  build=a.normal_boot_build if name=='guarded' and a.normal_boot_build else a.build
  command=[sys.executable,str(repo/'tools/dual_display_20261212/resident_receiver.py'),'--workspace',str(a.workspace.resolve()),'--lab',str(boot/'boot'),'--build',str(build.resolve()),'--baseline',str(a.baseline.resolve()),'--reference',str(a.reference.resolve()),'--output',str(out/name),'--baseline-timeout',str(a.baseline_timeout)]+extra
  code=execute(command,name,260);result=json.loads((out/name/'result.json').read_text())
  steps.append(dict(name=name,returncode=code,result=result));save('progress.json',steps)
  if code or not result.get('passed'):raise RuntimeError('Visible/lifecycle qualification failed: '+name)
except Exception as exc:failure=dict(kind=type(exc).__name__,message=str(exc))
finally:
 request=boot/'boot/stop-request'
 if request.parent.exists():request.touch()
 owner.wait(timeout=35)
 br=json.loads((boot/'result.json').read_text())
 result=dict(passed=failure is None and len(steps)==3 and br['native_reset_requests']==0 and br['capture_start_failures']==0,steps=steps,failure=failure,boot_result=br,installation_ready=False,physical_transport_verified=False)
 save('result.json',result)
 print(json.dumps(dict(passed=result['passed'],steps=len(steps),failure=failure)))
raise SystemExit(0 if result['passed'] else 2)
