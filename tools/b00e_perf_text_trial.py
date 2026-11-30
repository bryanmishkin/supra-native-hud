#!/usr/bin/env python3
"""Bounded performance-text test in the factory HUD list; offline by default.

No instance creation, coding, firmware, installation or V1 writes. Requires a
fresh complete factory table and its two selection models for exact restoration.
"""
import argparse, hashlib, json, signal, socket, struct, time
from pathlib import Path
from b00e_entertainment import decode, encode
from b00e_bitmap_trial import focus, CONFIG_SHA
from ric_live_trial import TcpExchange

HANDLE=100
ABSENT=0xffffffff

def text_body(rid, text):
    if type(rid) is not int or not 0x03000000 <= rid < 0x03000064:
        raise ValueError('Outside advertised text pool')
    if not isinstance(text,str) or not 1 <= len(text) <= 32 or any(ord(c)<32 or ord(c)>126 for c in text):
        raise ValueError('Expected short printable test text')
    raw=b'\xfe\xff'+text.encode('utf-16-be')+b'\0\0'
    payload=struct.pack('>IBBBI',rid,3,0,3,len(raw))+raw
    return struct.pack('>IIBII',HANDLE,rid,3,len(payload),4)+payload

def selection(body, mid, typ, tag, size):
    if len(body)!=17+size or struct.unpack('>IIBII',body[:17])!=(HANDLE,mid,typ,size,tag):
        raise ValueError('Wrong selection model envelope')
    if body[17:22]!=struct.pack('>IB',mid,typ):raise ValueError('Selection identity mismatch')
    return body

def snapshots(table, control70, control71):
    m=decode(table)
    if (m['handle'],m['model_id'],m['model_type'])!=(HANDLE,0x66,0x16) or encode(**m)!=table:
        raise ValueError('Expected exact factory Entertainment table')
    if len(m['rows'])<8 or any(len(row)!=5 for row in m['rows']):
        raise ValueError('Requires at least eight captured five-column rows')
    if m['metadata'] != [0,0,len(m['rows']),5,len(m['rows']),5]:
        raise ValueError('Unverified table window metadata')
    selection(control70,0x70,0x2c,2,8);selection(control71,0x71,0x13,1,7)
    return m

def display_selection():
    # Exact factory sequence verified in the full 008 emulator: visible row 6.
    out=[]
    for mid,typ,tag,tail in [(0x70,0x2c,2,b'\0\0\6'),(0x71,0x13,1,b'\0\6')]:
        payload=struct.pack('>IB',mid,typ)+tail
        out.append(struct.pack('>IIBII',HANDLE,mid,typ,len(payload),tag)+payload)
    return out

def references(m):
    return {m['header_reference'],*m['trailing_references'],*(c[0] for row in m['rows'] for c in row)}

def candidate(m, ids):
    if len(ids)!=6 or len(set(ids))!=6 or references(m).intersection(ids):
        raise ValueError('Need six distinct unreferenced resources')
    n=decode(encode(**m))
    for i,row in enumerate(n['rows']):
        row[1][0]=ids[(i%3)*2]
        row[2][0]=ids[(i%3)*2+1]
        row[3][0]=ids[(i%3)*2+1]
    return encode(**n)

