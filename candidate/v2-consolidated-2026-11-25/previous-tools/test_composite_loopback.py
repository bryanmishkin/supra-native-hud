#!/usr/bin/env python3
"""Real candidate host executables + loopback TCP; receiver and RPM are simulated.
No vehicle addresses, QNX execution, actual capture, optical or timing guarantees.
"""
import argparse, json, os, signal, socket, struct, subprocess, threading, time, tempfile
from pathlib import Path
from ric_resource import decode_resource_body
from ric_rle32 import decode_bgra,swap_red_blue,encode_bgra
from ric_road_list import decode
from road_list_expansion_trial import profile_commands

def exact(sock,n):
    out=bytearray()
    while len(out)<n:
        b=sock.recv(n-len(out))
        if not b:raise EOFError()
        out+=b
    return bytes(out)

class Server:
    def __init__(self,profile,width,mode,trigger):
        self.setup,self.cleanup=profile_commands(profile,'wide_tail_64');self.width=width;self.mode=mode;self.trigger=trigger
        self.resources={};self.active=set();self.graph_step=0;self.clean_step=0;self.requests=[];self.images=[];self.frames=[];self.errors=[];self.sockets=[];self.threads=[];self.done=False;self.rpm_count=0;self.first_update=False;self.last_empty=None;self.blank_ms=[];self.revoked_at=None;self.lost=False;self.vanished=False;self.missing_check_at=None
        if mode=='busy':self.resources[0x01000008]=b'FOREIGN'
    def start(self):
        for port,fn in ((30502,self.ric),(6801,self.rpm)):
            s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',port));s.listen();s.settimeout(.05);self.sockets.append(s)
            t=threading.Thread(target=self.listen,args=(s,fn),daemon=True);self.threads.append(t);t.start()
    def listen(self,s,fn):
        while not self.done:
            try:c,_=s.accept()
            except socket.timeout:continue
            except OSError:break
            try:
                with c:
                    c.settimeout(2);c.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1);fn(c)
            except (EOFError,OSError):pass
            except Exception as e:self.errors.append(repr(e))
    def ric(self,c):
        while not self.done:
            h=exact(c,16);svc,m,n,cl,seq,pv,iv,k,rc=struct.unpack('>HHIHHBBBB',h);assert (svc,cl,pv,iv,k,rc)==(0xb006,0x5348,1,1,0,0);assert 8<=n<=65544
            b=exact(c,n-8);assert int.from_bytes(b[:4],'big')==200;self.requests.append((m,b));assert m not in (1,7)
            idx=len(self.requests);payload=b'';rid=int.from_bytes(b[4:8],'big')
            if self.mode=='slow' and idx>18:time.sleep(.035)
            if m==2:
                if self.mode=='slow-presence' and idx==3:time.sleep(.330)
                payload=bytes([rid in self.resources]);assert rid in (0x01000008,0x01000009)
                if self.mode=='retained-missing' and self.vanished and rid==0x01000009 and not payload[0]:self.missing_check_at=idx
            elif m==3:
                d=decode_resource_body(b);assert rid not in self.resources;assert rid in (0x01000008,0x01000009);w=150 if rid==0x01000008 else self.width;assert d['bitmap']['outer_identity_matches'] and d['bitmap']['resolution_pair']==[w,36]
                raw=swap_red_blue(decode_bgra(b[30:],w*36));assert b[30:]==encode_bgra(swap_red_blue(raw));self.resources[rid]=raw;self.images.append((rid,raw))
                if self.mode=='lost-upload' and len(self.images)==3:self.lost=True;return
            elif m==8:
                assert rid not in self.active and rid in self.resources;assert self.clean_step==0 and self.graph_step==0
                del self.resources[rid]
                if self.mode=='lost-remove' and not self.lost:self.lost=True;return
            else:
                # Compare every model/state command to the exact recorded profile.
                if self.graph_step and self.clean_step==0 and (m,b)==self.cleanup[0]:
                    # Abort during partial setup, then accepted cleanup sequence.
                    self.clean_step=1;self.graph_step=0
                elif self.clean_step or (m,b)==self.cleanup[0]:
                    assert (m,b)==self.cleanup[self.clean_step],('cleanup order',self.clean_step,m)
                    self.clean_step+=1
                    if self.clean_step==len(self.cleanup):
                        self.clean_step=0;self.graph_step=0;self.active.clear();self.last_empty=time.monotonic()
                        if self.mode=='retained-missing' and len(self.frames)==1 and not self.vanished:
                            self.resources.pop(0x01000009);self.vanished=True
                else:
                    if self.graph_step==len(self.setup):self.graph_step=0
                    assert (m,b)==self.setup[self.graph_step],('setup order',self.graph_step,m)
                    if m==14:
                        ids=[i for e in decode(b)['entries']for i in e['resources']];assert ids==[0x01000008,0x01000009] and set(ids)<=set(self.resources);self.active=set(ids)
                    self.graph_step+=1
                    if self.graph_step==len(self.setup):
                        self.frames.append(tuple(self.resources[x] for x in (0x01000008,0x01000009)))
                        if self.last_empty is not None:self.blank_ms.append((time.monotonic()-self.last_empty)*1000);self.last_empty=None
            if self.mode in ('foreign','monitor-loss') and len(self.images)==3 and self.revoked_at is None:
                self.trigger.touch();self.revoked_at=idx
            if self.mode=='lost-graph' and len(self.frames)==2 and self.graph_step==len(self.setup):self.lost=True;return
            reply=struct.pack('>HHIHHBBBB',svc,m,len(payload)+8,cl,seq,1,1,128,0)+payload
            if self.mode=='bad-reply' and len(self.images)==3 and not self.lost:self.lost=True;reply=reply[:10]+struct.pack('>H',seq+1)+reply[12:]
            c.sendall(reply)
    def rpm(self,c):
        assert exact(c,10)==bytes.fromhex('000000040001f412010c');self.rpm_count+=1
        if self.mode=='stale-rpm' and self.rpm_count>3:time.sleep(.25);return
        rpm=900+(self.rpm_count%10)*100
        c.sendall(bytes.fromhex('00000006000112f4410c')+struct.pack('>H',rpm*4))
    def close(self):
        self.done=True
        for s in self.sockets:s.close()
        for t in self.threads:t.join(3)

