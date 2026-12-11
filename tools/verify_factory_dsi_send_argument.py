#!/usr/bin/env python3
"""Offline native DSI send argument routing; no sockets or native OS calls.

Does not infer deadline units or cancellation semantics from an int parameter.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC


def verify(path):
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    # The caller pins the whole library hash. Also reject shifted exports even
    # if an input happens to share the filename.
    u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
    with path.open('rb') as f:
        elf=ELFFile(f)
        symbols={s.name:(s['st_value'],s['st_size']) for s in elf.get_section_by_name('.dynsym').iter_symbols()}
        expected={'_ZN11CDSIOStream4sendEi':(0x3c53c,880),
                  '_ZN11CDSIOStream7sendIPCEi':(0x3baa4,620),
                  '_ZN11CDSIOStream7sendTCPEi':(0x3b828,636)}
        assert all(symbols[k]==v for k,v in expected.items())
        for seg in elf.iter_segments():
            if seg['p_type']=='PT_LOAD':
                lo=seg['p_vaddr']&~4095;hi=(seg['p_vaddr']+seg['p_memsz']+4095)&~4095
                u.mem_map(lo,hi-lo);u.mem_write(seg['p_vaddr'],seg.data())
        plt=elf.get_section_by_name('.plt');plt_range=(plt['sh_addr'],plt['sh_addr']+plt['sh_size'])
    obj,stack,end=0x10000000,0x10010000,0x10020000
    u.mem_map(obj,0x21000)
    events=[]
    def word(at,v):u.mem_write(at,struct.pack('<I',v&0xffffffff))
    def ret(value):
        u.reg_write(UC_ARM_REG_R0,value);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    def hook(uc,at,size,unused):
        if at==end:uc.emu_stop()
        elif at==0x25a40:uc.reg_write(UC_ARM_REG_PC,0x3baa4)
        elif at==0x268a4:uc.reg_write(UC_ARM_REG_PC,0x3b828)
        elif at==0x24e4c:ret(1)  # socket connected fixture
        elif at==0x256b0:
            events.append(dict(boundary='dsi_ipc_writev',fourth_argument=uc.reg_read(UC_ARM_REG_R3)))
            ret(1)
        elif at==0x26b20:
            events.append(dict(boundary='CDSITCPSocket::send(iovec*,int)',iov_count=uc.reg_read(UC_ARM_REG_R2)))
            ret(1)
        elif at==0x25cc8:
            sp=uc.reg_read(UC_ARM_REG_SP)
            events.append(dict(boundary='HBChannelAccess::sendv',last_argument=struct.unpack('<I',uc.mem_read(sp+4,4))[0]))
            ret(0)
        elif plt_range[0]<=at<plt_range[1]:raise AssertionError(f'Unmodeled external call {at:#x}')
    u.hook_add(UC_HOOK_CODE,hook)
    rows=[]
    for route in ('ipc','tcp','channel'):
        for argument in (-1,0,25,100):
            events.clear();u.mem_write(obj,bytes(0x1000))
            word(obj+8,2);word(obj+0x10,obj+0x500)
            word(obj+0x64,7 if route=='ipc' else -1)
            word(obj+0x60,obj+0x600 if route=='tcp' else 0)
            u.reg_write(UC_ARM_REG_R0,obj);u.reg_write(UC_ARM_REG_R1,argument&0xffffffff)
            u.reg_write(UC_ARM_REG_SP,stack+0xf000);u.reg_write(UC_ARM_REG_LR,end)
            u.emu_start(0x3c53c,end,count=3000)
            assert u.reg_read(UC_ARM_REG_PC)==end and u.reg_read(UC_ARM_REG_R0)==0
            assert len(events)==1
            if route=='ipc':assert events[0]['fourth_argument']==0xffffffff
            if route=='channel':assert events[0]['last_argument']==argument&0xffffffff
            rows.append(dict(route=route,outer_send_argument=argument,observed=list(events)))
    return dict(passed=True,library_sha256=digest,cases_passed=len(rows),cases=rows,
                limits='Native CDSIOStream decision/packet assembly with synthetic stream fields and successful low-level writers. No OS transport, elapsed blocking measurement, deadline units, target route selection or cancellation proven. Changing outer send(-1) alone does not propagate a different argument to the tested IPC/TCP writer calls.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--library',type=Path,required=True);p.add_argument('--expected-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert hashlib.sha256(a.library.read_bytes()).hexdigest()==a.expected_sha256,'Unexpected retained library'
    result=verify(a.library);a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(passed=True,cases_passed=result['cases_passed'],library_sha256=result['library_sha256'])))
