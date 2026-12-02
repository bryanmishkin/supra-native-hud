"""Execute native static boot-module table walk; initializer effects modeled.
Not an ELF parser, external loader or runtime-module registration proof.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--segments',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x40800000,0x100000);u.mem_map(0x40910000,0x10000);u.mem_map(0x41040000,0x10000);u.mem_map(0x40b00000,0x20000);u.mem_map(0x50000000,0x20000);segments=[]
for f in a.segments.glob('5ffc-408*.bin'):
 raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest()
 if f.name=='5ffc-40800000.bin':assert sha=='39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
 u.mem_write(int(f.stem.split('-')[1],16),raw);segments.append({'name':f.name,'sha256':sha})
def word(p):return struct.unpack('<I',u.mem_read(p,4))[0]
def string(p):return bytes(u.mem_read(p,200)).split(b'\0')[0].decode()
modules=[]
for i in range(32):
 p=word(0x408e635c+i*4)
 if not p:break
 modules.append({'descriptor':hex(p),'initializer':hex(word(p)),'dependency_resolver':hex(word(p+4)),'name':string(word(p+8)),'dependency_list':hex(word(p+12))})
init={int(x['initializer'],16)&~1:x for x in modules};resolvers={int(x['dependency_resolver'],16)&~1 for x in modules if int(x['dependency_resolver'],16)};calls=[];supports=[]
def hook(uc,addr,size,data):
 if addr in init:calls.append(init[addr]['name'])
 elif addr in resolvers:supports.append({'resolver':hex(addr),'name':string(uc.reg_read(UC_ARM_REG_R0))})
 elif addr not in (0x408a4a1c,0x408a4b2c,0x408a4d40,0x408a4d64,0x408d7a28,0x408cf0fc):return
 uc.reg_write(UC_ARM_REG_R0,0);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
u.hook_add(UC_HOOK_CODE,hook);u.reg_write(UC_ARM_REG_SP,0x5001e000);u.reg_write(UC_ARM_REG_LR,0x5001f001);u.emu_start(0x408cf14b,0x5001f000,count=1000000);assert u.reg_read(UC_ARM_REG_PC)==0x5001f000
r={'passed':True,'module_walker':'0x408cf14a','static_table':'0x408e635c','modules':modules,'initializer_calls':calls,'modeled_dependency_resolutions':supports,'segments':segments,'scope':'Actual boot table and native dependency traversal/state transitions execute. Hardware/OS module initializer callbacks, fallback dependency resolver and logging/output are observed and return modeled success. This does not execute module bodies, load files, parse ELF, register a remote service or prove runtime admission. Empty external dependency list at4104a358 is synthetic.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'modules':len(modules),'initializer_calls':calls,'dependency_callbacks':len(supports)}))
