#!/usr/bin/env python3
"""Native CDSI subscription/IPC extraction, with inert OS and allocation fixtures.
No attach, broker publication, target I/O or actual power request is performed.
"""
import argparse
import json
import struct
from pathlib import Path
from verify_power_lifecycle_native import Lab, O, E, S, B, V, END, REGS
from unicorn.arm_const import UC_ARM_REG_SP

PIN='adec5e17c4f4f4826de2eeee2aa2f3c5bf27de7e8edc3e107b79fa2ca6a88c10'
class Dsi(Lab):
    def __init__(self,path):super().__init__(path,PIN)
    def hook(self,u,pc,size,unused):
        a=[u.reg_read(r) for r in REGS];sp=u.reg_read(UC_ARM_REG_SP)
        if pc==END:u.emu_stop()
        elif pc==END+4:self.ret(0)
        elif pc in (0x25ca4,0x26040,0x25290,0x25368,0x26ac0):self.ret()
        elif pc==0x250f8:
            self.events.append({'stream_constructor_boundary':True,'request_type':self.r(sp),'command':self.r(sp+4),'attribute':self.r(sp+8),'sequence_argument':self.r(sp+20)})
            self.ret(a[0])
        elif pc==0x2544c:
            self.events.append({'send_boundary':True,'outer_argument':a[1]});self.ret(1)
        elif pc==0x25284:self.ret(O+0x9000)
        elif pc==0x253b0:
            for offset in (4,8,12,16):self.w(a[0]+offset,0)
            self.ret()
        elif pc==0x26808:
            self.u.mem_write(a[1],self.message[:40]);self.w(O+0x80,len(self.message));self.ret(17)
        elif pc==0x249b4:
            assert a[3]+a[2]<=len(self.message),'bounded original message read'
            self.u.mem_write(a[1],self.message[a[3]:a[3]+a[2]]);self.ret(a[2])
        elif pc==0x25998:self.ret(0) # trace-name lookup only, NOT service admission
        elif pc==0x25fa4:
            assert a[1]<=64;self.w(a[0]+4,a[1]);self.w(a[0]+16,B);self.ret(1)
        elif self.plt[0]<=pc<self.plt[1]:raise ValueError('unmodeled native boundary '+hex(pc))

def run(path):
    n=Dsi(path);cases=[]
    for entry,typ in ((0x2bd5c,0x101),(0x2bc90,0x102)):
        n.reset();n.w(V+8,END+4);n.call(entry,O,0xc0000000)
        assert n.events==[{'stream_constructor_boundary':True,'request_type':typ,'command':7,'attribute':0xc0000000,'sequence_argument':0},{'send_boundary':True,'outer_argument':0xffffffff}]
        cases.append({'case':'native_subscribe' if typ==0x101 else 'native_unsubscribe','events':n.events})
    for mode in (0,2,3,6,7,8,9,14,34,38,0xffffffff):
        n.reset()
        # Disclosed synthetic complete IPC message, same common envelope as the
        # generated MoCCA reader: 40-byte DSI header + 16-byte event + payload.
        n.message=struct.pack('<10I',0,4,11,12,13,14,7,0,20,0)+struct.pack('<5I',0,0x202,0xc0000000,91,mode)
        assert n.call(0x3b29c,O,0xffffffff)==17
        actual=[n.r(O+x) for x in (4,8,12,0x44,0x48,0x4c,0x50)]
        assert actual==[4,4,0,0x202,0xc0000000,91,0],actual
        assert n.r(n.r(O+16))==mode
        cases.append({'case':'native_ipc_payload_extraction','mode':mode,'capacity':4,'length':4,'cursor':0,'result':0x202,'attribute':0xc0000000,'sequence':91,'error':0})
    return {'schema':1,'native_input_sha256':PIN,'passed':True,'cases':cases,
       'result':'CDSI native notification command and IPC payload extraction are compatible with the examined lifecycle attribute envelope at these boundaries.',
       'fixtures':['client/object storage and virtual service name','stream constructor/send/destructor boundaries','OS IPC receive/read with complete synthetic bytes','buffer reset allocation','console and trace-only name lookup'],
       'limits':'This harness does not execute the factory stub (covered separately by verify_power_lifecycle_native.py). No servicebroker attachment, notification ownership, disconnect delivery, target timing or real state transition is established.'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run(a.input)
    with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps({'passed':True,'cases':len(r['cases']),'live_service':False}))
