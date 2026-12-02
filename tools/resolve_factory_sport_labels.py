#!/usr/bin/env python3
"""Extract only sport-unit labels using the packaged, unmodified NRV decoder.
The source package and extracted resources remain private; no vehicle access.
"""
import argparse, hashlib, json, mmap, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
with a.package.open('rb') as f:
 m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
 def extract(name):
  needle=('Name='+name+';Tag=FIL;CPU=Omap;').encode();at=m.find(needle)
  assert at>=0 and m.find(needle,at+1)<0,'Expected unique resource'
  end=at+len(needle);assert m[end]==4 and m[end+7:end+9]==b'\x01\0'
  n=struct.unpack_from('<I',m,end+3)[0];assert 0<n<8000000 and end+9+n<=len(m)
  return bytes(m[end+9:end+9+n]),end+9
 data,db_offset=extract('text.db');lib,lib_offset=extract('libhmizip.so')
 package_sha=hashlib.sha256(m).hexdigest()
assert data[:4]==bytes.fromhex('decafbad')
assert hashlib.sha256(lib).hexdigest()== '061dd4261fb41fcf0169af8db619bd5bc9c00cc2991f4b2a611c2235da826709'
import io
u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
e=ELFFile(io.BytesIO(lib));t=e.get_section_by_name('.text');u.mem_map(0,0x10000);u.mem_write(t['sh_addr'],t.data())
sym=next(s for s in e.get_section_by_name('.dynsym').iter_symbols() if s.name=='nrv2d_decompress');assert sym['st_value']==0x50e8
u.mem_map(0x100000,0x100000);u.mem_map(0x300000,0x400000);u.mem_map(0x800000,0x10000)
def decode(language):
 record=struct.unpack_from('>I',data,0x20+4*language)[0];assert record and record+24<=len(data)
 offset=struct.unpack_from('>I',data,record+4)[0];method,n=struct.unpack_from('>II',data,offset)
 outlen=struct.unpack_from('<I',data,offset+8)[0]
 assert method==1 and 4<n<0x100000 and 0<outlen<0x400000 and offset+8+n<=len(data)
 u.mem_write(0x100000,data[offset+12:offset+8+n]);u.mem_write(0x800000,struct.pack('<I',outlen));u.mem_write(0x80f000,bytes(4))
 for reg,v in [(UC_ARM_REG_R0,0x100000),(UC_ARM_REG_R1,n-4),(UC_ARM_REG_R2,0x300000),(UC_ARM_REG_R3,0x800000),(UC_ARM_REG_SP,0x80f000),(UC_ARM_REG_LR,0xff00)]:u.reg_write(reg,v)
 u.emu_start(0x50e8,0xff00,count=50000000)
 actual=struct.unpack('<I',u.mem_read(0x800000,4))[0]
 assert u.reg_read(UC_ARM_REG_PC)==0xff00 and u.reg_read(UC_ARM_REG_R0)==0 and actual==outlen
 lines=bytes(u.mem_read(0x300000,actual)).decode('utf-16').splitlines()
 wanted={11792,11800,24752,24760,24768};labels={}
 for line in lines:
  parts=line.split('\t',1)
  if len(parts)==2 and parts[0].isdigit() and int(parts[0]) in wanted:labels[hex(0x20000000+int(parts[0]))]=parts[1]
 assert len(labels)==5
 return dict(language_slot=language,compressed_offset=hex(offset),decompressed_bytes=actual,labels=labels)
records=[decode(i) for i in (1,2,8)]
assert records[1]['labels']=={'0x20002e10':'hp','0x20002e18':'kW','0x200060b0':'ft lb','0x200060b8':'kgm','0x200060c0':'Nm'}
report=dict(package_sha256=package_sha,text_db_sha256=hashlib.sha256(data).hexdigest(),text_db_md5=hashlib.md5(data).hexdigest(),manifest_expected_md5='26abb207ca250fac689b2e31b2f4e959bb72dbdc',manifest_md5_matches=hashlib.md5(data).hexdigest()=='26abb207ca250fac689b2e31b2f4e959bb72dbdc',decoder_sha256=hashlib.sha256(lib).hexdigest(),database_offset=db_offset,decoder_offset=lib_offset,languages=records,wire_units={'power':{'1':'kW','2':'factory horsepower label (hp in English, PS in German)'},'torque':{'1':'Nm','2':'ft lb','3':'kgm'}},limits='Packaged j29 resource labels match traced numeric IDs. Extracted database MD5 differs from manifest: package resource is not claimed byte-identical to installed resource. Horsepower convention/calibration and live property availability are not established.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
