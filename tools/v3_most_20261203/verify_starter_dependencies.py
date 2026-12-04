"""Execute pinned starter dependency instructions. Synthetic records, inert launch.
No QNX runtime, plugin, process, filesystem publication or vehicle execution.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
SHA='dc6bac6dd079bc414fb278c03b27b025f2537c16d32d1bca7408caf12f465d4a'
REG=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]
class Native:
 def __init__(self,path):
  assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
  self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x100000,0x30000)
  e=ELFFile(path.open('rb'))
  for s in e.iter_segments():
   if s['p_type']=='PT_LOAD':u.mem_write(s['p_vaddr'],s.data())
  u.mem_map(0x200000,0x100000);u.mem_map(0x400000,0x1000)
  self.launch_callback=None;self.package_boundary=True;self.heap=0x210000;self.now=1;self.stat_result=-1;self.errno=2;self.calls=[];self.visited=set()
  self.imports={s['st_value']:s.name for s in e.get_section_by_name('.dynsym').iter_symbols() if s['st_value'] and s['st_shndx']=='SHN_UNDEF'}
  self.word(self.word(0x10e8fc),self.alloc(0x200));self.word(self.word(0x1135e0),self.alloc(0x200))
  self.proc=self.alloc(0xb8);self.ifaces=[self.alloc(0x44) for _ in range(4)]
  self.word(self.proc+4,105);self.word(self.proc+8,1);self.word(self.proc+0x10,0xffffffff)
  self.word(self.proc+0x24,self.string('/opt/sys/bin/most'));self.word(self.proc+0x28,self.string('--fixture-only'))
  self.word(self.proc+0x58,self.alloc(0x60))
  cfg=self.word(0x103844);self.word(cfg+0x40,self.proc);self.word(cfg+0x44,1)
  for i,p in enumerate(self.ifaces):
   self.word(p+4,[52,36,20,1000][i]);self.word(p+8,2);self.word(p+0xc,2)
   self.word(p+0x10,self.string('/fixture/interface'+str(i)));self.word(p+0x14,50);self.word(p+0x24,500);self.word(p+0x28,500);self.word(p+0x20,1)
  self.array(0x5c,self.ifaces[:2]);self.array(0x64,self.ifaces[2:])
  u.hook_add(UC_HOOK_CODE,self.hook)
 def word(self,p,v=None):
  if v is None:return struct.unpack('<I',self.u.mem_read(p,4))[0]
  self.u.mem_write(p,struct.pack('<I',v&0xffffffff))
 def alloc(self,n):
  a=self.heap;self.heap+=(n+15)&~15;assert self.heap<0x2c0000;return a
 def string(self,s):
  p=self.alloc(len(s)+1);self.u.mem_write(p,s.encode()+b'\0');return p
 def array(self,offset,values):
  p=self.alloc(max(4,4*len(values)))
  for i,v in enumerate(values):self.word(p+4*i,v)
  self.word(self.proc+offset,p);self.word(self.proc+offset+4,len(values))
 def hook(self,u,pc,size,_):
  self.visited.add(pc)
  if pc==0x400000:u.emu_stop();return
  a=[u.reg_read(r) for r in REG];name=self.imports.get(pc);v=0
  if pc==0x113aac:
   self.calls.append({'boundary':'native process-launch wrapper (not spawnp executed)','process':a[0]});v=1
   if self.launch_callback:self.launch_callback()
  elif pc==0x116c8c and self.package_boundary:
   self.calls.append({'boundary':'package notification, not executed','trigger':a[1]});v=0
  elif name:
   if name=='clock_gettime':self.u.mem_write(a[1],struct.pack('<II',int(self.now),round((self.now%1)*1e9)))
   elif name=='stat64':self.calls.append({'boundary':'stat64','result':self.stat_result});v=self.stat_result
   elif name=='__get_errno_ptr':self.word(0x200000,self.errno);v=0x200000
   elif name in ('malloc','calloc'):
    v=self.alloc(a[0] if name=='malloc' else a[0]*a[1])
   elif name=='memset':u.mem_write(a[0],bytes([a[1]&255])*a[2]);v=a[0]
   elif name=='memcpy':u.mem_write(a[0],bytes(u.mem_read(a[1],a[2])));v=a[0]
   elif name=='pthread_self':v=1
   elif name=='pthread_getschedparam':self.word(a[1],2);self.word(a[2],10)
   elif name in ('pthread_setschedparam','MsgSendPulse'):pass
   elif name in ('pthread_mutex_lock','pthread_mutex_unlock','pthread_cond_signal','free'):pass
   else:raise AssertionError(('unmodeled import',name,hex(pc)))
  else:return
  u.reg_write(UC_ARM_REG_R0,v&0xffffffff);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 def call(self,pc,*args):
  self.u.reg_write(UC_ARM_REG_SP,0x2ff000);self.u.reg_write(UC_ARM_REG_LR,0x400000)
  for r,v in zip(REG,args):self.u.reg_write(r,v&0xffffffff)
  self.u.emu_start(pc,0x400004,count=500000)
  assert self.u.reg_read(UC_ARM_REG_PC)==0x400000,'native instruction bound'
  return self.u.reg_read(UC_ARM_REG_R0)

def run(path):
 rows=[]
 for hard in ((2,2),(0,2),(2,3)):
  for timed in ((2,2),(1,2),(2,1),(1,1),(0,2),(2,0),(3,2)):
   n=Native(path)
   for p,s in zip(n.ifaces,hard+timed):n.word(p+8,s)
   result=n.call(0x1165e8,n.proc);expected=int(hard==(2,2) and all(s in(1,2) for s in timed))
   assert result==expected
   rows.append(dict(hard=hard,timed=timed,native_admission=result))
 transitions=[]
 for state in (0,1,2,3):
  for event in (4,5,6):
   n=Native(path);p=n.ifaces[-1];n.word(p+8,state)
   # RUN process isolates post-start interface effects; no launch substituted.
   n.word(n.proc+8,3);n.call(0x116698,p,event)
   assert n.word(n.proc+8)==3 and not n.calls
   transitions.append(dict(before=state,event=event,after=n.word(p+8),process_after=3))
 launches=[]
 for hard,timed in [((2,2),(2,2)),((2,2),(1,1)),((2,2),(0,2)),((2,2),(1,0)),((0,2),(1,1)),((2,0),(1,1))]:
  n=Native(path)
  for p,st in zip(n.ifaces,hard+timed):n.word(p+8,st)
  n.call(0x11745c,n.proc,4)
  observed=any('process-launch' in c['boundary'] for c in n.calls)
  assert observed==bool(hard==(2,2) and all(st in(1,2) for st in timed))
  launches.append(dict(hard=hard,timed=timed,launch_wrapper_reached=observed,process_state=n.word(n.proc+8),boundaries=n.calls))
 polls=[]
 for present in (False,True):
  n=Native(path);p=n.ifaces[-1];n.word(p+8,0);n.word(n.proc+8,3);n.stat_result=0 if present else -1;n.word(p+0x18,0)
  n.call(0x115600,p,-1);polls.append(dict(stat_success=present,state=n.word(p+8)))
  assert n.word(p+8)==(2 if present else 0)
 n=Native(path);p=n.ifaces[-1];n.word(p+8,0);n.word(n.proc+8,3);n.word(p+0x28,0);n.word(p+0x18,0)
 n.call(0x115600,p,-6);assert n.word(p+8)==1
 # Native timer list insertion and elapsed clock decrement; no ready-state write.
 n=Native(path);p=n.ifaces[-1];monitor=n.word(0x10382c)
 n.call(0x108d68,monitor,p)
 n.call(0x1134ac,1);n.now=1.25;n.call(0x1134ac,1);assert n.word(p+0x28)==250
 n.now=1.6;n.call(0x1134ac,1);assert n.word(p+0x28)==0
 integrated=[]
 for waiting20 in (False,True):
  n=Native(path);readiness=n.ifaces[3];old=n.ifaces[2];monitor=n.word(0x10382c)
  n.word(readiness+8,0);n.word(readiness+0x18,0)
  n.call(0x108d68,monitor,readiness)
  if waiting20:
   n.word(old+8,0);n.word(old+0x24,2500);n.word(old+0x28,2500);n.word(old+0x18,0);n.call(0x108d68,monitor,old)
  n.call(0x1134ac,1);n.now=1.6;n.call(0x1134ac,1)
  n.call(0x115600,readiness,-6)
  assert n.word(readiness+8)==1
  first=any('process-launch' in c['boundary'] for c in n.calls)
  assert first== (not waiting20)
  if waiting20:
   assert n.word(old+0x28)==1900
   n.now=3.6;n.call(0x1134ac,1);n.call(0x115600,old,-6)
   assert any('process-launch' in c['boundary'] for c in n.calls)
  integrated.append(dict(existing20_waiting=waiting20,launch_after_new_timeout=first,final_process_state=n.word(n.proc+8),boundaries=n.calls))
 n=Native(path);n.package_boundary=False;pkg=n.word(n.proc+0x58)
 n.word(pkg+8,1);n.word(pkg+0xc,2);n.word(pkg+0x10,n.string('INERT_PACKAGE'))
 pointers=n.alloc(4);n.word(pointers,n.proc);n.word(pkg+0x34,pointers);n.word(pkg+0x38,1);n.word(n.proc+8,3)
 n.call(0x116c8c,pkg,11);assert n.word(pkg+8)==4
 n.call(0x116c8c,pkg,7);assert n.word(pkg+8)==2 and not n.calls
 package_case=dict(native_states=[1,4,2],events=[11,7],scope='Synthetic one-member RUN process; original package state engine; no package boundary substitution. Not whole boot supervision.')
 return dict(starter_sha256=SHA,admission_cases=rows,interface_transitions=transitions,pathspace_poll=polls,launch_cases=launches,integrated_native_expiry_to_launch=integrated,package_completion=package_case,
  elapsed_timer=dict(at_250ms_remaining=250,at_600ms_remaining=0),
  scope='Original ARM dependency predicate, interface/process state engines and timer arithmetic. Synthetic records. Modeled clock/stat/allocation, pthread scheduling and MsgSendPulse OS boundaries. Inert native launch-wrapper and package-notification boundaries in launch cases. No XML main, plugin, QNX execution or spawnp proof.',
  boundaries=['Process-launch wrapper and package notification are explicit fixture boundaries and must be disclosed if reached.'],passed=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 r=run(a.binary)
 with a.out.open('x') as f:json.dump(r,f,indent=2)
 print('native dependency audit passed')
