"""Combined native-menu / real supervisor-worker / stock paired008 rehearsal.

All network endpoints are loopback. QNX preference observation is the disclosed
filesystem bridge; telemetry and factory lease observations are test fixtures.
Native menu callbacks and receiver pixels are never replaced by host drawings.
"""
import argparse, hashlib, json, os, select, shutil, signal, socket, struct, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path
from PIL import Image
from bridge import Observer

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--workspace', type=Path, required=True)
p.add_argument('--evidence', type=Path, required=True)
p.add_argument('--hmi-run', default='combined-a')
p.add_argument('--minimal',action='store_true')
p.add_argument('--horizontal',action='store_true',help='Native horizontal-bar controls and explicit RPM/gear fixtures')
p.add_argument('--horizontal-completion',action='store_true',help='Independent saved-state on/off and visible cleanup confirmation')
p.add_argument('--v24',action='store_true');p.add_argument('--v23',action='store_true');p.add_argument('--worker',type=Path);p.add_argument('--supervisor',type=Path)
a = p.parse_args()
if a.horizontal_completion:a.horizontal=True
if a.horizontal:a.minimal=True
if a.minimal:a.v24=True
if a.v24:a.v23=True
if a.v23 and (not a.worker or not a.supervisor):p.error("V2.3 requires explicit worker and supervisor binaries")
root = a.workspace.resolve(); out = a.evidence.resolve()
repo = Path(__file__).resolve().parents[2]; upgrade = root/'outputs/v22-upgrade-20261207'
run = out/'cache/runs'/a.hmi_run; resultdir = out/('combined-completion' if a.horizontal_completion else 'combined'); resultdir.mkdir(exist_ok=False)
sys.path[:0] = [str(root/'work/hmiemu-reference'), str(repo/'tests'), str(repo/'tools')]
from hmiemu.probe import load_controls, plan, Message
from hmiemu.ports.endpoints import pack_can
from hmiemu.ports.someip_gate import ric_string
from standalone_integration import exact
from v22_integration import V22Server
from ric_rle32 import decode_bgra

def dump(path, data): path.write_text(json.dumps(data, indent=2)+'\n')
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def wait(fn, seconds=60):
    end = time.monotonic()+seconds
    while time.monotonic()<end:
        if errors: raise RuntimeError(errors)
        value = fn()
        if value: return value
        time.sleep(.1)
    raise TimeoutError(getattr(fn, '__name__', repr(fn)))
def packet(s):
    h = exact(s,16); n = int.from_bytes(h[4:8],'big')
    assert 8<=n<=65544
    return h+exact(s,n-8)
def pixels(path): return Image.open(path).convert('RGB').tobytes()

errors=[]; stop=threading.Event(); bridge=None; resident=None; boot=None; pressure=None
streams=[]; stages=[]; tx=[]; samples=[]; uploads=[]; resources=set(); threads=[]
short=Path(tempfile.mkdtemp(prefix='v22-combined-')); persistent=short/'release'; persistent.mkdir(mode=0o700)
work=resultdir/'emulator-work'; work.mkdir()
subprocess.run(['cp','-cR',str(upgrade/'emulator-work/supra-mid'),str(work/'supra-mid')],check=True)
runtime=work/'supra-mid'
for name in ('run','out','state'):
    shutil.rmtree(runtime/name); (runtime/name).mkdir()
names=('5ffc.bin','5ffb.bin','5ffe.bin','5ffd.bin','nor.bin','full.bin','k_image.bin')
before={n:digest(runtime/n) for n in names}; dump(resultdir/'firmware-before.json',before)
worker=a.worker or upgrade/'host/worker-final'; supervisor=a.supervisor or upgrade/'host/resident-final'
shutil.copyfile(worker,persistent/'supra-standalone-parked-qnx'); (persistent/'supra-standalone-parked-qnx').chmod(0o700)
shutil.copyfile(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin',persistent/'supra-profile.bin')
dump(resultdir/'identities.json',dict(worker=digest(worker),supervisor=digest(supervisor),profile=digest(persistent/'supra-profile.bin')))
env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(upgrade/'emulator-work/tools/qemu-11.1.3/build-x86/qemu-system-arm'),HMIEMU_PYTHON=sys.executable,HMIEMU_RUN_LIMIT='1400',HMIEMU_DEV_BOARDLOG='0')
for k in ('HMIEMU_DEV_KPATCH','HMIEMU_DEV_GPATCH','HMIEMU_DEV_NAVI_BOTH','HMIEMU_DEV_GDB','HMIEMU_DEV_KGDB'): env.pop(k,None)
def opened(name, mode='w'):
    f=(resultdir/name).open(mode); streams.append(f); return f
