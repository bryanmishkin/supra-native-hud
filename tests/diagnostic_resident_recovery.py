"""Real feed/worker/resident processes, modeled DSI, loopback display only.

Keeps all failures and demonstrates no new request on an abandoned transaction.
It does not establish physical ECU cancellation or target execution.
"""
import argparse,json,os,shutil,socket,struct,subprocess,tempfile,time
from pathlib import Path
from v22_integration import V22Server
from rpm_resident_recovery import rows,wait

def run(a,case):
    sport=getattr(a,'sport',False)
    dropped_event='dropped_sport' if sport else 'dropped_diagnostic'
    expected_reason='sport_transport:reply stuck' if sport else 'diagnostic_transport:reply stuck'
    dest=a.out/case;dest.mkdir();tmp=Path(tempfile.mkdtemp(prefix='diag-r-'))
    root=tmp/'app';state=tmp/'state';root.mkdir(mode=0o700);(tmp/'dsi').mkdir()
    shutil.copyfile(a.profile,root/'supra-profile.bin');shutil.copy2(a.worker,root/'supra-standalone-parked-qnx')
    control=tmp/'source';control.write_text('normal\n')
    server=V22Server('gears',tmp);server.start()
    env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
    env.update(SUPRA_TEST_DSI_DIR=str(tmp/'dsi'),SUPRA_TEST_DSI_CONTROL=str(control))
    if case=='extra-only':
        prefs=root/'display-profile-v21';prefs.write_text('SUPRA-DISPLAY-21\ncolor=3\nslots=5,6,7,8,9\n');prefs.chmod(0o600)
        env.update(SUPRA_V24_DISPLAY_FILE=str(prefs),SUPRA_V21_METRIC_TIMING='1')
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
    def critical():return [r for p in root.rglob('*.jsonl') if 'critical' in p.name for r in rows(p)]
    def dsi():return [r for p in (tmp/'dsi').glob('*.jsonl') for r in rows(p)]
    def fresh():
        data=rows(state/'active.jsonl')
        if sport:return any(r.get('factory_sport') and r.get('power_valid') for r in data)
        if case=='extra-only':return any(r.get('metric_frame') and all(s['valid'] for s in r['sources']) for r in data)
        return any(r.get('boost_visible') for r in data)
    try:
        wait(lambda:(state/'ready').exists());event(0,True);event(1,True)
        wait(lambda:len([r for r in dsi() if r['event']=='diagnostic_reply'])>=6)
        wait(fresh)
        before=server.uploads
        control.write_text('drop-sport\n' if sport else 'late-diagnostic\n' if case=='late-reply' else 'drop-diagnostic\n')
        if case=='late-reply':
            time.sleep(3.6);assert int((state/'worker.starts').read_text())==1
            assert not any(r.get('diagnostic_recovery_scheduled') for r in critical())
            control.write_text('normal\n');wait(lambda:server.uploads>before+20)
        else:
            wait(lambda:any(r['event']==dropped_event for r in dsi()))
            dropped=next(r for r in dsi() if r['event']==dropped_event)
            if case=='unselected':
                (root/'dashboard-style').write_text('5\n');time.sleep(3.6)
                assert int((state/'worker.starts').read_text())==1 and server.uploads>before
                assert not any(r.get('diagnostic_recovery_scheduled') for r in critical())
            else:
                if case=='uncertain-cleanup':server.mode='lost-cleanup-remove-ack'
                if case!='persistent-loss':control.write_text('normal\n')
                wait(lambda:(state/'last-result').exists(),8)
                outcome=json.loads((state/'last-result').read_text());assert outcome['reason']==expected_reason,outcome
                first=sorted((tmp/'dsi').glob('*.jsonl'),key=lambda p:rows(p)[0]['at_ms'])[0]
                observed=rows(first)
                assert len([r for r in observed if r['event']==dropped_event])==1
                assert not [r for r in observed if ((sport and r['event']=='request' and r['function']==0xc7b and r['at_ms']>dropped['request_ms']) or (not sport and r['event']=='diagnostic_request' and r['request_ms']>dropped['request_ms']))]
                assert any(r['event']=='reply' and r['function']==0xcd0 and r['at_ms']>dropped['request_ms'] for r in [dict(x,at_ms=x.get('received_ms',x.get('at_ms',0))) for x in observed])
                if case=='uncertain-cleanup':
                    proc.wait(timeout=8);assert proc.returncode==2 and (root/'disabled').exists()
                    assert not outcome['cleanup_verified'] and int((state/'worker.starts').read_text())==1
                    return dict(case=case,quarantine=True,starts=1)
                assert outcome['cleanup_verified'] and not server.resources
                wait(lambda:any(r.get('diagnostic_recovery_scheduled') for r in critical()))
                plan=next(r for r in critical() if r.get('diagnostic_recovery_scheduled'))
                if sport:
                    snap=next(r for r in critical() if r.get('sport_request_stalled'))
                    assert snap['function']==0xc7b and snap['wait_ms']==3000 and snap['monotonic_ms']-dropped['request_ms']>=3000
                else:
                    snap=next(r for r in critical() if r.get('diagnostic_exit_state') and r.get('reason')==outcome['reason'])
                    assert snap['abandoned'] and snap['snapshot_ms']-snap['dispatch_ms']>=3000
                assert plan['delay_ms']==250
                if case=='stop-during-retry':
                    assert command(b'STOPAPP1')==b'CLEAN\n';proc.wait(timeout=5)
                    assert int((state/'worker.starts').read_text())==1 and not server.resources
                    return dict(case=case,stopped=True,starts=1)
                if case=='factory-during-retry':
                    event(0,False);time.sleep(.6)
                    assert int((state/'worker.starts').read_text())==1 and not server.resources
                    event(0,True)
                wait(lambda:int((state/'worker.starts').read_text())>=2)
                if case=='persistent-loss':
                    # The second worker keeps valid RPM displayed during the
                    # longer diagnostic wait, rather than a blank cooldown.
                    wait(lambda:len([r for r in dsi() if r['event']==dropped_event])>=2)
                    secondDrop=max(r['request_ms'] for r in dsi() if r['event']==dropped_event)
                    time.sleep(4);n=server.uploads;time.sleep(.3)
                    assert server.uploads>n and int((state/'worker.starts').read_text())==2
                    control.write_text('normal\n')
                    wait(lambda:len([r for r in critical() if r.get('diagnostic_recovery_scheduled')])>=2,10)
                    secondPlan=[r for r in critical() if r.get('diagnostic_recovery_scheduled')][1]
                    assert secondPlan['monotonic_ms']-secondDrop>=10000
                    wait(lambda:int((state/'worker.starts').read_text())==3)
                wait(fresh)
                if case!='extra-only':wait(lambda:any(r.get('manual_gear') and r.get('valid') for r in rows(state/'active.jsonl')))
                assert not (root/'disabled').exists()
        assert command(b'STOPAPP1')==b'CLEAN\n';proc.wait(timeout=8)
        assert proc.returncode==0 and not server.resources and not server.errors,server.errors
        return dict(case=case,passed=True,starts=int((state/'worker.starts').read_text()),cleanup=True,uploads=server.uploads)
    finally:
        if proc.poll() is None:proc.terminate();proc.wait(timeout=8)
        server.close();stdout.close();stderr.close()
        (tmp/'server.json').write_text(json.dumps(dict(uploads=server.uploads,remaining_resources=list(server.resources),errors=server.errors),indent=2))
        shutil.copytree(tmp,dest/'raw',ignore=shutil.ignore_patterns('*.sock','*.handoff'));shutil.rmtree(tmp)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('resident','worker','profile','out'):p.add_argument('--'+k,type=lambda s:Path(s).resolve(),required=True)
    p.add_argument('--sport',action='store_true');p.add_argument('--cases',nargs='+');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);result=[]
    for case in a.cases or ('lost-reply','extra-only','late-reply','unselected','factory-during-retry','stop-during-retry','persistent-loss','uncertain-cleanup'):
        r=run(a,case);result.append(r);(a.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(case,'passed',flush=True)
