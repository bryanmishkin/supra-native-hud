"""Execute exact008 OS resource-manager command selection, not network admission.

Native prefix compares execute. Leaf resource operations are observations only;
no objects are registered and no external transport or loader is inferred.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();sha=hashlib.sha256(b).hexdigest();assert sha=='39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4'
BASE=0x40800000
# Exact branch destinations from the native dispatcher, including unknown callback.
leaves={0x408009d4:'procure',0x40800a18:'delete',0x4080098c:'register_or_reglink',0x40800a46:'procure_delete'}
rows=[]
for cmd in ['procure image','register image','reglink image','delete image','procure-delete image','load image','dlopen image','TestBmpHUD image']:
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(BASE,(len(b)+4095)&~4095);u.mem_write(BASE,b);u.mem_map(0x40b00000,0x10000);u.mem_map(0x50000000,0x20000)
 def w(addr,*v):u.mem_write(addr,struct.pack('<'+'I'*len(v),*v))
 msg=0x50001000;s=0x50002000;owner=0x50003000;out=0x50004000
 u.mem_write(s,cmd.encode()+b'\0');w(msg,0,s,0,len(cmd)+1,4,0,0,0)
 u.reg_write(UC_ARM_REG_SP,0x5001e000);u.emu_start(0x40801047,0x4080105c,count=20)
 callback=struct.unpack('<I',u.mem_read(0x40b03e04,4))[0];assert callback==0x40800df7
 hits=[]
 def hook(uc,address,size,user):
  if address in leaves:
   hits.append({'operation':leaves[address],'pc':hex(address),'args':[hex(uc.reg_read(r)) for r in [UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]]});uc.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook)
 for reg,val in [(UC_ARM_REG_R0,owner),(UC_ARM_REG_R1,msg),(UC_ARM_REG_R2,out),(UC_ARM_REG_SP,0x5001e000),(UC_ARM_REG_LR,0x5000e001)]:u.reg_write(reg,val)
 u.emu_start(0x40800a87,0x5000e000,count=100000)
 if not hits:
  assert u.reg_read(UC_ARM_REG_R0)==0x85
  hits.append({'operation':'native_default_reject','return':hex(u.reg_read(UC_ARM_REG_R0)),'callback':hex(callback)})
 assert len(hits)==1,(cmd,hits)
 rows.append({'input':cmd,'selection':hits[0]})
assert rows[1]['selection']['operation']=='register_or_reglink'
assert all(x['selection']['operation']=='native_default_reject' for x in rows[5:])
result={'image_sha256':sha,'initializer_prefix':'0x40801046..0x4080105c','native_default_callback':'0x40800df7','entry':'0x40800a86','cases':rows,'scope':'Native OS ResourceManager dispatch and strcmp execute; leaf operations intercepted. Input uses local pointer-bearing message descriptor. No network reachability, actual registration, module load, bitmap bind or receiver extension admission demonstrated.'}
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