def threaded(fn):
    def guard():
        try: fn()
        except Exception as e:
            if not stop.is_set(): errors.append(repr(e))
    t=threading.Thread(target=guard,daemon=True); threads.append(t); t.start()
def command(header,payload=b''):
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(5); s.connect(str(state/'factory.sock')); s.sendall(header+payload); return s.recv(64)
seq=0
def factory_idle():
    global seq
    for role in (0,1):
        for method in (9,4):
            seq+=1; b=struct.pack('>I',100 if role else 200)
            if method==9:
                ident,kind=(101,46) if role else (0x21000000,33)
                payload=struct.pack('>IB',ident,kind)
                payload+=struct.pack('>I',0xffffffff) if role else struct.pack('>IIBQQdI',0xffffffff,0xffffffff,0,0,0,0.,0xffffffff)
                b+=struct.pack('>IBII',ident,kind,len(payload),3 if role else 2)+payload
            q=struct.pack('>HHIHHBBBB',0xb00e if role else 0xb006,method,len(b)+8,1,seq,1,1,0,0)+b
            assert command(b'PRE1'+bytes([role,0,0,0]),struct.pack('>I',len(q))+q)==b'CLEAN\n'
            assert command(b'TESTREQ1',struct.pack('>I',len(q))+q)==b'OK\n'
            ack=q[:4]+struct.pack('>I',8)+q[8:14]+b'\x80\0'
            assert command(b'TESTACK1',struct.pack('>I',len(ack))+ack)==b'OK\n'
def speed_kph(value):
    assert a.minimal and 0<=value<=255
    p=short/'speed.new';p.write_text(str(value)+'\n');p.replace(short/'speed-kph')
    with (resultdir/'simulated-speed.jsonl').open('a') as f:f.write(json.dumps(dict(kph=value,monotonic_ns=time.monotonic_ns(),source='host factory diagnostic fixture'))+'\n')
if a.minimal:speed_kph(80)
telemetry=dict(rpm=6500,gear_raw=0x84)
def set_telemetry(**values):
    assert a.horizontal and set(values)<=set(telemetry)
    if 'rpm' in values:assert 0<=values['rpm']<=7700
    if 'gear_raw' in values:assert 0<=values['gear_raw']<=255
    telemetry.update(values)
    p=short/'gear.new';p.write_text(str(telemetry['gear_raw'])+'\n');p.replace(short/'gear-raw')
    with (resultdir/'simulated-rpm-gear.jsonl').open('a') as f:f.write(json.dumps(dict(telemetry,monotonic_ns=time.monotonic_ns()))+'\n')
if a.horizontal:
    set_telemetry()
    def rpm_source():
        while not stop.is_set():
            p=short/'rpm.new';p.write_text('%s %s\n'%(telemetry['rpm'],time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000));p.replace(short/'rpm')
            stop.wait(.02)
    threaded(rpm_source)
def start_resident(number):
    global state,resident
    state=short/f'state-{number}'
    resident_env=dict(os.environ)
    if a.v24:resident_env.update(SUPRA_V24_DISPLAY_FILE=str(persistent/'display-profile-v21'),SUPRA_V21_METRIC_TIMING='1')
    if a.minimal:resident_env.update(SUPRA_MINIMAL_FILE=str(persistent/'minimal-display'),SUPRA_TEST_SPEED_FILE=str(short/'speed-kph'))
    if a.horizontal:resident_env.update(SUPRA_TEST_RPM_FILE=str(short/'rpm'),SUPRA_TEST_GEAR_FILE=str(short/'gear-raw'))
    resident=subprocess.Popen([str(supervisor),str(persistent),str(state),'test-only'],env=resident_env,stdout=opened(f'resident-{number}.stdout'),stderr=opened(f'resident-{number}.stderr'))
    wait(lambda:(state/'ready').exists(),10); factory_idle()
def stop_resident():
    assert command(b'STOPAPP1')==b'CLEAN\n'
    assert resident.wait(timeout=10)==0
    assert not resources
def key(action, delay=2):
    subprocess.run([sys.executable,str(out/'input.py'),a.hmi_run,action],check=True)
    time.sleep(delay)
