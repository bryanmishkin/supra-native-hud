#!/usr/bin/env python3
"""Native exact-008 mode writes/readback/restoration in emulated storage only.

Exercises real diagnostic routing and write handler. Storage commit/completion
are explicit stand-ins, not proof of durable flash or outer UDS authorization.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_SP, UC_ARM_REG_PC
from verify_hud_ingress_boundaries_008 import Native, HASHES


def verify(blob):
    if hashlib.sha256(blob).hexdigest()!=HASHES['aux']:raise ValueError('Wrong exact-008 auxiliary image')
    n=Native();n.load(0x1000000,blob)
    for address,size in ((0,0x40000),(0x1a00000,0x100000),(0xb0600000,0x100000)):n.u.mem_map(address,size)
    n.u.reg_write(UC_ARM_REG_R0,0x1000184);n.u.reg_write(UC_ARM_REG_SP,0x30fe000)
    n.u.emu_start(0x100045d,0x1000942,count=10000000)
    assert n.u.reg_read(UC_ARM_REG_PC)==0x1000942
    assert bytes(n.u.mem_read(0x1dcc4,8))==bytes.fromhex('2e0023fe03000000')
    config=0xb063a7a6;status=[0];commits=[];writes=[]
    def commit():
        assert n.u.reg_read(UC_ARM_REG_R0)==0x1b and n.u.reg_read(UC_ARM_REG_R1)==0
        commits.append(n.u.mem_read(config,1)[0]);n.u.reg_write(UC_ARM_REG_R0,0)
    def completion():
        assert n.u.reg_read(UC_ARM_REG_R0)==0x1b
        n.u.mem_write(n.u.reg_read(UC_ARM_REG_R1),bytes(status));n.u.reg_write(UC_ARM_REG_R0,0)
    n.hooks={0x103f9a4:commit,0x103f684:completion}
    n.u.hook_add(UC_HOOK_MEM_WRITE,lambda uc,access,address,size,value,user:writes.append({'address':hex(address),'size':size,'value':value}),begin=0xb0600000,end=0xb06fffff)
    def context(state,length):
        raw=bytearray(32);struct.pack_into('<I',raw,8,state);struct.pack_into('<H',raw,0x10,0xfe23)
        struct.pack_into('<I',raw,0x14,0x3003000);struct.pack_into('<HH',raw,0x18,length,1)
        n.u.mem_write(0x3002000,bytes(raw))
    def write(value,length=1):
        context(3,length);n.u.mem_write(0x3003000,bytes([value]));return n.call(0x10f5150,0x3002000)
    def read():
        context(1,0);assert n.call(0x10f4fe0,0x3002000)==0
        return n.u.mem_read(0x3003000,1)[0]
    cases=[];baseline=0xbf
    n.u.mem_write(config,bytes([baseline]))
    for value in range(256):
        before=len(commits);assert write(value)==0;assert read()==value
        predicate=n.call(0x105e0e8);assert predicate==int(0xc2<=value<=0xfe)
        assert write(baseline)==0 and read()==baseline
        assert commits[before:]==[value,baseline]
        cases.append({'written':value,'readback':value,'debug_predicate':predicate,'restored':baseline})
    for length in (0,2,255):
        before=len(commits);assert write(0xc2,length)==1
        assert len(commits)==before and n.u.mem_read(config,1)==bytes([baseline])
    # Pending completion commits once; resuming completes without another write.
    status[0]=2;before=len(commits);assert write(0xc2)==10
    assert write(0xc2)==10 and commits[before:]==[0xc2]
    status[0]=0;assert write(0xc2)==0 and commits[before:]==[0xc2]
    assert write(baseline)==0 and read()==baseline
    failures=[]
    for state in (1,3):
        status[0]=state;before=len(commits);assert write(0xc2)==1
        # A failed completion does not undo the native memory write.
        assert n.u.mem_read(config,1)==b'\xc2' and commits[before:]==[0xc2]
        status[0]=0;assert write(baseline)==0 and read()==baseline
        failures.append({'status':state,'returned_failure_after_memory_write':True,'explicit_restore_passed':True})
    # Native boot-side flag consumer and native lifecycle mode translation.
    translations=[]
    for request in (4,15):
        assert n.call(0x1053e74,request,0x3004000)==0
        translations.append({'request':request,'translated_mode':n.word(0x3004000)})
    assert translations==[{'request':4,'translated_mode':1},{'request':15,'translated_mode':2}]
    for magic,flag in ((0xa5a5a5a5,1),(0x5a5a5a5a,0)):
        n.u.mem_write(0x3004000,struct.pack('<I',magic));n.call(0x1001b60,5,0x3004000)
        assert n.call(0x1001580)==flag
    assert all(w['address']==hex(config) and w['size']==1 for w in writes)
    return {'passed':True,'aux_sha256':HASHES['aux'],'write_restore_cases':cases,'invalid_lengths_rejected':3,
            'pending_completion_commits_once':True,'failure_cases':failures,'lifecycle_translations':translations,
            'boot_magic_flag_set_and_clear':True,'storage_region_writes':writes,'commit_requests':len(commits),
            'synthetic_restoration_byte':hex(baseline),'image_rendering_proved':False,
            'intercepts':['103f9a4 storage commit request','103f684 storage completion status'],
            'limits':'Offline native dispatcher/handler/getter and emulated storage. Bootstrap native tables. Synthetic service context and storage status, no outer UDS authorization, actual nonvolatile commit, cold boot, transport, GPU or vehicle effects proved. Restoration is emulated readback only; not a car rollback guarantee. Failure after storage write requires explicit restoration. No sender or live write is authorized by this result.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--aux',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    report=verify(a.aux.read_bytes());a.output.write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: 256 native writes/readbacks/restores; invalid lengths, pending and failed completion; native boot flag and mode translation. Emulator only.')
if __name__=='__main__':main()
