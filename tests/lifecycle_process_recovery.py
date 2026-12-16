#!/usr/bin/env python3
"""Real worker/supervisor components; synthetic lifecycle channel, loopback HUD.
No target endpoint. Tests are process-lifecycle evidence, not electrical sleep.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import struct
import subprocess
import tempfile
import time
from v22_integration import V22Server
from rpm_resident_recovery import wait, rows

def run(a,case):
    dest=a.out/case; dest.mkdir()
    tmp=Path(tempfile.mkdtemp(prefix='life-'));root=tmp/'app';state=tmp/'state';root.mkdir(mode=0o700);(tmp/'dsi').mkdir()
    shutil.copyfile(a.profile,root/'supra-profile.bin');shutil.copy2(a.worker,root/'supra-standalone-parked-qnx')
    control=tmp/'source';control.write_text('normal\n')
    server=V22Server('gears',tmp)
    timing=case.startswith('timing-')
    if timing:
        from rpm_refresh_benchmark import Records, region, crossings_for, stats
        assert a.reference
        data=a.reference.read_bytes();reference={region(data[i*230*36*4:(i+1)*230*36*4],0,11,46,36):6200+i for i in range(470)}
        server.selections=[];server.processing_delay_ms=0;server.requests=Records(server,reference)
        (root/'shift-mode').write_text('1\n' if case=='timing-flash' else '0\n')
    server.start()
    env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
    env.update(SUPRA_TEST_DSI_DIR=str(tmp/'dsi'),SUPRA_TEST_DSI_CONTROL=str(control))
    if case=='startup-stop':env['SUPRA_TEST_BEFORE_CONTROL_US']='300000'
    stdout=(tmp/'stdout').open('wb');stderr=(tmp/'stderr').open('wb')
    proc=subprocess.Popen([str(a.resident),str(root),str(state),'test-only'],env=env,stdout=stdout,stderr=stderr)
    seq=0;events=[]
    def command(h,b=b'',path='factory.sock'):
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(6);s.connect(str(state/path));s.sendall(h+b);return s.recv(64)
    def life(kind=3,generation=1,serial=1,mode=2,result=0x202,attribute=0xc0000000,length=4,expect=b'OK\n'):
        stamp=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000
        answer=command(b'LIFETST1',struct.pack('<7I',kind,generation,serial,attribute,result,length,mode),'lifecycle.sock')
        events.append(dict(at_ms=stamp,kind=kind,generation=generation,serial=serial,mode=mode,result=result,attribute=attribute,bytes=length,response=answer.decode()))
        assert answer==expect,(events[-1],expect)
    def status():return json.loads((state/'lifecycle.json').read_text())
    def factory(role,idle=True):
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
            assert command(b'TESTREQ1',struct.pack('>I',len(p))+p)==b'OK\n'
            ack=p[:4]+struct.pack('>I',8)+p[8:14]+b'\x80\x00'
            assert command(b'TESTACK1',struct.pack('>I',len(ack))+ack)==b'OK\n'
    def drained():return status()['child']==0 and status()['cleanup']
    def all_dsi():return [r for p in (tmp/'dsi').glob('*.jsonl') for r in rows(p)]
    try:
        wait(lambda:(state/'ready').exists())
        factory(0);factory(1);time.sleep(.25);assert not list((tmp/'dsi').glob('*.jsonl'))
        life(kind=1);life()
        time.sleep(.25);assert status()['starts']==0, 'old factory lease reused'
        factory(0);factory(1)
        if case=='startup-stop':
            wait(lambda:status()['starts']==1);life(serial=2,mode=6)
        else:
            wait(lambda:server.uploads>=6)
            if case=='zero-rpm':
                control.write_text('zero-rpm\n');time.sleep(.6)
                assert status()['child'] and any(r.get('rpm')==0 for r in all_dsi())
            if case=='blocked-send':
                control.write_text('block-sport\n');wait(lambda:any(r.get('event')=='blocked_send_start' for r in all_dsi()),2)
            if case=='lost-diagnostic':
                control.write_text('drop-diagnostic\n');time.sleep(.12)
            if case=='uncertain-cleanup':server.mode='lost-remove-ack'
            if case=='provider-loss':life(kind=2)
            elif case=='invalid':life(serial=2,result=0x203)
            elif case=='unknown':life(serial=2,mode=0xffffffff)
            elif case=='truncated':life(serial=2,length=3)
            else:life(serial=2,mode=6)
        stop_at=time.monotonic()
        if case=='uncertain-cleanup':
            proc.wait(timeout=10);o=json.loads((state/'test-outcome.json').read_text())
            assert proc.returncode==2 and not o['cleanup'],o
            assert int((state/'worker.starts').read_text())==1
            return dict(case=case,passed=True,restart_blocked=True,outcome=o)
        wait(drained,6);latency=round((time.monotonic()-stop_at)*1000,3)
        assert not server.resources
        traffic=len(all_dsi());heartbeat=(state/'heartbeat').read_bytes();heartbeat_time=(state/'heartbeat').stat().st_mtime_ns
        time.sleep(.35);assert len(all_dsi())==traffic and status()['starts']==1
        assert (state/'heartbeat').read_bytes()==heartbeat and (state/'heartbeat').stat().st_mtime_ns==heartbeat_time
        # A new connection cannot inherit a cached Application mode. Old callbacks cannot wake it.
        life(kind=1,generation=2);life(generation=1,serial=100,expect=b'REJECT\n')
        life(generation=2,attribute=0xc0000001,expect=b'REJECT\n');time.sleep(.15);assert status()['starts']==1
        life(generation=2,serial=1)
        time.sleep(.25);assert status()['starts']==1
        control.write_text('normal\n')
        if case=='factory-active':
            factory(0,False);factory(1);time.sleep(.3);assert status()['starts']==1
        before=server.uploads;factory(0);factory(1)
        wait(lambda:server.uploads>=before+4,6);assert status()['starts']==2
        logs=sorted((tmp/'dsi').glob('*.jsonl'));assert len(logs)==(1 if case=='startup-stop' else 2)
        newer=max((rows(p) for p in logs),key=lambda r:r[0]['at_ms'])
        assert any(r.get('event')=='reply' and r.get('function')==0xcd0 for r in newer)
        assert newer[0]['at_ms']>=events[-1]['at_ms']
        timing_result={}
        if timing:
            time.sleep(3.5)
            snapshots=rows(state/'active.jsonl');selected=[r for r in snapshots if r.get('frame_selected')]
            pixels=[p for p in server.selections if p['at_ms']>=newer[0]['at_ms']][1:]
            # Freeze one coherent completed prefix; observer may have a next selection in flight.
            assert len(pixels)>=len(selected)>100
            replies=[r for r in all_dsi() if r.get('event')=='reply' and r.get('function')==0xcd0 and r['sample_ms']>=newer[0]['at_ms']]
            correlated=[]
            for pixel,entry in zip(pixels,selected):
                match=[r for r in replies if r['sample_ms']==entry['sample_ms'] and r['rpm']==pixel['rpm']]
                assert len(match)==1,(pixel,entry)
                assert not pixel['shift_on'] or pixel['rpm']>=6500
                correlated.append(dict(pixel,source_ms=match[0]['source_ms']))
            windows=crossings_for(correlated,newer[0]['at_ms'],correlated[-1]['at_ms'])
            assert len(windows)>=4 and all(not w['missed'] and w['first_frame_on'] for w in windows),windows
            measured=stats([w['latency_ms'] for w in windows]);assert measured['p95']<=25 and measured['max']<=50,measured
            timing_result=dict(after_wake_shift_ms=measured,pixel_matches=len(correlated),no_missed_or_initially_dark=True)
            (tmp/'wake-timing.json').write_text(json.dumps(dict(windows=windows,correlated=correlated),indent=2))
        # Duplicate or stale observation cannot perturb an awake worker.
        life(generation=2,serial=1,mode=6,expect=b'REJECT\n')
        time.sleep(.1);assert status()['starts']==2 and status()['child']
        life(generation=2,serial=2,mode=7);wait(drained,6)
        assert not server.resources and not server.errors,server.errors
        proc.send_signal(signal.SIGTERM);proc.wait(timeout=6);assert proc.returncode==0
        return dict(case=case,passed=True,starts=2,shutdown_ms=latency,traffic_stopped=True,fresh_wake=True,remaining_resources=len(server.resources),**timing_result)
    finally:
        if proc.poll() is None:proc.terminate();proc.wait(timeout=8)
        server.close();stdout.close();stderr.close()
        (tmp/'events.json').write_text(json.dumps(events,indent=2))
        shutil.copytree(tmp,dest/'evidence',ignore=shutil.ignore_patterns('*.sock','*.handoff'))
        shutil.rmtree(tmp)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for x in ('worker','resident','profile','native','out'):p.add_argument('--'+x,type=lambda s:Path(s).resolve(),required=True)
    p.add_argument('--reference',type=Path)
    p.add_argument('--cases',default='normal,zero-rpm,startup-stop,provider-loss,invalid,unknown,truncated,factory-active,blocked-send,lost-diagnostic,uncertain-cleanup')
    a=p.parse_args()
    permitted={'normal','zero-rpm','startup-stop','provider-loss','invalid','unknown','truncated','factory-active','blocked-send','lost-diagnostic','uncertain-cleanup','timing-steady','timing-flash'}
    cases=a.cases.split(',')
    if len(set(cases))!=len(cases) or not set(cases)<=permitted:p.error('unknown or repeated case; no tests run')
    if any(c.startswith('timing-') for c in cases) and not a.reference:p.error('timing cases require --reference')
    a.out.mkdir(parents=True,exist_ok=False)
    native=json.loads(a.native.read_text());assert native['passed'] and native['humode_names'][2]=='Application' and native['humode_names'][6]=='ReadyForShutdown' and native['humode_names'][7]=='SleepDelay'
    summary={'scope':'synthetic lifecycle adapter; actual host Resident/worker, modeled DSI and loopback display','native_evidence_sha256':hashlib.sha256(a.native.read_bytes()).hexdigest(),'cases':[]}
    for case in cases:
        try:r=run(a,case)
        except BaseException as ex:
            summary['cases'].append({'case':case,'passed':False,'error':repr(ex)});(a.out/'summary.json').write_text(json.dumps(summary,indent=2));raise
        summary['cases'].append(r);print(json.dumps(r),flush=True);(a.out/'summary.json').write_text(json.dumps(summary,indent=2))
