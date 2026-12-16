#!/usr/bin/env python3
"""Native callback slot qualification; broker/OS operations remain inert fixtures."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_power_dsi_boundary import Dsi, PIN
from verify_power_lifecycle_native import O,E,B,V,P,END,REGS

class Callbacks(Dsi):
    def hook(self,u,pc,size,unused):
        a=[u.reg_read(r) for r in REGS]
        if pc==END:u.emu_stop()
        elif pc==END+8:self.events.append({'callback':'attached','object':a[0],'attached_flag':int(u.mem_read(a[0]+0x12c,1)[0])});self.ret()
        elif pc==END+12:self.events.append({'callback':'detached','object':a[0],'attached_flag':int(u.mem_read(a[0]+0x12c,1)[0])});self.ret()
        elif pc==0x24b40:self.events.append({'boundary':'register_server_disconnect','server':self.r(a[0])});self.ret(123)
        elif pc==0x25650:self.events.append({'boundary':'watch_server_available'});self.ret()
        elif pc in (0x248dc,0x24f3c,0x25b0c,0x2523c,0x262b0,0x24ae0,0x264cc,0x269f4,0x266e8,0x25ca4,0x25590):self.ret()
        elif pc==0x252d8:self.ret(77)
        elif pc==0x25c74:self.ret(self.open_result)
        elif self.plt[0]<=pc<self.plt[1]:raise ValueError('unmodeled boundary '+hex(pc))

def run(path):
    n=Callbacks(path);cases=[]
    for changed,fd in ((False,17),(True,17),(True,0xffffffff)):
        n.reset();n.w(O,P);n.w(P,V);n.w(V+12,END+8);n.w(P+0x120,B);n.w(P+0x118,99);n.w(O+0x2c,41);n.w(E,42 if changed else 41);n.w(O+0xa8,17);n.open_result=fd
        n.call(0x3f998,O,E);callbacks=[x for x in n.events if 'callback' in x]
        assert bool(callbacks)==(fd!=0xffffffff)
        if callbacks:assert callbacks==[{'callback':'attached','object':P,'attached_flag':1}] and n.r(P+0x140)==17 and n.r(P+0x128)==123
        cases.append(dict(case='native_ipc_connection_finalize',changed_server=changed,modeled_open_result=fd,events=n.events))
    for present,retry in ((False,False),(True,False),(True,True)):
        n.reset();n.w(O,V);n.w(V+16,END+12);n.w(O+0x118,99 if present else 0);n.w(O+0x110,88);n.w(O+0x120,B)
        n.call(0x2ca28,O,int(retry));callbacks=[x for x in n.events if 'callback' in x]
        assert bool(callbacks)==present
        if callbacks:assert callbacks==[{'callback':'detached','object':O,'attached_flag':0}]
        assert n.r(O+0x118)==0 and n.r(O+0x110)==0
        assert any(x.get('boundary')=='watch_server_available' for x in n.events)==retry
        cases.append(dict(case='native_detach',server_present=present,retry=retry,events=n.events))
    return dict(schema=1,input_sha256=PIN,passed=True,cases=cases,scope='Original complete native finalize/detach functions; disclosed broker, registration, OS, trace and storage boundaries',live_registration=False,server_listener_release=False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run(a.input)
    with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps({'passed':True,'cases':len(r['cases'])}))