class Trial:
    def __init__(self,exchange,table,control70,control71,record,observe):
        self.model=snapshots(table,control70,control71)
        self.originals=[(11,table),(9,control70),(9,control71)]
        self.exchange,self.record,self.observe=exchange,record,observe
        self.seq=0;self.attempted=[];self.graph=False;self.cleaning=False
        self.result=dict(status='prepared',synthetic_rpm=True,live_boost=False,
            journal=[],cleanup=[],visual_pass=False,ids=[],protocol_cleanup_ok=False,
            restoration_sha256=[hashlib.sha256(b).hexdigest() for _,b in self.originals])
    def req(self,method,body):
        if method not in (2,3,4,8,9,11) or body[:4]!=struct.pack('>I',HANDLE):raise ValueError('Forbidden command')
        self.seq+=1
        row=dict(sequence=self.seq,method=method,body_sha256=hashlib.sha256(body).hexdigest(),outcome='uncertain')
        self.result['journal'].append(row);self.record(self.result)
        p=struct.pack('>HHIHHBBBB',0xb00e,method,len(body)+8,0x5349,self.seq,1,1,0,0)+body
        reply=self.exchange(p,2.0)
        if len(reply)<16 or struct.unpack('>HHIHHBBBB',reply[:16])!=(0xb00e,method,len(reply)-8,0x5349,self.seq,1,1,128,0):
            raise ValueError('Uncorrelated or unsuccessful reply')
        answer=reply[16:]
        if (method==2 and answer not in (b'\0',b'\1')) or (method!=2 and answer):raise ValueError('Unexpected reply body')
        row['outcome']='acknowledged';self.record(self.result);return answer
    def present(self,rid):return self.req(2,struct.pack('>II',HANDLE,rid)+b'\3')==b'\1'
    def commit(self):self.req(4,struct.pack('>I',HANDLE))
    def clean_step(self,label,method,body):
        row=dict(step=label,ok=False);self.result['cleanup'].append(row)
        try:self.req(method,body);row['ok']=True
        except Exception as e:row['error']=str(e)
        self.record(self.result);return row['ok']
    def run(self):
        ids=[]
        try:
            excluded=references(self.model)
            for rid in range(0x03000063,0x02ffffff,-1):
                if rid not in excluded and not self.present(rid):ids.append(rid)
                if len(ids)==6:break
            if len(ids)!=6:raise ValueError('Fewer than six free unreferenced text slots; no writes')
            self.result['ids']=ids
            model=candidate(self.model,ids)
            self.result['candidate_sha256']=hashlib.sha256(model).hexdigest()
            # Recheck immediately before every allocation; record intent before send.
            for rid,text in zip(ids,('RPM','4250','BOOST','-- PSI','TEST','PARKED')):
                if self.present(rid):raise ValueError('Resource became busy')
                self.attempted.append(rid);self.record(self.result)
                self.req(3,text_body(rid,text))
                if not self.present(rid):raise ValueError('Text absent after upload')
            self.graph=True
            self.req(11,model)
            for body in display_selection():self.req(9,body)
            self.req(9,focus(0x66));self.commit()
            self.result['status']='phase_a';self.record(self.result);self.observe(self,'a')
            self.req(3,text_body(ids[1],'6200'));self.req(9,focus(0x66));self.commit()
            self.result['status']='phase_b';self.record(self.result);self.observe(self,'b')
            self.result['status']='window_finished'
        except (Exception,KeyboardInterrupt) as e:
            self.result['status']='failed_or_interrupted';self.result['error']=str(e) or type(e).__name__
        finally:
            self.cleaning=True;detached=True
            if self.graph:
                steps=[('withdraw focus',9,focus(ABSENT)),('commit withdrawal',4,struct.pack('>I',HANDLE))]
                steps += [('restore model '+hex(int.from_bytes(b[4:8],'big')),m,b) for m,b in self.originals]
                steps += [('commit exact restoration',4,struct.pack('>I',HANDLE))]
                for label,m,b in steps:detached=self.clean_step(label,m,b) and detached
            if detached:
                for rid in self.attempted:
                    removed=self.clean_step('remove owned text '+hex(rid),8,struct.pack('>II',HANDLE,rid))
                    row=dict(step='verify absent '+hex(rid),ok=False);self.result['cleanup'].append(row)
                    try:row['ok']=removed and not self.present(rid)
                    except Exception as e:row['error']=str(e)
                    self.record(self.result)
            elif self.attempted:self.result['retained_resources_due_to_uncertain_detachment']=list(self.attempted)
            self.result['protocol_cleanup_ok']=bool(self.attempted and self.result['cleanup'] and all(x['ok'] for x in self.result['cleanup']))
            self.record(self.result)
        return self.result

def admission(a):
    if not 0<=time.time()-a['verified_at_unix']<=120:raise ValueError('Admission must be current (120 seconds)')
    required=('parked','v1_paused_cleanly','v1_hashes_match','factory_overlays_closed','focus_is_absent',
              'same_session_snapshot','exclusive_operator_window','manual_recovery_verified','receiver_008_verified',
              'hud_menu_enabled','selection_models_captured_and_acknowledged')
    if any(a.get(k) is not True for k in required):raise ValueError('Missing verified admission condition')
    if hashlib.sha256(bytes.fromhex(a['configuration_body_hex'])).hexdigest()!=CONFIG_SHA:raise ValueError('Unknown configuration')
    bodies=[bytes.fromhex(a[k]) for k in ('restore_model_body_hex','restore_selection70_body_hex','restore_selection71_body_hex')]
    snapshots(*bodies);return bodies

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute',action='store_true');p.add_argument('--port',type=int)
    p.add_argument('--admission',type=Path);p.add_argument('--output',type=Path)
    a=p.parse_args()
    if not a.execute:
        print('Prepared: three-row native text, synthetic 4250 then 6200 RPM; boost unavailable; 4 seconds each; exact table/selection restore and owned-text removal. No connection made.');return
    if not a.port or not 1<=a.port<=65535 or not a.admission or not a.output:p.error('Port, fresh admission, and output required')
    bodies=admission(json.loads(a.admission.read_text()))
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'admission.json').write_bytes(a.admission.read_bytes())
    for name,body in zip(('table','selection70','selection71'),bodies):(a.output/('restore-'+name+'.bin')).write_bytes(body)
    def record(r):
        tmp=a.output/'result.tmp';tmp.write_text(json.dumps(r,indent=2)+'\n');tmp.replace(a.output/'result.json')
    def observe(t,phase):
        print('WATCH NOW: '+phase+' synthetic RPM '+('4250' if phase=='a' else '6200')+', BOOST -- PSI, TEST PARKED',flush=True)
        end=time.monotonic()+4
        while time.monotonic()<end:
            time.sleep(min(.5,max(0,end-time.monotonic())))
            if not t.present(t.result['ids'][1]):raise ValueError('RPM text disappeared')
    active=[]
    def cancel(*_):
        if active and active[0].cleaning:return
        raise KeyboardInterrupt('Operator cancellation')
    signal.signal(signal.SIGTERM,cancel);signal.signal(signal.SIGINT,cancel)
    with socket.create_connection(('127.0.0.1',a.port),timeout=2) as sock:
        trial=Trial(TcpExchange(sock,a.output),*bodies,record,observe);active.append(trial);r=trial.run()
    print(json.dumps(r,indent=2))
    if r['status']!='window_finished' or not r['protocol_cleanup_ok']:raise SystemExit(2)
if __name__=='__main__':main()
