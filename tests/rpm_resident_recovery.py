"""Offline real feed/worker/resident processes with modeled DSI and loopback RIC.

No target service, ECU or receiver is contacted. Failures and raw test evidence
are retained even when an assertion fails. Tests run serially on shared ports.
"""
import argparse,json,os,shutil,socket,struct,subprocess,tempfile,time
from pathlib import Path
from v22_integration import V22Server

def wait(fn,seconds=5):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if fn():return
        time.sleep(.005)
    raise AssertionError('condition deadline')
def rows(p):
    if not p.exists():return []
    return [json.loads(s) for s in p.read_text().splitlines() if s.endswith('}')]
def run(a,case):
    dest=a.out/case;dest.mkdir();tmp=Path(tempfile.mkdtemp(prefix='rpm-r-'))
    root=tmp/'app';state=tmp/'state';root.mkdir(mode=0o700);(tmp/'dsi').mkdir()
    shutil.copyfile(a.profile,root/'supra-profile.bin');shutil.copy2(a.worker,root/'supra-standalone-parked-qnx')
    if getattr(a,'style',None) is not None:(root/'dashboard-style').write_text(str(a.style)+'\n')
    control=tmp/'source';control.write_text('normal\n')
    if case.startswith('display-'):
        from display_recovery_server import DisplayServer
        server=DisplayServer(case,tmp)
    else:server=V22Server('gears',tmp)
    if case=='frame-age':server.mode='delayed-stale'
    server.start()
    env=dict(os.environ,SUPRA_TEST_DSI_DIR=str(tmp/'dsi'),SUPRA_TEST_DSI_CONTROL=str(control))
    env.pop('SUPRA_TEST_DSI_LOG',None)
    stdout=(tmp/'stdout').open('wb');stderr=(tmp/'stderr').open('wb')
    proc=subprocess.Popen([str(a.resident),str(root),str(state),'test-only'],env=env,stdout=stdout,stderr=stderr)
    seq=0
    def command(h,b=b''):
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(5);s.connect(str(state/'factory.sock'));s.sendall(h+b);return s.recv(64)
    def event(role,idle):
        nonlocal seq
        for method in (9,4):
            seq+=1;b=struct.pack('>I',100 if role else 200)
            if method==9:
                ident,kind=(101,46) if role else (0x21000000,33)
                payload=struct.pack('>IB',ident,kind)
                payload+=struct.pack('>I',0xffffffff if idle else 109) if role else struct.pack('>IIBQQdI',0xffffffff,0xffffffff,0 if idle else 2,0,0,0.,0xffffffff)
                b+=struct.pack('>IBII',ident,kind,len(payload),3 if role else 2)+payload
            p=struct.pack('>HHIHHBBBB',0xb00e if role else 0xb006,method,len(b)+8,1,seq,1,1,0,0)+b
            assert command(b'PRE1'+bytes([role,0,0,0]),struct.pack('>I',len(p))+p)==b'CLEAN\n'
            assert not server.resources
            assert command(b'TESTREQ1',struct.pack('>I',len(p))+p)==b'OK\n'
            ack=p[:4]+struct.pack('>I',8)+p[8:14]+b'\x80\x00'
            assert command(b'TESTACK1',struct.pack('>I',len(ack))+ack)==b'OK\n'
    def critical():
        return [r for p in root.rglob('*.jsonl') if 'critical' in p.name for r in rows(p)]
    try:
        wait(lambda:(state/'ready').exists());event(0,True);event(1,True)
        if case!='frame-age' and not case.startswith('display-'):
            wait(lambda:server.uploads>=5)
            control.write_text('block-sport\n' if case=='blocked-send' else 'drop-rpm\n')
            if case=='uncertain-cleanup':
                wait(lambda:any(r['event']=='dropped_rpm' for p in (tmp/'dsi').glob('*.jsonl') for r in rows(p)))
                last=max(r['sample_ms'] for p in (tmp/'dsi').glob('*.jsonl') for r in rows(p) if r['event']=='reply' and r['function']==0xcd0)
                wait(lambda:time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000-last>=250)
                server.mode='lost-remove-ack'
        wait(lambda:(state/'last-result').exists(),7)
        outcome=json.loads((state/'last-result').read_text())
        expected=('display_transport:read reply recovered' if case.startswith('display-') else 'RPM stale' if case=='frame-age' else 'rpm_transport:factory feed stale')
        assert outcome['reason']==expected,outcome
        if case=='uncertain-cleanup':
            proc.wait(timeout=8);assert proc.returncode==2 and (root/'disabled').exists()
            assert not outcome['cleanup_verified'] and int((state/'worker.starts').read_text())==1
            return dict(case=case,quarantine=True,starts=1)
        assert outcome['cleanup_verified'] and not server.resources
        wait(lambda:any(r.get('rpm_exit_state') for r in critical()))
        snap=next(r for r in critical() if r.get('rpm_exit_state'))
        scheduled=next(r for r in critical() if r.get('input_recovery_scheduled') or r.get('display_read_recovery_scheduled'))
        assert snap['reason']==expected
        if case.startswith('display-'):
            assert scheduled['delay_ms']==250,scheduled
            assert snap['latest_sample_valid'] and snap['snapshot_ms']-snap['latest_sample_ms']<50,snap
            assert server.injected and server.reply_at>=server.fault_at+.5
            notes=[r for r in critical() if r.get('display_io')]
            assert any(r['display_io']=='read_query_resynchronized' for r in notes),notes
            if case=='display-removal':
                assert any(r['display_io']=='resource_removal_confirmed_late' for r in notes),notes
        elif case=='frame-age':
            assert snap['stage']=='inactive_upload',snap
            assert snap['snapshot_ms']-snap['frame_sample_ms']>300
            assert snap['latest_sample_valid'] and snap['snapshot_ms']-snap['latest_sample_ms']<50,snap
            assert scheduled['delay_ms']==1000
        else:
            assert snap['stage']=='source_read',snap
            assert snap['snapshot_ms']-snap['latest_sample_ms']>=300,snap
            assert scheduled['delay_ms']==250,scheduled
            if case=='blocked-send':
                assert snap['poll_send_in_flight'] and snap['poll_send_function']==0xc7b,snap
                assert not snap['pending']
            else:
                assert snap['pending'] and not snap['poll_send_in_flight'],snap
                # A lost RPM request does not stop independent sport callbacks.
                assert snap['last_any_callback_ms']>snap['last_valid_ms'],snap
                log=next((tmp/'dsi').glob('*.jsonl'));d=rows(log)
                dropped=[r for r in d if r['event']=='dropped_rpm'];assert len(dropped)==1,dropped
                assert not [r for r in d if r['event']=='request' and r['function']==0xcd0 and r['at_ms']>dropped[0]['request_ms']],d
        before=server.uploads
        if case.endswith('factory-during-retry'):
            event(0,False);control.write_text('normal\n');time.sleep(.65)
            assert int((state/'worker.starts').read_text())==1 and server.uploads==before
            event(0,True)
        elif case.endswith('stop-during-retry'):
            assert command(b'STOPAPP1')==b'CLEAN\n';proc.wait(timeout=5)
            assert proc.returncode==0 and int((state/'worker.starts').read_text())==1 and not server.resources
            return dict(case=case,starts=1,stopped=True,snapshot=snap)
        elif case=='persistent-loss':
            wait(lambda:len([r for r in critical() if r.get('input_recovery_scheduled')])>=4,18)
            plans=[r for r in critical() if r.get('input_recovery_scheduled')]
            assert [r['delay_ms'] for r in plans[:4]]==[250,2000,4000,30000],plans
            assert int((state/'worker.starts').read_text())==4
            time.sleep(.35);assert int((state/'worker.starts').read_text())==4 and not server.resources
        else:control.write_text('normal\n')
        if case!='persistent-loss':
            wait(lambda:server.uploads>=before+3,6)
            assert int((state/'worker.starts').read_text())==2
            wait(lambda:any(r.get('frame_selected') for r in rows(state/'active.jsonl')),2)
            # Separate actual processes, each has its own fresh source clock.
            logs=sorted((tmp/'dsi').glob('*.jsonl'));assert len(logs)==2
            starts=sorted(rows(p)[0]['at_ms'] for p in logs)
            second=[rows(p) for p in logs if rows(p)[0]['at_ms']==starts[1]][0]
            assert any(r['event']=='reply' and r['function']==0xcd0 for r in second)
            assert starts[1]>=scheduled['not_before_ms'],(starts,scheduled)
            recovery_ms=starts[1]-snap['snapshot_ms']
        else:recovery_ms=None
        assert not (root/'disabled').exists()
        assert command(b'STOPAPP1')==b'CLEAN\n';proc.wait(timeout=6)
        assert proc.returncode==0 and not server.resources and not server.errors,server.errors
        return dict(case=case,cleanup=True,starts=int((state/'worker.starts').read_text()),snapshot=snap,scheduled=scheduled,restart_from_exit_snapshot_ms=recovery_ms)
    finally:
        if proc.poll() is None:proc.terminate();proc.wait(timeout=8)
        server.close();stdout.close();stderr.close()
        (tmp/'server.json').write_text(json.dumps(dict(uploads=server.uploads,remaining_resources=list(server.resources),errors=server.errors),indent=2))
        shutil.copytree(tmp,dest/'raw',ignore=shutil.ignore_patterns('*.sock','*.handoff'))
        shutil.rmtree(tmp)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('resident','worker','profile','out'):p.add_argument('--'+k,type=lambda s:Path(s).resolve(),required=True)
    p.add_argument('--style',type=int,choices=range(1,10))
    p.add_argument('--cases',nargs='+',choices=['lost-reply','blocked-send','frame-age','factory-during-retry','stop-during-retry','persistent-loss','uncertain-cleanup','display-header','display-body','display-removal','display-factory-during-retry','display-stop-during-retry'])
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);result=[]
    for case in a.cases or ('lost-reply','blocked-send','frame-age','factory-during-retry','stop-during-retry','persistent-loss','uncertain-cleanup'):
        r=run(a,case);result.append(r);(a.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(case,'passed',flush=True)
