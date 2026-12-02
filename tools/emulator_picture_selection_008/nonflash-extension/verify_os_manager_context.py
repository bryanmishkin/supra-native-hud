"""Trace the OS ResourceManager initializer's escaped callback-base pointer.

Runs real constructor prefix and allocation accounting. Task creation is not
performed; backing allocation/free support is modeled. No network operations.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x40800000,0x100000);u.mem_write(0x40800000,b);u.mem_map(0x40b00000,0x10000);u.mem_map(0x50000000,0x100000)
segments=[]
for segment in a.image.parent.glob('5ffc-408*.bin'):
 raw=segment.read_bytes();addr=int(segment.stem.split('-')[1],16);u.mem_write(addr,raw);segments.append({'name':segment.name,'sha256':hashlib.sha256(raw).hexdigest()})
def w(addr,*vals):u.mem_write(addr,struct.pack('<'+'I'*len(vals),*vals))
def word(addr):return struct.unpack('<I',u.mem_read(addr,4))[0]
SP=0x500fe000;RET=0x500ff000;base=0x40b03e00;manager=base+8;writes=[];heap=0x50080000;frees=[]
def watch(uc,access,addr,size,value,data):
 if addr<base+8 and addr+size>base:writes.append({'pc':hex(uc.reg_read(UC_ARM_REG_PC)),'address':hex(addr),'size':size,'value':hex(value)})
def hook(uc,addr,size,data):
 global heap
 if addr==0x408a5764:
  size=uc.reg_read(UC_ARM_REG_R0);ptr=heap;heap+=(size+15)&~15;uc.reg_write(UC_ARM_REG_R0,ptr);uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
 elif addr==0x408a5870:frees.append(uc.reg_read(UC_ARM_REG_R0));uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))
u.hook_add(UC_HOOK_MEM_WRITE,watch);u.hook_add(UC_HOOK_CODE,hook)
def call(entry,args=(),stop=RET):
 for r,v in zip([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3],args):u.reg_write(r,v)
 u.reg_write(UC_ARM_REG_SP,SP);u.reg_write(UC_ARM_REG_LR,RET|1);u.emu_start(entry|1,stop,count=200000);assert u.reg_read(UC_ARM_REG_PC)==stop;return u.reg_read(UC_ARM_REG_R0)
call(0x40801046,stop=0x4080105c);assert word(base+4)==0x40800df7
# The actual initializer supplies these three stack arguments: pools and base.
w(SP,0x50010000,0x50040000,base)
call(0x40800dfa,(manager,0x1234,10,0x408010ac),stop=0x40800f88)
assert word(manager+0x1c)==base and word(base+4)==0x40800df7
rows=[]
for size in [1,16,64,408*132]:
 ptr=call(0x408000b0,(manager,size));assert ptr and word(base)==size+4;assert word(ptr-4)==size+4
 call(0x408000f8,(manager,ptr));assert word(base)==0 and word(base+4)==0x40800df7
 rows.append({'requested_bytes':size,'accounted_bytes':size+4,'usage_after_free':word(base),'callback_unchanged':True})
callback_writes=[x for x in writes if int(x['address'],16)==base+4];assert len(callback_writes)==1 and callback_writes[0]['pc']=='0x4080105a'
r={'passed':True,'image_sha256':sha,'support_segments':segments,'callback_pointer':'0x40b03e04','constructor':'0x40800dfa','constructor_stopped_before_task_creation':'0x40800f88','escaped_base_field':'manager+0x1c','escaped_base_role':'heap usage counter pointer','native_accounting_cases':rows,'watched_global_writes':writes,'callback_writes':callback_writes,'scope':'Native initializer prefix, constructor prefix, allocation size checks and accounting, free accounting execute. OS task creation not executed; backing heap allocation/free modeled. Proves this escaped pointer is used for heap accounting, not a demonstrated extension callback setter. No complete alias analysis or runtime/network-loader admission claim.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':True,'cases':len(rows),'callback_write_count':len(callback_writes)}))
