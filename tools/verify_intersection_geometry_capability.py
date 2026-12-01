#!/usr/bin/env python3
"""Execute the captured high-intersection capability decoder and list limits offline."""
import argparse
import json
import struct
from pathlib import Path
from verify_pip_binding_records import *


def verify(controller, packet):
    if struct.unpack_from('>HH', packet) != (0xb006, 1):
        raise ValueError('Expected B006 create response')
    entries=[]; pos=24
    while pos<len(packet):
        n,tag=struct.unpack_from('>II',packet,pos);pos+=8
        raw=packet[pos:pos+n];pos+=n
        if len(raw)!=n:raise ValueError('Truncated configuration')
        entries.append((tag,raw))
    raw=next(r for t,r in entries if t==19)
    cpu=cpu_for(controller,CTL)
    obj,stream,manager,wrapper=BASE+0x1000,BASE+0x2000,BASE+0x3000,BASE+0x4000
    cursor=[0]
    def read(uc,address,size,user):
        if address!=0x12a04c:return
        st,dst,n=[uc.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
        assert st==stream and cursor[0]+n<=len(raw)
        uc.mem_write(dst,raw[cursor[0]:cursor[0]+n]);cursor[0]+=n
        uc.reg_write(UC_ARM_REG_R0,n);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
    cpu.hook_add(UC_HOOK_CODE,read)
    def call(address,r0,r1):
        cpu.reg_write(UC_ARM_REG_R0,r0);cpu.reg_write(UC_ARM_REG_R1,r1)
        cpu.reg_write(UC_ARM_REG_LR,BASE);cpu.emu_start(address,BASE,count=10000)
        assert cpu.reg_read(UC_ARM_REG_PC)==BASE
        return cpu.reg_read(UC_ARM_REG_R0)
    call(0xbc8c78,stream,obj);assert cursor[0]==24
    call(0xa24ca4,manager,obj);word(cpu,wrapper+4,manager)
    limits=[]
    for label,fn in [('active_route_links',0xaad888),('all_intersection_links',0xaad8a0),('passing_links',0xaad8b8)]:
        for requested in (0,1,64,65535):
            result=call(fn,wrapper,requested)
            assert result==0
            limits.append(dict(field=label,requested=requested,permitted=result))
    gate=call(0xaada34,wrapper,31)
    assert gate==1
    return dict(controller_sha256=CTL,type31_sender_gate=gate,configuration=raw.hex(),
        picture_supported=cpu.mem_read(manager+0x1b2,1)[0],
        metadata_supported=cpu.mem_read(manager+0x1b3,1)[0],
        allocated_model_types=[r[1] for t,r in entries if t<32 and len(r)>=10],
        model31_advertised=any(t<32 and len(r)>=10 and r[1]==31 for t,r in entries),
        native_list_limit_cases=limits,
        boundary='Actual decoder, configuration setter and three list-limit functions; only stream input intercepted.',
        limitation='Advertised contract and native sender limits only. No external receiver admission or graphics tested.')

def receiver_predicate(image):
    from verify_hud_asset_package_008 import Native, SHA
    code=image.read_bytes()
    if hashlib.sha256(code).hexdigest()!=SHA:raise ValueError('Requires exact008 receiver')
    n=Native(code)
    assert n.word(0x619cc0+0x3c)==0x2bb161
    inputs=list(range(256))+[256,65535,0xffffffff]
    accepted=[t for t in inputs if n.call(0x2bb161,0,t)[0]]
    assert 31 not in accepted and not n.intercepts
    return dict(sha256=SHA,predicate='0x2bb160',cases=len(inputs),accepted=accepted,
        type31_accepted=False,intercepts=dict(n.intercepts),
        scope='Native application model predicate; no packet parsing or rendering')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('controller',type=Path);p.add_argument('response',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--receiver',type=Path,required=True)
    a=p.parse_args();r=verify(a.controller,a.response.read_bytes())
    r['receiver_model_predicate']=receiver_predicate(a.receiver)
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