def prefs(dashboard=None, enabled=None, flash=None, rpm=None, style=None, color=None):
    expect=dict(zip(('dashboard-mode','shift-light-enabled','shift-mode','shift-rpm'),(dashboard,enabled,flash,rpm)))
    if a.v23:expect.update({'dashboard-style':style,'tach-color':color})
    def test():
        v=bridge.latest
        return v and all(x is None or v[k]==(str(x)+'\n').encode() for k,x in expect.items())
    wait(test,65)
def snapshot(label, duration=2):
    start=time.monotonic_ns(); time.sleep(duration)
    subprocess.run([sys.executable,str(out/'capture.py'),a.hmi_run,label],check=True)
    (run/(label+'.native.html')).write_bytes(urllib.request.urlopen('http://127.0.0.1:43000/UIScene',timeout=30).read())
    for d in ('hud','cluster'): shutil.copyfile(runtime/f'out/{d}.png',resultdir/f'{label}-{d}.png')
    stages.append(dict(label=label,start_ns=start,end_ns=time.monotonic_ns(),bridge_round=bridge.count,files={k:None if v is None else v.hex() for k,v in bridge.latest.items()},resident_pid=resident.pid))
    dump(resultdir/'stages.json',stages); print('STAGE',label,flush=True)
try:
    boot=subprocess.Popen([sys.executable,'-m','hmiemu','run','supra-mid','--work',str(work),'--json'],env=env,stdin=subprocess.PIPE,stdout=opened('receiver-boot.jsonl'),stderr=opened('receiver-stderr'),start_new_session=True)
    def ports_ready():
        f=runtime/'run/ports.json'
        if f.exists():
            d=json.loads(f.read_text()); return d if d['pid']==boot.pid else None
    ports=wait(ports_ready,20); can=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    controls=load_controls('supra-mid'); todo,error=plan(controls,'ignition',['on']); assert not error
    messages=[(Message(controls,m,v),int(m['id'],16),m.get('cycle_ms',100)/1000,0) for m,v in todo]
    def feed():
        while not stop.is_set():
            now=time.monotonic()
            for i,(m,ident,period,due) in enumerate(messages):
                if now>=due: can.sendto(pack_can(ident,m.next()),('127.0.0.1',ports['can'][0]['port'])); messages[i]=(m,ident,period,now+period)
            stop.wait(.01)
    threaded(feed)
    if a.v24:
        from profile_bridge import ProfileObserver
        bridge=ProfileObserver(persistent,opened('preference-bridge.jsonl'),a.minimal)
    else:bridge=Observer(persistent,opened('preference-bridge.jsonl'),{'dashboard-style':('1','2','3'),'tach-color':tuple('012345')} if a.v23 else None)
    def mirror():
        wait(lambda:(run/'serial.log').exists(),300)
        with (run/'serial.log').open('rb') as f:
            pending=b''
            while not stop.is_set():
                b=f.read(32768)
                if not b: stop.wait(.05); continue
                pending+=b
                while b'\n' in pending:
                    line,pending=pending.split(b'\n',1)
                    bridge.line(line.decode(errors='strict'),f.tell()-len(pending))
                if len(pending)>65536: raise ValueError('Native observer line exceeds bound')
    threaded(mirror)
    time.sleep(60)
    remote=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8); remote.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
    for method,body,n in [(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1),1),(4,struct.pack('>I',200),2)]:
        remote.sendall(struct.pack('>HHIHHBBBB',0xb006,method,len(body)+8,0x5348,n,1,1,0,0)+body)
        while True:
            reply=packet(remote)
            if reply[:2]!=b'\xff\xff': break
        assert reply[14:16]==b'\x80\0'
        assert reply[16:20]==struct.pack('>I',200) if method==1 else reply[16:]==b''
    reference=pixels(root/'outputs/v2-native-worker-emulator-pass-2026-12-01/normal/graphical-cleared-hud.png')
    wait(lambda:pixels(runtime/'out/hud.png')==reference,70); time.sleep(15)
    assert pixels(runtime/'out/hud.png')==reference
    for d in ('hud','cluster'): shutil.copyfile(runtime/f'out/{d}.png',resultdir/f'baseline-{d}.png')
    if a.v24:
        from v21_metrics_worker import Peer
        pressure=Peer(resultdir,'all-extra')
    else:pressure=V22Server('gears',resultdir)
    ps=socket.socket(); ps.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); ps.bind(('127.0.0.1',6801)); ps.listen(); ps.settimeout(.1); pressure.sockets.append(ps)
    threaded(lambda:pressure.serve(ps,pressure.rpm))
    listener=socket.socket(); listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); listener.bind(('127.0.0.1',30502)); listener.listen(); listener.settimeout(.2)
    wire=opened('transactions.jsonl'); samplelog=opened('display-samples.jsonl'); idlelog=opened('idle-transport-records.jsonl')
    (resultdir/'wire').mkdir(); (resultdir/'frames').mkdir()
    def relay():
        def idle_records():
            # The receiver-side TCP owner remains connected while no worker
            # exists. Consume ONLY complete native transport cookies here,
            # retaining their exact bytes. No application response is discarded.
            while select.select([remote],[],[],0)[0]:
                idle=packet(remote)
                assert idle[:4]==b'\xff\xff\x80\0' and len(idle)==16,('unsolicited non-cookie record',idle.hex())
                idlelog.write(json.dumps(dict(monotonic_ns=time.monotonic_ns(),raw=idle.hex(),worker_connected=False))+'\n');idlelog.flush()
        while not stop.is_set():
            idle_records()
            try: c,_=listener.accept()
            except socket.timeout: continue
            idle_records()
            with c:
                c.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1); c.settimeout(8)
                while not stop.is_set():
                    try: q=packet(c)
                    except EOFError: break
                    ident=len(tx); path=resultdir/f'wire/request-{ident:05}.bin'; path.write_bytes(q)
                    remote.sendall(q)
                    while True:
                        reply=packet(remote); c.sendall(reply)
                        if reply[:2]==b'\xff\xff': continue
                        assert reply[:4]==q[:4] and reply[8:12]==q[8:12] and reply[15]==0
                        break
                    (resultdir/f'wire/response-{ident:05}.bin').write_bytes(reply)
                    method=int.from_bytes(q[2:4],'big'); rid=int.from_bytes(q[20:24],'big') if len(q)>=24 else None
                    row=dict(index=ident,method=method,return_code=reply[15],monotonic_ns=time.monotonic_ns(),bridge_round=bridge.count)
                    if method==3:
                        raw=decode_bgra(q[46:],230*36); rgb=bytes(v for i,v in enumerate(raw) if i%4<3)
                        row.update(rgb_sha256=hashlib.sha256(rgb).hexdigest(),shift_red=raw[(3*230+220)*4]); resources.add(rid); uploads.append(row)
                    elif method==8: resources.remove(rid)
                    tx.append(row); wire.write(json.dumps(row)+'\n'); wire.flush()
    threaded(relay)
    def capture():
        known=set()
        while not stop.is_set():
            try:
                im=Image.open(runtime/'out/hud.png').convert('RGB'); b=im.tobytes(); h=hashlib.sha256(b).hexdigest()
                if h not in known: im.save(resultdir/f'frames/{h}.png'); known.add(h)
                crop=im.crop((207,55,437,91)); row=dict(monotonic_ns=time.monotonic_ns(),frame=h,crop_sha256=hashlib.sha256(crop.tobytes()).hexdigest(),red=crop.getpixel((220,3))[0],cue=list(crop.getpixel((114,7))),latest_transaction=len(tx)-1,bridge_round=bridge.count)
                samples.append(row); samplelog.write(json.dumps(row)+'\n'); samplelog.flush()
            except (OSError,ValueError): pass  # Producer atomically replaces PNG; retry transient reads.
            stop.wait(.05)
    threaded(capture)
    wait(lambda:bridge.latest,360)
    wait(lambda:'focused=1 rpmFocused=0' in (run/'serial.log').read_text(errors='replace'),180)
    if a.horizontal_completion:
        set_telemetry(rpm=6800,gear_raw=0x84)
        start_resident(1);prefs(dashboard='off',style=9,enabled='on',flash='flash',rpm=6700)
        assert not resources;snapshot('horizontal-completion-off',3)
        key('select');prefs(dashboard='on');wait(lambda:resources,20);snapshot('horizontal-completion-on',6)
        key('select');prefs(dashboard='off');wait(lambda:not resources,20)
        time.sleep(15);snapshot('horizontal-final-withdrawal',4);stop_resident()
    elif a.horizontal:
        from horizontal_steps import exercise
        exercise(globals())
    elif a.minimal:
        from minimal_steps import exercise
        exercise(globals())
    elif a.v24:
        from v24_steps import exercise
        exercise(globals())
    elif a.v23:
        from v23_steps import exercise
        exercise(globals())
    else:
        start_resident(1); wait(lambda:len(uploads)>=4,20); time.sleep(8); snapshot('01-default-steady')
        key('cw'); key('select'); prefs(enabled='off'); snapshot('02-light-off')
        key('select'); prefs(enabled='on'); snapshot('03-light-on')
        key('cw'); key('select'); prefs(flash='flash'); snapshot('04-flashing',5)
        key('select'); prefs(flash='steady'); snapshot('05-steady',3)
        key('cw'); key('select',5); key('select'); key('cw'); prefs(rpm=6600); snapshot('06-threshold-above')
        key('ccw'); prefs(rpm=6500); snapshot('07-threshold-active')
        key('cw'); key('cw'); prefs(rpm=6700); key('select'); key('back'); key('ccw'); key('ccw'); key('ccw'); key('select'); prefs(dashboard='off')
        wait(lambda:not resources,20); time.sleep(15); snapshot('08-dashboard-off')
        key('select'); prefs(dashboard='on'); wait(lambda:resources,20); time.sleep(5); snapshot('09-dashboard-return')
        key('select'); prefs(dashboard='off'); wait(lambda:not resources,20)
        key('cw'); key('select'); prefs(enabled='off'); key('cw'); key('select'); prefs(flash='flash'); snapshot('10-saved-before-restart')
        stop_resident(); start_resident(2); time.sleep(5); assert not resources
        wait(lambda:'SUPRA_EMULATED_RESTART_OLD_PID_GONE' in (run/'serial.log').read_text(errors='replace'),180)
        wait(lambda:(run/'serial.log').read_text(errors='replace').count('SUPRA_NATIVE_INPUT_FOCUS_READY')>=2,180)
        wait(lambda:'focused=1 rpmFocused=0 dashboard=0 enabled=0 flash=1 rpm=6700' in (run/'serial.log').read_text(errors='replace').split('SUPRA_EMULATED_RESTART_OLD_PID_GONE')[-1],120)
        time.sleep(8); assert not resources; snapshot('11-restored-off')
        key('select'); prefs(dashboard='on'); wait(lambda:resources,20); time.sleep(5); snapshot('12-restored-light-off')
        key('cw'); key('select'); prefs(enabled='on'); snapshot('13-restored-threshold-above')
        key('cw'); key('cw'); key('select',5); snapshot('14-restored-rpm-page')
        key('select'); key('ccw'); key('ccw'); prefs(rpm=6500); snapshot('15-restored-flashing',5)
        key('select'); key('back'); key('ccw'); key('ccw'); key('ccw'); key('select'); prefs(dashboard='off'); wait(lambda:not resources,20); time.sleep(15); snapshot('16-final-withdrawal')
        stop_resident()
    for d in ('hud','cluster'): assert pixels(resultdir/f'baseline-{d}.png')==pixels(resultdir/f"{'horizontal-final-withdrawal' if a.horizontal else 'minimal-final-withdrawal' if a.minimal else 'v24-final-withdrawal' if a.v24 else 'v23-final-withdrawal' if a.v23 else '16-final-withdrawal'}-{d}.png")
    assert not pressure.errors and not errors
    if a.v24:dump(resultdir/'diagnostic-requests.json',pressure.raw)
    dump(resultdir/'completed.json',dict(passed=True,stages=len(stages),transactions=len(tx),uploads=len(uploads),observer_rounds=bridge.count,observer_rejected=bridge.rejected,receiver_inputs_unchanged=all(digest(runtime/n)==h for n,h in before.items()),scope='Native instrumented menu callbacks; observed preference bytes bridged to host supervisor/worker; simulated RPM and factory diagnostics; factory lease fixture; stock paired008 renderer. No physical reboot.'))
finally:
    if resident is not None and resident.poll() is None:
        try: stop_resident()
        except Exception as e: errors.append('resident cleanup: '+repr(e)); resident.terminate(); resident.wait(timeout=10)
    stop.set()
    if pressure: pressure.close()
    for t in threads: t.join(3)
    if boot is not None and boot.poll() is None:
        boot.terminate()
        try: boot.wait(timeout=15)
        except subprocess.TimeoutExpired: os.killpg(boot.pid,signal.SIGKILL); boot.wait()
    shutil.copytree(short,resultdir/'host-state')
    for f in streams: f.close()
    dump(resultdir/'cleanup.json',dict(errors=errors,remaining_resources=sorted(resources),resident_exit=None if resident is None else resident.returncode,receiver_exit=None if boot is None else boot.returncode))
    shutil.rmtree(short)
