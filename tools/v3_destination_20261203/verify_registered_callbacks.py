#!/usr/bin/env python3
"""Execute generated actions through their real callback registration/delivery.

This is a bounded native CPU test using a copied initialized RAM snapshot. It
does not claim external admission, graphics output or full paired-emulator time.
Only logging is replaced locally; base Native OS substitutions are recorded.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from unicorn.arm_const import *

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve();sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
 from verify_hud_asset_package_008 import Native,SHA
 code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
 ram=(root/'outputs/hud-initialized-state-2026-12-01/normal-ram.bin').read_bytes()
 regs=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)
 class Lab(Native):
  def __init__(self):
   self.trace=[];self.pubs=[];super().__init__(code)
   for at,n in [(0xf60000,0x2900000-0xf60000),(0x2a00000,0x600000),(0x5000000,0x1000000),(0x9000000,0x10000)]:self.u.mem_map(at,n)
   self.u.mem_write(0xc60000,ram)
  def hook(self,u,pc,size,data):
   if pc in (0x2a722e,0x2a6e34,0x2a5e7a,0x1aaf48,0x1aae70,0x1aaea0,0x1aaef4,0x2a5c72,0x1aaf64,0x1ab2f0,0x1ab310,0x1ab24a,0x2a6026,0x1ab274,0x2a5d64,0x2a8bfc):
    self.trace.append({'pc':hex(pc),'args':[hex(u.reg_read(r)) for r in regs]})
   if pc in (0x191178,0x19117c,0x1911fe):self.pubs.append({'pc':hex(pc),'signal':hex(u.reg_read(UC_ARM_REG_R1))})
   if pc==0x2de392:
    self.intercepts[hex(pc)]+=1;u.reg_write(UC_ARM_REG_R0,0);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR));return
   return super().hook(u,pc,size,data)
  def call(self,pc,*args):
   for r,v in zip(regs,args):self.u.reg_write(r,v)
   self.u.reg_write(UC_ARM_REG_SP,0x900f000);self.u.reg_write(UC_ARM_REG_LR,0x900fff0)
   self.u.emu_start(pc|1,0x900fff0,count=1000000)
   assert self.u.reg_read(UC_ARM_REG_PC)==0x900fff0,hex(self.u.reg_read(UC_ARM_REG_PC))
   return self.u.reg_read(UC_ARM_REG_R0)
  def queue(self):return list(struct.unpack('<3H',self.u.mem_read(0x23a55ac,6)))
  def slots(self):return [self.word(0x2393d48+i*4) for i in range(4)]
  def timers(self):return [list(struct.unpack('<5I',self.u.mem_read(0x2393d80+i*20,20))) for i in range(20)]
 results=[]
 n=Lab();slots0=n.slots();q0=n.queue();n.call(0x2a722e);slots1=n.slots();q1=n.queue();index=slots1.index(0x2a5c73)
 assert slots0[index]==0 and q1[2]==q0[2]+1
 # Invoke the native dispatch helper on the one actual slot registered by the
 # action. Its pointer was installed by native code, never by the fixture.
 n.call(0x1aaee2,0x2393d48+index*4,1,1)
 assert n.slots()[index]==0 and n.queue()[2]==0
 assert any(x['pc']=='0x1aaef4' and x['args'][0]=='0x2a5c73' for x in n.trace)
 assert any(x['pc']=='0x2a5c72' for x in n.trace)
 assert n.u.mem_read(0x2392455,1)==b'\0'
 results.append({'case':'literal1EE action through actual deferred callback registration and dispatch','registered_slot':hex(0x2393d48+index*4),'slots_before':[hex(x) for x in slots0],'slots_after_action':[hex(x) for x in slots1],'slots_after_delivery':[hex(x) for x in n.slots()],'queue_before':q0,'queue_after_action':q1,'queue_after_delivery':n.queue(),'trace':n.trace,'publications':n.pubs,'intercepts':dict(n.intercepts),'destination':'00','limits':'Native helper dispatch was invoked on one actual registered slot, rather than advancing the full task scheduler.'})
 n=Lab();before=n.timers();tick0=n.word(0x2393d70);n.call(0x2a6e34);after=n.timers();new=[i for i,(x,y) in enumerate(zip(before,after)) if x[4]==0 and y[4]!=0]
 assert len(new)==1;index=new[0];record=after[index];assert record[0]==0x2a6027
 ticks=(record[2]-tick0)&0xffffffff;assert ticks<100, (hex(tick0), [hex(x) for x in record], n.trace)
 for _ in range(ticks):n.call(0x1ab2b2)
 n.call(0x1ab200)
 assert any(x['pc']=='0x1ab24a' and x['args'][1]=='0x2a6027' for x in n.trace)
 assert any(x['pc']=='0x2a6026' and int(x['args'][0],16)==index for x in n.trace)
 assert n.timers()[index][4]==0 and n.u.mem_read(record[1],1)==b'\xff'
 queued=n.queue();index_task=n.slots().index(0x2a5c73);n.call(0x1aaee2,0x2393d48+index_task*4,1,1)
 assert n.queue()[2]==0 and n.slots()[index_task]==0 and n.u.mem_read(0x2392455,1)==b'\0'
 results.append({'case':'action238 through actual one-shot timer registration, native clock ticks, expiration callback and deferred chart delivery','action_entry':'0x2a6e34','timer_index':index,'timer_record':[hex(x) for x in record],'ticks':ticks,'queue_after_expiration':queued,'queue_after_delivery':n.queue(),'trace':n.trace,'publications':n.pubs,'intercepts':dict(n.intercepts),'destination':'00','cleanup':{'timer_inactive':n.timers()[index][4]==0,'owner_handle':'ff','deferred_slot_empty':n.slots()[index_task]==0},'limits':'Only the original native tick function advanced copied time. No callback pointers or timer states were injected; full task timing and graphics are outside this bounded fixture.'})
 out={'firmware_sha256':SHA,'snapshot_sha256':hashlib.sha256(ram).hexdigest(),'cases':results,'limits':__doc__};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
