#!/usr/bin/env python3
"""Owned MIPI-linked paired boot with observation plugin, no debugger stops."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','qemu','output'):p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--plugin',type=Path)
p.add_argument('--fp-plugin',type=Path)
p.add_argument('--observe-link-edges',action='store_true')
p.add_argument('--observe-gp-gpio',action='store_true',help='Read-only GPIO configuration trace; diagnostic only')
p.add_argument('--observe-gp-gpio-reads',action='store_true',help='Include GPIO read accesses in diagnostic trace')
p.add_argument('--request-pin',choices=('1.4','1.0'),default='1.4',help='Explicit GP request-wire control;1.4 is retained recipe,1.0 is the native application GPIO configuration candidate')
p.add_argument('--observe-capture',action='store_true',help='Bounded IPU capture-register/frame observation; may perturb timing')
p.add_argument('--observe-fp-ready',action='store_true',help='Bounded read-only external IRQ setup/delivery observation')
p.add_argument('--observe-spi',action='store_true',help='Bounded peripheral SPI anomaly/reset observer; no native execution hook')
p.add_argument('--observe-timer-config',action='store_true',help='Existing QEMU clock-frequency tracepoints only; timer reads/writes and per-tick tracing are excluded')
p.add_argument('--link-live-from-reset',action='store_true',help='Peripheral control: deliver actual GPIO events from reset instead of replaying them after the model default four-second delay')
p.add_argument('--hold-link-edges',action='store_true',help='Isolated peripheral experiment: use existing one-edge/pending-interrupt hold mechanism; not a qualified Supra hardware behavior')
p.add_argument('--adaptive-fp-clock',action='store_true',help='Use QEMU adaptive instruction timing for FP; original firmware and graphics clock unchanged')
p.add_argument('--aligned-fp-clock',action='store_true',help='Keep fixed shift=2 instruction timing and enable QEMU host-clock alignment; no guest timer or supervisor changes')
p.add_argument('--host-fp-clock',action='store_true',help='Explicit clock-coherence control: remove FP instruction timing; native supervision remains mandatory')
p.add_argument('--instruction-clock',action='store_true',help='Explicit graphics CPU instruction-clock experiment; no calibrated wall-time claim')
p.add_argument('--shared-clock',action='store_true',help='Experimental QEMU build: GP virtual timers follow unaltered FP instruction time; uninterrupted runs only')
a=p.parse_args();root=a.workspace.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
assert sum((a.adaptive_fp_clock,a.host_fp_clock,a.aligned_fp_clock))<=1, 'Choose one FP clock control'
assert not a.shared_clock or not any((a.adaptive_fp_clock,a.host_fp_clock,a.aligned_fp_clock,a.instruction_clock)),'Shared clock uses the original FP instruction clock'
repo=Path(__file__).resolve().parents[2];qemu=a.qemu.resolve();plugin=a.plugin.resolve() if a.plugin else None
extra=[]
if a.observe_gp_gpio or a.observe_gp_gpio_reads:
 events=out/'gpio-events.txt'
 events.write_text('imx_gpio_write\nimx_gpio_set\n'+('imx_gpio_read\n' if a.observe_gp_gpio_reads else ''))
 extra+=['-trace','events='+str(events)+',file='+str(out/'gpio-config.log')]
if a.observe_timer_config:
 events=out/'timer-events.txt'
 events.write_text('imx_gpt_set_freq\nimx_epit_get_freq\nimx6_ccm_get_clock_frequency\n')
 extra+=['-trace','events='+str(events)+',file='+str(out/'timer-config.log')]
if plugin:extra+=['-plugin',str(plugin)+',out='+str(out/'plugin-events.jsonl')]
if a.instruction_clock:extra+=['-icount','shift=2,sleep=on']
fp_extra=['-plugin',str(a.fp_plugin.resolve())+',out='+str(out/'fp-plugin-events.jsonl')] if a.fp_plugin else []
w=out/'qemu-launch';w.write_text('#!'+sys.executable+'\nimport os,sys\na=sys.argv[1:]\nif "minidig" in a:a += '+repr(extra)+'\nif "minikss" in a:a += '+repr(fp_extra)+'\nif "minikss" in a and '+repr(a.adaptive_fp_clock)+':\n assert a[a.index("-icount")+1]=="shift=2,sleep=on"\n a[a.index("-icount")+1]="shift=auto,sleep=on"\nif "minikss" in a and '+repr(a.host_fp_clock)+':\n i=a.index("-icount");assert a[i+1]=="shift=2,sleep=on"\n del a[i:i+2]\nos.execv('+repr(str(qemu))+',['+repr(str(qemu))+']+a)\n');w.chmod(0o700)
if a.aligned_fp_clock:
 source=w.read_text();needle='os.execv('
 assert source.count(needle)==1
 w.write_text(source.replace(needle,'if "minikss" in a:\n assert a[a.index("-icount")+1]=="shift=2,sleep=on"\n a[a.index("-icount")+1]="shift=2,sleep=on,align=on"\n'+needle))
if a.shared_clock:
 source=w.read_text();needle='os.execv('
 assert source.count(needle)==1
 w.write_text(source.replace(needle,'if "minikss" in a or "minidig" in a:\n os.environ["SUPRA_SHARED_CLOCK"]='+repr(str(out/'virtual-clock'))+'\n os.environ["SUPRA_SHARED_CLOCK_ROLE"]="source" if "minikss" in a else "follower"\n'+needle))
source=w.read_text();needle='os.execv('
assert source.count(needle)==1
w.write_text(source.replace(needle,'if "minidig" in a:\n os.environ["MINIDIG_REQ"]='+repr(a.request_pin)+'\n'+needle))
env=dict(os.environ,SUPRA_MIPI_LINK=str(out/'mipi-link'),SUPRA_GDC_LOG=str(out/'gdc.jsonl'))
if a.observe_fp_ready:env['SUPRA_FP_READY_LOG']=str(out/'fp-ready.jsonl')
if a.observe_spi:env['SUPRA_SPI_LIFECYCLE_LOG']=str(out/'spi-lifecycle.jsonl')
if a.link_live_from_reset:env['MINIKSS_LINKWAIT']='0'
if a.observe_capture:
 env['SUPRA_CAPTURE_REG_LOG']=str(out/'capture-regs.jsonl')
 env['SUPRA_GDC_READ_LOG']=str(out/'gdc-reads.jsonl')
if a.observe_link_edges:
 env['SUPRA_LINK_EDGE_LOG']=str(out/'link-edges.jsonl')
 env['SUPRA_LINK_REQUEST_LOG']=str(out/'link-requests.jsonl')
 env['SUPRA_SPI_READY_LOG']=str(out/'spi-ready.jsonl')
if a.hold_link_edges:env.update(MINIKSS_LINKEDGE='1',MINIKSS_LINKHOLD='1')
cmd=[sys.executable,str(repo/'tools/cluster_hud_coexistence_008/boot.py'),'--prepared',str(root/'outputs/hud-full-emulator-008/supra-mid'),'--hmiemu',str(root/'work/hmiemu-reference'),'--qemu',str(w),'--lab',str(out/'boot'),'--seconds','900']
(out/'identity.json').write_text(json.dumps(dict(scope=__doc__,argv=cmd,extra_graphics_arguments=extra,extra_function_processor_arguments=fp_extra,request_pin=a.request_pin,edge_observation=a.observe_link_edges,fp_ready_observation=a.observe_fp_ready,edge_hold_experiment=a.hold_link_edges,shared_clock=a.shared_clock,launch_sha256=hashlib.sha256(w.read_bytes()).hexdigest(),link_live_from_reset=a.link_live_from_reset,link_initial_delay_ms=0 if a.link_live_from_reset else 4000,adaptive_fp_clock=a.adaptive_fp_clock,aligned_fp_clock=a.aligned_fp_clock,host_fp_clock=a.host_fp_clock,sha256={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [Path(__file__),qemu]+([plugin] if plugin else [])+([a.fp_plugin.resolve()] if a.fp_plugin else [])},debugger=False,receiver_patch=False),indent=2)+'\n')
with (out/'stdout').open('w') as stdout,(out/'stderr').open('w') as stderr:
 r=subprocess.run(cmd,env=env,stdout=stdout,stderr=stderr)
serial=out/'boot/supra-mid/run/q_ser0.txt';text=serial.read_text(errors='replace') if serial.exists() else ''
(out/'result.json').write_text(json.dumps(dict(returncode=r.returncode,
 native_reset_requests=text.count('WDGM RequestReset'),capture_start_failures=text.count('gh_VC_StartCapture() failed'),
 no_native_reset_logged='WDGM RequestReset' not in text,
 boot_or_application_qualification=False),indent=2)+'\n');r.check_returncode()
