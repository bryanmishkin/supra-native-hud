from unicorn import *
from unicorn.arm_const import *
from capstone import *
import struct,json,hashlib,pathlib
p=pathlib.Path('outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'); b=p.read_bytes(); out=pathlib.Path('outputs/v3-track-c-2026-12-02')
def machine():
 u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0x10000,(len(b)+4095)//4096*4096);u.mem_write(0x10000,b);u.mem_map(0x2000000,0x10000);u.reg_write(UC_ARM_REG_SP,0x2008000);u.reg_write(UC_ARM_REG_LR,0x200f001);return u
def w(u,a,v):u.mem_write(a,struct.pack('<I',v))
rows=[]
for method in range(1,26):
 for typ in [0,1,2,0x40,0x41,0x42,0x80,0x81,0xc0,0xc1,0xff]:
  u=machine();obj=0x2001000;msg=0x2002000;sp=0x2008000;w(u,obj+0x88,0x502b80);u.mem_write(msg,struct.pack('<HH',0xb006,method));w(u,msg+8,typ);w(u,msg+12,8);w(u,sp+0x28,0x1ff8);w(u,sp+0x2c,1)
  for r,v in [(UC_ARM_REG_R5,msg),(UC_ARM_REG_R6,obj),(UC_ARM_REG_R7,0x2003000)]:u.reg_write(r,v)
  result={};trace=[]
  def hook(u,a,s,_):
   if a in [0x16655a,0x17c33e,0x1634ca]: trace.append(hex(a))
   if a==0x2de392:result.update(stop='type_rejected_log');u.emu_stop()
   if a==0x178948:result.update(stop='error_response',code=u.reg_read(UC_ARM_REG_R0));u.emu_stop()
   if a==0x1634ca:result.update(stop='Guidance_request_dispatch');u.emu_stop()
   if a==0x17c76e:result.update(stop='outer_return');u.emu_stop()
  u.hook_add(UC_HOOK_CODE,hook);u.emu_start(0x17c673,0,count=2000);rows.append(dict(method=method,message_type=typ,trace=trace,**result))
# native request jump decision only, no fabricated parameter bodies
switch=[]
for method in range(1,26):
 u=machine();msg=0x2002000;u.mem_write(msg+2,struct.pack('<H',method));u.reg_write(UC_ARM_REG_R5,msg)
 target=[]
 def h(u,a,s,_):
  if a==0x1664e0 or (a>=0x16359a and a!=0x163562):target.append(hex(a));u.emu_stop()
 u.hook_add(UC_HOOK_CODE,h);u.emu_start(0x163563,0,count=30);switch.append(dict(method=method,target=target))
# helper string index13
pool=struct.unpack_from('<I',b,0x392e24-0x10000)[0]; strings=b[pool-0x10000:].split(b'\0',14);reason=strings[13].decode()
sections={}
for name,a,e,mode in [('outer_validation',0x17c398,0x17c46a,CS_MODE_THUMB),('outer_dispatch',0x17c672,0x17c772,CS_MODE_THUMB),('message_type_gate',0x17c33e,0x17c398,CS_MODE_THUMB),('request_default',0x1664e0,0x16655a,CS_MODE_THUMB),('validator',0x16655a,0x166574,CS_MODE_THUMB),('runtime_helper',0x3930f0,0x393108,CS_MODE_ARM),('runtime_reporter',0x392dd0,0x392e24,CS_MODE_ARM)]:
 sections[name]=[dict(address=hex(i.address),instruction=i.mnemonic+' '+i.op_str) for i in Cs(CS_ARCH_ARM,mode).disasm(b[a-0x10000:e-0x10000],a)]
report=dict(firmware=str(p),sha256=hashlib.sha256(b).hexdigest(),scope='Native bounded execution from common outer validation tail, modeled service/message objects. No network, GPU, or full paired emulator claim.',outer_cases=rows,request_switch_cases=switch,runtime_reason13=reason,disassembly=sections)
(out/'guidance-outer-native.json').write_text(json.dumps(report,indent=2)+'\n');print('cases',len(rows),'reason13',reason);print(switch[16:]);print([r for r in rows if r['method']==17])