def main():
    p=argparse.ArgumentParser();p.add_argument('build',type=Path);p.add_argument('profile',type=Path);p.add_argument('out',type=Path);p.add_argument('--retain-unchanged',action='store_true');p.add_argument('--width',type=int,choices=(64,68));p.add_argument('--case');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    prof=a.profile.read_bytes();rows=[]
    # Same renderer source, actual wire encoder and socket path on both widths.
    for width in ((a.width,) if a.width else (64,68)):
        for mode in ('demo','extent','rpm','busy','lost-upload','lost-remove','lost-graph','bad-reply','foreign','monitor-loss','stale-rpm','slow','slow-presence','cancel','yield')+(('retained-missing',) if a.retain_unchanged else ()):
            if a.case and mode!=a.case:continue
            with tempfile.TemporaryDirectory() as d:
                t=Path(d);sv=Server(prof,width,mode,t/'trigger');sv.start();env=os.environ.copy();env['SUPRA_TEST_MONITOR_LOSS' if mode=='monitor-loss' else 'SUPRA_TEST_FACTORY_TRIGGER']=str(t/'trigger')
                try:
                    demo=mode not in ('rpm','stale-rpm');secs='3' if mode=='demo' else '1'
                    cmd=[str((a.build/f'composite-{width}').resolve()),'--parked-composite-extent' if mode=='extent' else '--parked-composite-demo' if demo else '--parked-composite-rpm',str(a.profile.resolve()),'127.0.0.1','127.0.0.1','127.0.0.1','test-only',secs,str(t/'journal')]
                    if a.retain_unchanged:cmd.append('--retain-unchanged')
                    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
                    if mode in ('cancel','yield'):
                        end=time.monotonic()+2
                        while not sv.frames and time.monotonic()<end and proc.poll() is None:time.sleep(.005)
                        assert sv.frames
                        if mode=='cancel':proc.send_signal(signal.SIGTERM)
                        else:
                            with socket.socket(socket.AF_UNIX) as s:s.settimeout(4);s.connect(str(t/'journal')+'.handoff');s.sendall(b'YIELD1\n');assert exact(s,6)==b'CLEAN\n'
                    stdout,stderr=proc.communicate(timeout=8);report=json.loads(stdout)
                    assert not sv.errors,(mode,sv.errors,stderr,report)
                    assert report['retention_candidate']==a.retain_unchanged
                    assert report['shared_instance_preserved'] and not report['uninterrupted_visibility_proven']
                    if mode in ('demo','extent','rpm','cancel','yield','stale-rpm','slow','slow-presence'):
                        assert report['cleanup_verified'] and not sv.resources and not sv.active,(mode,report,sv.resources.keys(),stderr)
                        if mode=='demo':
                            assert report['uploaded_tiles']==len(sv.images)
                            assert report['retained_tiles']==(report['frames']-1 if a.retain_unchanged else 0)
                            assert len(sv.images)==(report['frames']+1 if a.retain_unchanged else 2*report['frames'])
                            assert proc.returncode==0 and report['frames']>=5 and report['lamp_changes']>=3,(mode,report)
                            # Save real received bitmap output for independent decoder tests.
                            for i,(primary,tail) in enumerate(sv.frames[:8]):
                                (a.out/f'{width}-{i:02d}-primary.bgra').write_bytes(primary);(a.out/f'{width}-{i:02d}-tail.bgra').write_bytes(tail)
                        if mode=='extent':
                            assert proc.returncode==0 and report['frames']==1
                            tail=sv.frames[0][1];assert all(tail[(y*width+x)*4:(y*width+x)*4+4]==bytes([0,255,0,255]) for y in range(36) for x in range(width-4,width))
                        if mode=='rpm':assert proc.returncode==0 and report['frames']>=2 and sv.rpm_count>=2
                        if mode=='cancel':assert report['reason']=='signal'
                        if mode=='yield':assert report['reason']=='factory_navigation_request'
                        if mode=='slow':assert proc.returncode==2 and report['reason']=='RPM stale'
                        if mode=='slow-presence':assert proc.returncode==2 and report['reason']=='RPM stale' and not sv.images and not sv.frames,(report,len(sv.images))
                        if mode=='stale-rpm':assert proc.returncode==2 and report['reason'].startswith('rpm_transport:')
                    elif mode=='busy':assert proc.returncode==2 and not sv.images and sv.resources=={0x01000008:b'FOREIGN'} and all(m==2 for m,_ in sv.requests)
                    else:
                        assert proc.returncode==2 and not report['cleanup_verified'],(mode,report)
                        if mode=='retained-missing':assert report['reason']=='retained resource absent' and sv.missing_check_at==len(sv.requests) and len(sv.frames)==1
                        if sv.revoked_at is not None:assert len(sv.requests)==sv.revoked_at,(mode,sv.revoked_at,len(sv.requests))
                    journal=(t/'journal').read_text() if (t/'journal').exists() else ''
                    if mode=='demo':
                        records=[json.loads(x) for x in journal.splitlines() if 'composite_frame' in x]
                        transitions=[r for prev,r in zip(records,records[1:]) if prev['lamp']!=r['lamp'] and r['rpm']==6500]
                        gaps=[b['ack_ms']-a['ack_ms'] for a,b in zip(transitions,transitions[1:])]
                        assert len(gaps)>=4 and all(190<=g<=310 for g in gaps),gaps
                        report['modeled_flash_half_period_ms']=gaps
                    (a.out/f'{width}-{mode}.jsonl').write_text(journal)
                    row=dict(width=width,case=mode,exit_code=proc.returncode,requests=len(sv.requests),receiver_frames=len(sv.frames),max_modeled_blank_ms=round(max(sv.blank_ms,default=0),3),remaining_resource_ids=[hex(k)for k in sv.resources],rpm_requests=sv.rpm_count,**report)
                    rows.append(row);print('PASS',width,mode,'frames',report['frames'],'cleanup',report['cleanup_verified'],flush=True)
                finally:sv.close()
    (a.out/'summary.json').write_text(json.dumps({'scope':'Actual C++ host socket worker; loopback mock receiver and RPM; stub pcap only with explicit loopback/test-only admission. No QNX build, optical/vehicle results or safety certification.','cases':rows},indent=2)+'\n')
if __name__=='__main__':main()
