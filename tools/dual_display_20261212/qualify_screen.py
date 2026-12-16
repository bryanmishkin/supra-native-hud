#!/usr/bin/env python3
"""Execute the actual Screen inventory in a disposable QNX emulator, never a car."""
import argparse,hashlib,json,os,re,shutil,socket,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--rootfs',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--secondary-stock-config',action='store_true');p.add_argument('--guard-rehearsal',action='store_true');p.add_argument('--guard-binary',type=Path);p.add_argument('--normal-boot-trial',action='store_true');p.add_argument('--recovery-rehearsal',action='store_true');a=p.parse_args()
assert not a.guard_binary or a.guard_rehearsal
root=a.workspace.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
origin=root/'outputs/v22-native-menus-20261207/emulator-source';base=root/'outputs/v22-native-hmi-20261207';source=out/'emulator-source';tree=out/'rootfs'
for s,d in [(origin,source),(a.rootfs.resolve(),tree)]:subprocess.run(['cp','-cR',str(s),str(d)],check=True)
if a.guard_rehearsal or a.normal_boot_trial or a.recovery_rehearsal:
 # The minimal Screen rootfs omits /tmp. Supply an ordinary private-emulator
 # scratch directory; this is not the car's RAM mount or storage qualification.
 scratch=tree/'tmp';assert not scratch.exists() and not scratch.is_symlink()
 scratch.mkdir(mode=0o1777);scratch.chmod(0o1777)
 if a.guard_binary:
  assert a.guard_binary.is_file() and not a.guard_binary.is_symlink()
  standalone=scratch/'supra-dual-guard-qnx';shutil.copy2(a.guard_binary,standalone);standalone.chmod(0o700)
 bootstrap=source/'tools/embed-qnx6-rootfs.py';before=bootstrap.read_text()
 needle='        "/proc/boot/screen-test\\n"'
 assert before.count(needle)==1
 after=before.replace(needle,'        "/bin/ln -sPf /fs/sda0/tmp /tmp || exit 1\\n"\n'+needle)
 if a.normal_boot_trial:
  var=tree/'var';var.mkdir(exist_ok=True);(var/'opt/supra-hud').mkdir(parents=True,exist_ok=False)
  after=after.replace(needle,'        "/bin/ln -sPf /fs/sda0/var /var || exit 1\\n"\n'+needle)
 bootstrap.write_text(after)
 (out/'guard-filesystem-fixture.json').write_text(json.dumps(dict(added='/fs/sda0/tmp',namespace_link='/tmp',mode='1777',bootstrap_before=hashlib.sha256(before.encode()).hexdigest(),bootstrap_after=hashlib.sha256(after.encode()).hexdigest(),scope='Disposable QNX rootfs and own bootstrap only; not a model of physical RAM5 storage'),indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
originals={str(p):sha(p) for p in [origin/'run-emulator.sh',origin/'tools/embed-qnx6-rootfs.py',origin/'tools/graphics-omap5-software.conf',a.binary.resolve(),a.rootfs.resolve()/'lib/libscreen.so.1']}
if a.guard_binary:originals[str(a.guard_binary.resolve())]=sha(a.guard_binary)
if a.secondary_stock_config:
 factory=a.rootfs.resolve()/'lib/graphics/omap5430_ES2_0/graphics-1440_540.conf';originals[str(factory)]=sha(factory)
 text=factory.read_text();display=re.search(r'begin display 2\s+.*?end display',text,re.S).group(0);fb=re.search(r'begin class framebuffer2\s+.*?end class',text,re.S).group(0)
 assert '800 x 480 @ 60' in display and 'pipeline = 2' in fb
 target=source/'tools/graphics-omap5-software.conf';before=target.read_text();after=before.replace('gfx = 1','gfx = 1\n        video1 = 1\n        video2 = 2\n        video3 = 2')
 # Keep the emulator's explicit software compositor. Reuse factory display,
 # framebuffer and pipeline assignments; do not claim this emulates scanout.
 after=after.replace('end winmgr',display+'\n'+fb.replace('vivante-omap5430','sw')+'\nend winmgr');assert after!=before;target.write_text(after)
 (out/'configuration-change.json').write_text(json.dumps(dict(stock_config_sha256=sha(factory),before_sha256=hashlib.sha256(before.encode()).hexdigest(),after_sha256=sha(target),scope='Disposable emulator software compositor plus retained secondary display/pipeline entries'),indent=2)+'\n')
(out/'input-identities.json').write_text(json.dumps(originals,indent=2)+'\n')
qmp='/tmp/supra-dual-screen-'+hashlib.sha256(str(out).encode()).hexdigest()[:10]+'.sock'
if Path(qmp).exists():raise SystemExit('Refuse occupied QMP socket')
settings=dict(IDRIVE_EMULATOR_PROFILE='omap5-graphics',IDRIVE_SOFTWARE_SCREEN_PROBE='1',IDRIVE_MEMORY_MIB='2048',IDRIVE_TCG_THREAD='multi',IDRIVE_QEMU_CPUS='2',IDRIVE_QEMU_CDC_NETWORK='0',IDRIVE_QNX_PDEBUG='0',IDRIVE_QNX_HMI_WEB_INSPECTOR='0',IDRIVE_HMI_FORCE_START='0',IDRIVE_ANGLE_EGL_HMI='0',IDRIVE_OTF_CAPTURE='0',IDRIVE_QEMU_SHARED_RAM='0')
paths=dict(IDRIVE_BOOT_IMAGE=str(base/'firmware/sda2/boot1.ifs'),IDRIVE_ROOT_ARCHIVE_OUTPUT=str(out/'cache/rootfs.tar.gz'),IDRIVE_ROOTFS_TREE=str(tree),IDRIVE_REALIZED_ROOTFS=str(tree),IDRIVE_SCREEN_TEST_HELPER=str(a.binary.resolve()),IDRIVE_SERIAL0_BACKEND='file',IDRIVE_SERIAL_LOG='{run_dir}/serial.log',IDRIVE_QEMU_DEBUG_LOG='{run_dir}/qemu-debug.log',IDRIVE_QEMU_QMP_SOCKET=qmp)
profile=dict(schema='idrive6-hmi-launch-profile-v1',name='dual-screen-inventory',purpose='Native read-only Screen display prerequisite check',settings=settings,paths=paths)
for stage in ('VERTEX','FRAGMENT'):
 paths['IDRIVE_HMI_'+stage+'_SHADER_MAP_MANIFEST']=str(origin/('tools/shaders/supra-portable-h/'+stage.lower()+'-map.json'))
(out/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
env=dict(os.environ,IDRIVE_CACHE_DIR=str(out/'cache'),IDRIVE_QEMU=str(base/'build/qemu-11.1.3/build-x86/qemu-system-arm'),IDRIVE_DISPLAY='none',TMPDIR=str(base/'build/tmp'))
env['PATH']=str(base/'build/bin')+':/opt/homebrew/opt/llvm/bin:'+env['PATH']
result=dict(native_execution=False,complete=False)
with (out/'launch.stdout').open('w') as stdout,(out/'launch.stderr').open('w') as stderr:
 proc=subprocess.Popen(['/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13',str(source/'tools/run-hmi-profile.py'),str(out/'profile.json'),'--run-id','inventory'],env=env,stdout=stdout,stderr=stderr)
 (out/'owned-process.json').write_text(json.dumps(dict(pid=proc.pid,qmp=qmp),indent=2)+'\n')
 try:
  deadline=time.monotonic()+(540 if a.normal_boot_trial else 360)
  while time.monotonic()<deadline and proc.poll() is None:
   serial=out/'cache/runs/inventory/serial.log';text=serial.read_text(errors='replace') if serial.exists() else ''
   if (a.recovery_rehearsal and 'DUAL_RECOVERY_END' in text) or 'DUAL_SCREEN_INVENTORY_END' in text or 'DUAL_SCREEN_RENDER_END' in text or (a.guard_rehearsal and 'DUAL_TRIAL_GUARD_END' in text) or (a.normal_boot_trial and 'DUAL_BOOT_TRIAL_END' in text):
    result.update(native_execution=True,complete=True,observations=[line for line in text.splitlines() if any(x in line for x in ('DUAL_SCREEN','REFUSE_DISPLAY_COUNT','DISPLAY index='))]);break
   time.sleep(.5)
 finally:
  if proc.poll() is None:
   if not Path(qmp).exists():raise RuntimeError('Owned emulator not controllable through its QMP socket; retain PID for explicit cleanup')
   with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(5);s.connect(qmp);f=s.makefile('rwb');json.loads(f.readline());f.write(b'{"execute":"qmp_capabilities"}\n');f.flush()
    while 'return' not in json.loads(f.readline()):pass
    f.write(b'{"execute":"quit"}\n');f.flush()
   proc.wait(timeout=15)
  result['launcher_exit']=proc.returncode
serial=out/'cache/runs/inventory/serial.log';text=serial.read_text(errors='replace') if serial.exists() else ''
result['native_execution']='DUAL_SCREEN_INVENTORY_BEGIN' in text or 'DUAL_SCREEN_RENDER_BEGIN' in text or (a.guard_rehearsal and 'DUAL_TRIAL_GUARD_BEGIN' in text)
result['observations']=[line for line in text.splitlines() if any(x in line for x in ('DUAL_SCREEN','REFUSE_DISPLAY_COUNT','DISPLAY index=','SCREEN_', 'FIRST_POST','DUAL_TRIAL_GUARD'))]
if a.guard_rehearsal:result.update(scope='Actual QNX guard with inert resident fixtures; no Screen or vehicle execution',passed='DUAL_TRIAL_GUARD_END passed=1' in text)
if a.normal_boot_trial:result.update(native_execution='DUAL_BOOT_TRIAL_BEGIN' in text,scope='Actual QNX normal-boot guard source with inert child logic; not the compiled application or native factory startup',passed='DUAL_BOOT_TRIAL_END passed=1' in text,observations=[line for line in text.splitlines() if 'DUAL_BOOT_TRIAL' in line])
if a.recovery_rehearsal:result.update(native_execution='DUAL_RECOVERY_BEGIN' in text,scope='Actual combined QNX supervisor reap and evidence paths with inert children; no native factory service or capture',passed='DUAL_RECOVERY_END passed=1' in text,observations=[line for line in text.splitlines() if 'DUAL_RECOVERY' in line or 'Real resident evidence' in line])
result['originals_unchanged']=all(sha(Path(p))==h for p,h in originals.items());assert result['originals_unchanged']
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
