#!/usr/bin/env python3
"""Read-only source evidence for the captured reference HMI's torque property.
No firmware execution, mutation, vehicle connection or physical-unit conversion.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
p=argparse.ArgumentParser();p.add_argument('hmi',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sha=hashlib.sha256(a.hmi.read_bytes()).hexdigest();assert sha=='fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935','Different reference binary'
with a.hmi.open('rb') as f:
 e=ELFFile(f)
 def read(addr,n):
  for s in e.iter_segments():
   if s['p_vaddr']<=addr and addr+n<=s['p_vaddr']+s['p_filesz']:
    f.seek(s['p_offset']+addr-s['p_vaddr']);return f.read(n)
  raise ValueError(hex(addr))
 symbols={s.name:s for s in e.get_section_by_name('.dynsym').iter_symbols()}
 name='_ZTVN11CPxyVehicle19CActualValueTorque2E';v=symbols[name];assert v['st_value']==0x39d9ee0
 table=struct.unpack('<17I',read(v['st_value'],68));assert table[8]==0x2462544
 md=Cs(CS_ARCH_ARM,CS_MODE_ARM)
 def code(addr,n):return [dict(address=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str) for i in md.disasm(read(addr,n),addr)]
 binding=code(0x2478884,16);assert binding[0]['operands']=='r0, r4, #0x4600' and binding[2]['operands']=='r2, #0xcd1' and binding[3]['operands']=='#0x21918f4'
 constructor=code(0x247b620,44);assert constructor[5]['operands']=='r1, #0x4600' and constructor[-1]['operands']=='r2, [r4, r1]'
 got=struct.unpack('<I',read(0x2490f88,4))[0]+0x2490f44+8
 offset=struct.unpack('<I',read(0x247beec,4))[0];assert got+offset==0x39f2948
 rel=e.get_section_by_name('.rel.dyn');syms=e.get_section(rel['sh_link']);matches=[r for r in rel.iter_relocations() if r['r_offset']==got+offset];assert len(matches)==1 and syms.get_symbol(matches[0]['r_info_sym']).name==name
 decoder=code(table[8],0x90);assert any(i['address']=='0x2462580' and i['operands']=='r3, #0xfff' for i in decoder)
 report=dict(reference_sha256=sha,property='Vehicle.ActualValueTorque2',function='0x0cd1',object_offset='0x4600',vtable=hex(v['st_value']),status_decoder=hex(table[8]),raw_min=0,raw_max=4095,shared_scalar_reader='0x219626c',constructor=constructor,binding=binding,decoder=decoder,units_proven=False,car_samples_verified=False,limits='Function binding and native raw acceptance range only. Big-endian scalar framing follows the shared EngineSpeed2 reader; torque scale, offset, semantics, cadence and actual availability remain unverified.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in ('constructor','binding','decoder')}))
