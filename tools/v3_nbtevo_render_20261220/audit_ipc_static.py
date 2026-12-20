#!/usr/bin/env python3
"""Reproduce the bounded native owner references; never treat them as MOST IDs."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from audit_ipc_owner import CODE_SHA, RAM_SHA


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists(): p.error('Refusing to overwrite evidence')
    code=(a.workspace/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
    ram=(a.workspace/'outputs/hud-initialized-state-2026-12-01/normal-ram.bin').read_bytes()
    assert hashlib.sha256(code).hexdigest()==CODE_SHA and hashlib.sha256(ram).hexdigest()==RAM_SHA
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
    def read(addr,n):return code[addr-0x10000:addr-0x10000+n]
    def fn(addr,end):return [(i.address,i.mnemonic,i.op_str) for i in md.disasm(read(addr,end-addr),addr)]
    functions={hex(s):fn(s,e) for s,e in (
        (0x1394a8,0x1394d0),(0x1394d0,0x1394f8),(0x13ba20,0x13ba58),
        (0x13bbd4,0x13bc8a),(0x13c19c,0x13c1f4),(0x142654,0x142694),
        (0x1426f0,0x142722),(0x13d016,0x13d0b2),(0x10e6e2,0x10e752),
        (0x13daee,0x13db00),(0x13dab2,0x13daee),(0x13dfa4,0x13dfd2))}
    assert read(0x17c86a,2)==read(0x1428fc,2)==b'\x70\x47'
    callbacks=struct.unpack_from('<3I',ram,0xd5bccc-0xc60000)
    assert callbacks==(0x13daef,0,0)
    assert (0x13dafa,'bl','#0x13dab2') in functions['0x13daee']
    assert (0x13dace,'bl','#0x138af4') in functions['0x13dab2']
    assert (0x13dab6,'movs','r0, #5') in functions['0x13dab2']
    # Aligned words and decoded direct BL candidates. Pointer arithmetic and
    # arbitrary indirect branches are not claimed exhaustively covered.
    targets=(0x1426f0,0x13bbd4,0x142654)
    callers={hex(t):[] for t in targets}
    for offset in range(0,0x480000-0x10000,2):
        hi,lo=struct.unpack_from('<HH',code,offset)
        if hi&0xf800!=0xf000 or lo&0xd000!=0xd000:continue
        sign=hi>>10&1
        delta=(sign<<24)|((1^(lo>>13&1)^sign)<<23)|((1^(lo>>11&1)^sign)<<22)|((hi&1023)<<12)|((lo&2047)<<1)
        if sign:delta-=1<<25
        target=offset+0x10000+4+delta
        if target in targets:
            instruction=next(md.disasm(code[offset:offset+4],offset+0x10000))
            assert instruction.mnemonic=='bl' and instruction.op_str==hex(target).join(('#',''))
            callers[hex(target)].append(hex(instruction.address))
    assert callers=={'0x1426f0':['0x13bc4c'],'0x13bbd4':['0x13c28e'],'0x142654':['0x14271c']}
    pointers={hex(t):[hex(i+0x10000) for i in range(0,len(code)-4,4) if struct.unpack_from('<I',code,i)[0]==t] for t in (0x48b264,0x13bc8b,0xd5cd38)}
    assert pointers=={'0x48b264':['0x139530'],'0x13bc8b':['0x48b298'],'0xd5cd38':['0x142724']}
    result={'scope':__doc__,'classification':'static evidence plus retained initialized callback values; no external admission',
        'code_sha256':CODE_SHA,'ram_sha256':RAM_SHA,'functions':functions,'direct_callers':callers,
        'aligned_pointer_references':pointers,'diagnostic_response_callbacks':[hex(x) for x in callbacks],
        'empty_l4_fallback':ram[0xd5cd38-0xc60000:0xd5cd38-0xc60000+64]==bytes(64),
        'no_op_callbacks':['0x17c86b','0x1428fd'],
        'limitation':'Not exhaustive disassembly of all drivers, diagnostic services, all indirect calls or all possible boot states.'}
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'direct_callers':callers,'diagnostic_response_callbacks':result['diagnostic_response_callbacks'],'passed':True}))


if __name__=='__main__':main()
