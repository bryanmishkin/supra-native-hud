#!/usr/bin/env python3
"""Recheck the retained Dec 14 supervisor abort; no target or debugger connection.

The stack words are corroborating candidates, not a complete unwound backtrace.
Input binaries/core stay private. Matching first pages do not establish a full
live executable hash or explain the underlying locale-runtime failure.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM

PINS={
 'core':'11b9de5bce396a930893545b0e22295c620806732a1a8d6f9662d409a7359ccc',
 'resident':'b2b87963093f61a741ecf2ac6e4aabfc805f01bf68b9d09553d5acdb185a9eb1',
 'libc':'7d1199d75bd1187dc3e1842fa89320e9eb82d7215ccf4ce251edcf033cf46baf',
 'libstd':'57a95b3afd5df1d78e7f9fa9c96666501c540bfd04dd156a8dd14ae49d443f3c'}

def mapped(elf,address,count):
    for s in elf.iter_segments():
        if s['p_type']=='PT_LOAD' and s['p_vaddr']<=address and address+count<=s['p_vaddr']+s['p_filesz']:
            offset=address-s['p_vaddr'];return s.data()[offset:offset+count]
    raise ValueError('bytes not present in capture '+hex(address))

def symbol(elf,address):
    table=elf.get_section_by_name('.symtab') or elf.get_section_by_name('.dynsym')
    if table is None:table=next(s for s in elf.iter_segments() if s['p_type']=='PT_DYNAMIC')
    # QNX imported PLT functions may carry a nonzero address with SHN_UNDEF.
    found=[s for s in table.iter_symbols() if s['st_info']['type']=='STT_FUNC' and 0<s['st_value']<=address and s.name]
    s=max(found,key=lambda s:s['st_value'])
    return dict(name=s.name,entry=hex(s['st_value']),offset=address-s['st_value'])

def run(paths):
    streams={};elfs={}
    try:
        for name,path in paths.items():
            assert hashlib.sha256(path.read_bytes()).hexdigest()==PINS[name],name+' identity mismatch'
            streams[name]=path.open('rb');elfs[name]=ELFFile(streams[name])
        core=elfs['core'];notes=[]
        for s in core.iter_segments():
            if s['p_type']=='PT_NOTE':notes.extend(s.iter_notes())
        status=next(n['n_desc'] for n in notes if n['n_type']==8)
        regs=struct.unpack('<17I',next(n['n_desc'] for n in notes if n['n_type']==9))
        pid,tid=struct.unpack_from('<II',status);sig=struct.unpack_from('<I',status,88)[0]
        assert (pid,tid,sig)==(237623,1,6)
        assert regs[13:16]==(0xfe6cc,0x114729c,0x115556c)
        first_pages={}
        for name,base in [('resident',0x100000),('libc',0x111d000),('libstd',0x78189000)]:
            # Library mapping bases are retained GDB observations; ET_DYN offset 0.
            virtual=0x100000 if name=='resident' else 0
            a=mapped(core,base,4096);b=mapped(elfs[name],virtual,4096)
            assert a==b,name+' captured first-page mismatch'
            first_pages[name]=dict(base=hex(base),bytes=4096,sha256=hashlib.sha256(a).hexdigest())
        stack=mapped(core,regs[13],0x200)
        candidates=[]
        for name,absolute,base in [('resident',0x12f7c0,0),('libstd',0x781dd724,0x78189000),('libstd',0x781e2108,0x78189000),('libstd',0x7823bdb0,0x78189000)]:
            positions=[hex(regs[13]+i) for i in range(0,len(stack)-3,4) if struct.unpack_from('<I',stack,i)[0]==absolute]
            assert positions
            candidates.append(dict(object=name,address=hex(absolute),stack_locations=positions,**symbol(elfs[name],absolute-base)))
        instruction=next(Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(mapped(elfs['resident'],0x12f7bc,4),0x12f7bc))
        assert instruction.mnemonic=='bl' and instruction.op_str=='#0x103300'
        ios=symbol(elfs['resident'],0x103300)
        assert 'ios_base' in ios['name'] and ios['offset']==0
        return dict(schema=1,input_sha256=PINS,pid=pid,tid=tid,signal=sig,
                    registers=dict(sp=hex(regs[13]),lr=hex(regs[14]),pc=hex(regs[15])),
                    fault_location=symbol(elfs['libc'],regs[15]-0x111d000),
                    captured_first_pages=first_pages,stack_candidates=candidates,
                    native_call=dict(address='0x12f7bc',target=ios,return_address='0x12f7c0'),
                    full_backtrace=False,full_live_binary_hash=False,
                    conclusion='Supervisor abort corroborated in reaping/stream-construction path; underlying locale failure and whole-HU reboot cause remain unproved.')
    finally:
        for f in streams.values():f.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in (*PINS,'output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();result=run({name:getattr(a,name) for name in PINS})
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ('pid','signal','conclusion')},indent=2))
