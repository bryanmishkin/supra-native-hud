from pathlib import Path
import sys,json,hashlib,struct
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_CODE
from unicorn.arm_const import *
sys.path.insert(0,str(Path.cwd()/'work/hmiemu-reference'))
from hmiemu.probe import load_controls,plan,Message
code=Path('outputs/hud-external-command-2026-11-30/decoded008/5ffb-01000000-flash.bin').read_bytes()
sha=hashlib.sha256(code).hexdigest();assert sha=='1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8'
c=load_controls('supra-mid');cases=[]
for state,rpm in ((0,0),(2,800),(2,2500),(2,3500)):
 for valid in (True,False):
  items,error=plan(c,'rpm',[str(rpm)]);assert not error
  spec,vals=items[0];vals['engine_state']=state;wire=bytearray(Message(c,spec,vals).next())
  if not valid:wire[0]^=1
  u=Uc(UC_ARCH_ARM,UC_MODE_THUMB);u.mem_map(0,0x80000);u.mem_map(0x1000000,(len(code)+4095)&~4095);u.mem_write(0x1000000,code);u.mem_map(0x1a00000,0x10000)
  u.mem_write(0x40000,bytes(wire));u.mem_write(0x3fa8,b'\xee'*8);seen=[]
  def hook(cpu,a,size,data):
   if a==0x10da59a:
    # Native checksum executes; the transport's counter/timing admission is replaced.
    args=[cpu.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)];seen.append(dict(boundary='counter_admission',args=args));cpu.reg_write(UC_ARM_REG_R0,args[1]);cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
   elif a in (0x10d4052,0x10d4016,0x10471b0):
    seen.append(dict(boundary=hex(a)));cpu.reg_write(UC_ARM_REG_R0,0);cpu.reg_write(UC_ARM_REG_PC,cpu.reg_read(UC_ARM_REG_LR))
  u.hook_add(UC_HOOK_CODE,hook);u.reg_write(UC_ARM_REG_R1,0x40000);u.reg_write(UC_ARM_REG_SP,0x70000);u.reg_write(UC_ARM_REG_LR,0x30001)
  u.emu_start(0x10d6803,0x30000,count=20000);assert u.reg_read(UC_ARM_REG_PC)==0x30000
  data=bytes(u.mem_read(0x3fa8,8));decoded_rpm=struct.unpack_from('<H',data)[0]*10;decoded_state=data[3]
  assert (decoded_rpm,decoded_state)==(rpm,state) if valid else data==b'\xee'*8
  cases.append(dict(engine_state=state,rpm=rpm,valid_crc=valid,wire=wire.hex(),stored=data.hex(),boundaries=seen))
report=dict(sha256=sha,entry='0x10d6802',cases=cases,passed=True,limits='Native checksum, extraction and stores execute; counter/timing admission returns the native CRC result; fault and queue delivery are intercepted. Synthetic RAM, no renderer or live engine-state policy proof.')
Path(__file__).with_name('engine-decode-native.json').write_text(json.dumps(report,indent=2));print('PASS',len(cases),'native checksum/extraction cases')
