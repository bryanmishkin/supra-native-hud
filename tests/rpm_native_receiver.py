"""Fast production feed/worker against unchanged paired008, offline only.

The DSI source/diagnostics/ignition/lease are disclosed fixtures. The receiver
executes native code and produces the PNGs. PNG polling is NOT a 25ms latency
measurement. Uses a private clone, fixed loopback peer ports, serial runs.
"""
import argparse, hashlib, json, os, select, shutil, signal, socket, struct
import subprocess, sys, tempfile, threading, time
from pathlib import Path
from PIL import Image

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def pixels(path):return Image.open(path).convert('RGB').tobytes()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('workspace','worker','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--display-recovery',action='store_true',help='Delay exact native read replies across the worker deadline; prove cleanup without reconnect/replay')
    p.add_argument('--display-style',type=int,choices=range(1,9))
    p.add_argument('--ramp',action='store_true',help='Use Ramp with disclosed file-fed RPM and modeled factory diagnostics')
    a=p.parse_args();root=a.workspace.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    repo=Path(__file__).resolve().parents[1]
    sys.path[:0]=[str(root/'work/hmiemu-reference'),str(repo/'tools')]
    from hmiemu.probe import load_controls,plan,Message
    from hmiemu.ports.endpoints import pack_can
    from hmiemu.ports.someip_gate import ric_string
    from standalone_integration import exact
    from v22_integration import V22Server
    from ric_rle32 import decode_bgra
    def packet(s):
        h=exact(s,16);n=int.from_bytes(h[4:8],'big');assert 8<=n<=65544
        return h+exact(s,n-8)
    def dump(name,obj):(out/name).write_text(json.dumps(obj,indent=2)+'\n')
    upgrade=root/'outputs/v22-upgrade-20261207';work=out/'emulator-work';work.mkdir()
    subprocess.run(['cp','-cR',str(upgrade/'emulator-work/supra-mid'),str(work/'supra-mid')],check=True)
    runtime=work/'supra-mid'
    for name in ('run','out','state'):shutil.rmtree(runtime/name);(runtime/name).mkdir()
    names=('5ffc.bin','5ffb.bin','5ffe.bin','5ffd.bin','nor.bin','full.bin','k_image.bin')
    before={n:digest(runtime/n) for n in names};dump('firmware-before.json',before)
    profile=root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin'
    dump('identities.json',dict(worker_sha256=digest(a.worker),profile_sha256=digest(profile)))
    env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(upgrade/'emulator-work/tools/qemu-11.1.3/build-x86/qemu-system-arm'),HMIEMU_PYTHON=sys.executable,HMIEMU_RUN_LIMIT='420',HMIEMU_DEV_BOARDLOG='0')
    for k in ('HMIEMU_DEV_KPATCH','HMIEMU_DEV_GPATCH','HMIEMU_DEV_NAVI_BOTH','HMIEMU_DEV_GDB','HMIEMU_DEV_KGDB'):env.pop(k,None)
    stop=threading.Event();errors=[];threads=[];sockets=[];streams=[];boot=None;worker=None;pressure=None
    tx=[];samples=[];resources=set();uploads={};selections=[];fault={'mode':None,'injected':False,'uploads':0}
    def opened(name):f=(out/name).open('w');streams.append(f);return f
    def threaded(fn):
        def guarded():
            try:fn()
            except Exception as e:
                if not stop.is_set():errors.append(repr(e))
        t=threading.Thread(target=guarded,daemon=True);t.start();threads.append(t)
    def wait(fn,seconds):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            if errors:raise RuntimeError(errors)
            value=fn()
            if value:return value
            time.sleep(.05)
        raise TimeoutError(str(fn))
    short=Path(tempfile.mkdtemp(prefix='rpm-native-'))
    ramp_env={}
    if a.display_style:
        (short/'style').write_text(str(a.display_style)+'\n');ramp_env['SUPRA_V23_STYLE_FILE']=str(short/'style')
    if a.ramp:
        (short/'style').write_text('4\n');(short/'style').chmod(0o600)
        (short/'display').write_text('SUPRA-DISPLAY-21\ncolor=1\nslots=5,6,7,8,9\nwarnings=4,7,6\n');(short/'display').chmod(0o600)
        ramp_env=dict(SUPRA_V23_STYLE_FILE=str(short/'style'),SUPRA_V24_DISPLAY_FILE=str(short/'display'),SUPRA_TEST_RPM_FILE=str(short/'rpm'))
        def ramp_source():
            n=0
            while not stop.is_set():
                stamp=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000
                value=(3000,4000,5000,6000,6500,7000)[(n//30)%6]
                tmp=short/'rpm.new';tmp.write_text(f'{value} {stamp}\n');tmp.replace(short/'rpm');n+=1;stop.wait(.01)
        threaded(ramp_source)
    try:
        boot=subprocess.Popen([sys.executable,'-m','hmiemu','run','supra-mid','--work',str(work),'--json'],env=env,stdin=subprocess.PIPE,stdout=opened('boot.jsonl'),stderr=opened('boot.stderr'),start_new_session=True)
        def ready():
            path=runtime/'run/ports.json'
            if not path.exists():return None
            d=json.loads(path.read_text());return d if d['pid']==boot.pid else None
        ports=wait(ready,25);can=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sockets.append(can)
        controls=load_controls('supra-mid');todo,error=plan(controls,'ignition',['on']);assert not error
        messages=[(Message(controls,m,v),int(m['id'],16),m.get('cycle_ms',100)/1000,0) for m,v in todo]
        def feed():
            while not stop.is_set():
                now=time.monotonic()
                for i,(m,ident,period,due) in enumerate(messages):
                    if now>=due:can.sendto(pack_can(ident,m.next()),('127.0.0.1',ports['can'][0]['port']));messages[i]=(m,ident,period,now+period)
                stop.wait(.01)
        threaded(feed);stop.wait(60)
        remote=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);sockets.append(remote);remote.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        for method,body,n in [(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1),1),(4,struct.pack('>I',200),2)]:
            remote.sendall(struct.pack('>HHIHHBBBB',0xb006,method,len(body)+8,0x5348,n,1,1,0,0)+body)
            while True:
                reply=packet(remote)
                if reply[:2]!=b'\xff\xff':break
            assert reply[14:16]==b'\x80\0'
            assert reply[16:20]==struct.pack('>I',200) if method==1 else reply[16:]==b''
        reference=pixels(root/'outputs/v2-native-worker-emulator-pass-2026-12-01/normal/graphical-cleared-hud.png')
        wait(lambda:pixels(runtime/'out/hud.png')==reference,80)
        for d in ('hud','cluster'):shutil.copyfile(runtime/f'out/{d}.png',out/f'baseline-{d}.png')
        pressure=V22Server('gears',short);ps=socket.socket();ps.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);ps.bind(('127.0.0.1',6801));ps.listen();ps.settimeout(.1);pressure.sockets.append(ps)
        threaded(lambda:pressure.serve(ps,pressure.rpm))
        listener=socket.socket();sockets.append(listener);listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);listener.bind(('127.0.0.1',30502));listener.listen();listener.settimeout(.1)
        wire=opened('transactions.jsonl');samplelog=opened('display-samples.jsonl');(out/'frames').mkdir()
        def relay():
            def idle():
                while select.select([remote],[],[],0)[0]:
                    q=packet(remote);assert q[:4]==b'\xff\xff\x80\0' and len(q)==16,('unexpected idle response',q.hex())
            while not stop.is_set():
                idle()
                try:c,_=listener.accept()
                except socket.timeout:continue
                idle()
                with c:
                    c.settimeout(8);c.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                    while not stop.is_set():
                        try:q=packet(c)
                        except EOFError:break
                        arrival=time.monotonic_ns();remote.sendall(q)
                        while True:
                            reply=packet(remote)
                            if reply[:2]!=b'\xff\xff' and fault['mode'] and not fault['injected'] and fault['uploads']>=8 and time.monotonic()>=fault['not_before'] and int.from_bytes(q[2:4],'big')==2:
                                fault['injected']=True
                                split=16 if fault['mode']=='read-body' else 7
                                c.sendall(reply[:split]);time.sleep(.55);c.sendall(reply[split:])
                            else:c.sendall(reply)
                            if reply[:2]==b'\xff\xff':continue
                            assert reply[:4]==q[:4] and reply[8:12]==q[8:12] and reply[15]==0;break
                        method=int.from_bytes(q[2:4],'big');row=dict(index=len(tx),method=method,arrival_ns=arrival,ack_ns=time.monotonic_ns(),request_hex=q.hex(),reply_hex=reply.hex())
                        if method==3:
                            rid=int.from_bytes(q[20:24],'big');assert rid not in resources;resources.add(rid);fault['uploads']+=1
                            raw=decode_bgra(q[46:],230*36);rgb=bytes(v for i,v in enumerate(raw) if i%4<3);uploads[rid]=hashlib.sha256(rgb).hexdigest();row['pixels_sha256']=uploads[rid]
                        elif method==14:
                            rid=int.from_bytes(q[48:52],'big')
                            if rid:
                                row['pixels_sha256']=uploads[rid];selections.append(row)
                            else:row['withdrawal_without_bitmap']=True
                        elif method==8:resources.remove(int.from_bytes(q[20:24],'big'))
                        tx.append(row);wire.write(json.dumps(row)+'\n');wire.flush()
        threaded(relay)
        def capture():
            known=set()
            while not stop.is_set():
                try:
                    im=Image.open(runtime/'out/hud.png').convert('RGB');crop=im.crop((207,55,437,91));full=hashlib.sha256(im.tobytes()).hexdigest()
                    if full not in known:im.save(out/f'frames/{full}.png');known.add(full)
                    row=dict(at_ns=time.monotonic_ns(),frame=full,pixels_sha256=hashlib.sha256(crop.tobytes()).hexdigest(),latest_transaction=len(tx)-1)
                    samples.append(row);samplelog.write(json.dumps(row)+'\n');samplelog.flush()
                except (OSError,ValueError):pass
                stop.wait(.01)
        threaded(capture);results=[]
        for mode in (('read-header','read-body','steady','flash') if a.display_recovery else ('steady','flash')):
            fault.update(mode=mode if mode.startswith('read-') else None,injected=False,uploads=0,not_before=time.monotonic()+2)
            case=short/mode;case.mkdir();begin=time.monotonic_ns()
            worker=subprocess.Popen([str(a.worker.resolve()),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only','6',str(case/'journal')],env=dict(os.environ,SUPRA_TEST_DSI_LOG=str(case/'dsi.jsonl'),SUPRA_TEST_SOURCE_PERIOD_MS='0',SUPRA_TEST_SERVICE_MS='3',SUPRA_V2_SHIFT_MODE='steady' if mode.startswith('read-') else mode,**ramp_env),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            stdout,stderr=worker.communicate(timeout=20);(case/'stdout').write_bytes(stdout);(case/'stderr').write_bytes(stderr);result=json.loads(stdout)
            assert worker.returncode==(2 if mode.startswith('read-') else 0) and result['cleanup_verified'] and not resources and not errors,(result,stderr,errors)
            if mode.startswith('read-'):
                assert fault['injected'] and result['reason']=='display_transport:read reply recovered'
                assert any(json.loads(s).get('display_io')=='read_query_resynchronized' for s in (case/'journal').read_text().splitlines())
            if a.ramp:
                rows=[json.loads(s) for s in (case/'journal').read_text().splitlines()]
                assert all(r['dashboard_style']==4 for r in rows if 'dashboard_style' in r)
                assert any(r.get('manual_gear') and r['valid'] and r['gear']==3 for r in rows)
            first_selected={}
            for s in selections:
                if s['arrival_ns']>=begin:first_selected.setdefault(s['pixels_sha256'],s['arrival_ns'])
            matches=[s for s in samples if s['at_ns']>=begin and s['pixels_sha256'] in first_selected
                     and first_selected[s['pixels_sha256']]<=s['at_ns']]
            assert len({s['pixels_sha256'] for s in matches})>=5,(mode,len(matches))
            wait(lambda:all(pixels(runtime/f'out/{d}.png')==pixels(out/f'baseline-{d}.png') for d in ('hud','cluster')),40)
            for d in ('hud','cluster'):shutil.copyfile(runtime/f'out/{d}.png',out/f'{mode}-restored-{d}.png')
            results.append(dict(mode=mode,worker=result,matched_complete_frame_observations=len(matches),distinct_matched_frames=len({s['pixels_sha256'] for s in matches}),both_displays_exactly_restored=True));print(json.dumps(results[-1]),flush=True)
        assert not pressure.errors and not errors
        dump('summary.json',dict(cases=results,unchanged_receiver_inputs=all(digest(runtime/n)==h for n,h in before.items()),physical_timing_proven=False,scope='Native paired008 frame matches under fast host worker; modeled source/ignition/diagnostics/admission; PNG observations are not scanout timing'))
    finally:
        if worker and worker.poll() is None:worker.terminate();worker.wait(timeout=10)
        stop.set()
        if pressure:pressure.close()
        for s in sockets:s.close()
        for t in threads:t.join(3)
        if boot and boot.poll() is None:
            os.killpg(boot.pid,signal.SIGTERM)
            try:boot.wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(boot.pid,signal.SIGKILL);boot.wait(timeout=5)
        for f in streams:f.close()
        shutil.copytree(short,out/'worker-evidence');shutil.rmtree(short)
        dump('errors.json',errors)

if __name__=='__main__':main()
