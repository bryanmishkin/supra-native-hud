#!/usr/bin/env python3
"""Execute captured ARM framework dispatch and compiled settings callbacks offline.
OS/model transport and initial object state are fixtures, not a booted HMI.
"""
import argparse, hashlib, io, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC
R=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]
class Machine:
 def __init__(self, paths):
  self.uc=Uc(UC_ARCH_ARM,UC_MODE_ARM); self.symbols={};self.images=[];self.traps={};self.nexttrap=0x70000000;self.heap=0x60001000;self.models=[];self.texts=[];self.used=set()
  self.uc.mem_map(0x60000000,0x200000);self.uc.mem_map(0x70000000,0x100000)
  for i,path in enumerate(paths):
   data=path.read_bytes();e=ELFFile(io.BytesIO(data));base=0x10000000+i*0x1000000
   segs=[s for s in e.iter_segments() if s['p_type']=='PT_LOAD'];lo=min(s['p_vaddr'] for s in segs)&~4095;hi=max(s['p_vaddr']+s['p_memsz'] for s in segs)
   self.uc.mem_map(base+lo,(hi-lo+4095)&~4095)
   for s in segs:self.uc.mem_write(base+s['p_vaddr'],s.data())
   for secname in ('.dynsym','.symtab'):
    sec=e.get_section_by_name(secname)
    if sec:
     for s in sec.iter_symbols():
      if s['st_shndx']!='SHN_UNDEF' and s.name:self.symbols.setdefault(s.name,base+s['st_value'])
   self.images.append((path,e,base,hashlib.sha256(data).hexdigest()))
  for _,e,base,_ in self.images:
   for sec in e.iter_sections():
    if sec['sh_type']!='SHT_REL':continue
    sym=e.get_section(sec['sh_link'])
    for rel in sec.iter_relocations():
     addr=base+rel['r_offset'];typ=rel['r_info_type'];add=self.word(addr);s=sym.get_symbol(rel['r_info_sym']);name=s.name
     if typ==23:value=base+add
     elif typ in (2,21,22):
      value=self.symbols.get(name)
      if value is None:
       value=self.nexttrap;self.nexttrap+=4;self.symbols[name]=value;self.traps[value]=name
      if typ==2:value+=add
     elif typ==0:continue
     else:raise RuntimeError(('relocation',typ,name))
     self.put(addr,value)
  # Only model delivery is substituted; handler registration/dispatch executes ARM.
  self.traps[self.symbols['_ZN3bmw9PluginApp11updateModelEjb']]='model-delivery'
  if '_ZN3bmw9PluginApp11updateModelEjRKNS_11BasicStringIcEE' in self.symbols:self.traps[self.symbols['_ZN3bmw9PluginApp11updateModelEjRKNS_11BasicStringIcEE']]='text-model-delivery'
  self.errno=self.alloc(4);self.put(self.errno,2) # QNX ENOENT; disclosed missing-file fixture.
  self.uc.hook_add(UC_HOOK_CODE,self.hook)
 def word(self,p):return struct.unpack('<I',self.uc.mem_read(p,4))[0]
 def put(self,p,v):self.uc.mem_write(p,struct.pack('<I',v&0xffffffff))
 def alloc(self,n):p=self.heap;self.heap+=(n+15)&~15;assert self.heap<0x60100000;return p
 def hook(self,u,a,n,_):
  if a not in self.traps:return
  name=self.traps[a];self.used.add(name);x,y,z=[u.reg_read(r) for r in R[:3]];v=0
  if name in ('malloc','_Znwj','_Znaj'):v=self.alloc(x)
  elif name=='memset':u.mem_write(x,bytes([y&255])*z);v=x
  elif name=='memcpy':u.mem_write(x,bytes(u.mem_read(y,z)));v=x
  elif name=='__aeabi_uidivmod':
   assert y;v=x//y;u.reg_write(R[1],x%y)
  elif name=='lstat':v=0xffffffff # Missing preference fixture -> steady default.
  elif name=='__get_errno_ptr':v=self.errno
  elif name=='snprintf':
   fmt=bytearray();at=z
   while self.uc.mem_read(at,1)!=b'\0':fmt+=self.uc.mem_read(at,1);at+=1
   assert bytes(fmt)==b'Shift light: %u RPM';value=u.reg_read(R[3]);body=('Shift light: %u RPM'%value).encode();assert len(body)<y;u.mem_write(x,body+b'\0');v=len(body)
  elif name=='model-delivery':self.models.append((y,bool(z)))
  elif name=='text-model-delivery':
   at=self.word(z);body=bytearray()
   while self.uc.mem_read(at,1)!=b'\0':body+=self.uc.mem_read(at,1);at+=1
   self.texts.append((y,body.decode()))
  elif name=='constructor-fixture':
   self.put(x,self.symbols['_ZTVN3bmw9PluginAppE']+8)
   for off in (0x5c,0xa4):self.put(x+off+4,17);self.put(x+off+0x14,4)
  elif name=='_ZN3bmw11BasicStringIcEC1EPKc':self.put(x,y)
  elif name=='_ZN3bmw11BasicStringIcED1Ev':pass
  else:raise RuntimeError(('unmodeled external call',name,hex(a)))
  u.reg_write(R[0],v);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 def call(self,name,*args):
  for r,v in zip(R,args):self.uc.reg_write(r,v)
  self.uc.reg_write(UC_ARM_REG_SP,0x601ff000);self.uc.reg_write(UC_ARM_REG_LR,0x700ff000)
  self.uc.emu_start(self.symbols[name] if isinstance(name,str) else name,0x700ff000,count=200000)
  assert self.uc.reg_read(UC_ARM_REG_PC)==0x700ff000,'instruction budget exceeded'
  return self.uc.reg_read(R[0])
def verify(runtime,plugin,hmi,v22=False):
 expected={'libAppFramework.A.so':'ef2488b007d592301d8f21d9aa60771ad552d06b5e97c29e7813e3946644d820','libCoreFramework.A.so':'cb0e488d1ebe2e30de87bb56f0e93d6a2d76b44309b0b47fef5b0b7cec048973'}
 for filename,digest in expected.items():assert hashlib.sha256((runtime/filename).read_bytes()).hexdigest()==digest,filename
 m=Machine([runtime/'libAppFramework.A.so',runtime/'libCoreFramework.A.so',plugin])
 # Execute the captured manager's actual factory-call block with its already
 # resolved Info pointer. Dynamic loading/XML admission are NOT modeled as proof.
 raw=hmi.read_bytes();he=ELFFile(io.BytesIO(raw));start=0x24f3ce4;end=0x24f3d08
 assert hashlib.sha256(raw).hexdigest()=='fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935'
 m.uc.mem_map(0x24f3000,4096)
 for seg in he.iter_segments():
  if seg['p_type']=='PT_LOAD' and seg['p_vaddr']<=start<seg['p_vaddr']+seg['p_filesz']:
   m.uc.mem_write(start,seg.data()[start-seg['p_vaddr']:end-seg['p_vaddr']])
 ctor='_ZN3bmw9PluginAppC1ERNS_11IDispatcherENS_11BasicStringIcEEjjNS_20RHMIInterfaceVersionERKNS_6BundleES8_'
 m.traps[m.symbols[ctor]]='constructor-fixture'
 # BasicString construction/destruction are explicit fixtures for this isolated block.
 for name in ('_ZN3bmw11BasicStringIcEC1EPKc','_ZN3bmw11BasicStringIcED1Ev'):m.traps[m.symbols[name]]=name
 from unicorn.arm_const import UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_FP
 manager=m.alloc(160);name=m.alloc(32);m.uc.mem_write(name,b'SupraV2Settings\0');m.put(manager+0x8c,name)
 m.uc.reg_write(UC_ARM_REG_R4,manager);m.uc.reg_write(UC_ARM_REG_R6,m.alloc(32));m.uc.reg_write(R[3],m.symbols['pluginAppInfo']);m.uc.reg_write(UC_ARM_REG_SP,0x601ff000)
 m.uc.emu_start(start,end,count=200000);assert m.uc.reg_read(UC_ARM_REG_PC)==end
 app=m.word(manager+0x64);assert app and app==m.word(m.symbols['_ZN12_GLOBAL__N_17currentE'])
 vt=m.word(app);assert m.word(vt+22*4)==m.symbols['_ZN12_GLOBAL__N_14initEPN3bmw9PluginAppE'];assert m.word(vt+23*4)==m.symbols['_ZN12_GLOBAL__N_18finalizeEPN3bmw9PluginAppE']
 assert m.word(vt+40*4)==m.word(m.symbols['_ZTVN3bmw9PluginAppE']+8+40*4)

 assert m.call('_ZN12_GLOBAL__N_14initEPN3bmw9PluginAppE',app)==1
 parcel=m.alloc(32);buf=m.alloc(8);m.put(parcel,buf)
 event='_ZN3bmw9PluginApp11handleEventEjjRKNS_6ParcelE'
 action='_ZN3bmw9PluginApp13invokeCommandEjRKNS_6ParcelE'
 # Native loader entry validation, before it marks the library ready.
 m.uc.mem_map(0x24f5000,8192)
 for seg in he.iter_segments():
  if seg['p_type']=='PT_LOAD' and seg['p_vaddr']<=0x24f5f14<seg['p_vaddr']+seg['p_filesz']:
   m.uc.mem_write(0x24f5f14,seg.data()[0x24f5f14-seg['p_vaddr']:0x24f6038-seg['p_vaddr']])
 info=m.symbols['pluginAppInfo'];copy=m.alloc(24);m.uc.mem_write(copy,bytes(m.uc.mem_read(info,24)));gates=[]
 for label,pointer,create,destroy,stop in [('valid',copy,1,1,0x24f5f74),('missing-symbol',0,1,1,0x24f5f48),('missing-create',copy,0,1,0x24f5f40),('missing-destroy',copy,1,0,0x24f5f40)]:
  m.put(copy+16,m.word(info+16) if create else 0);m.put(copy+20,m.word(info+20) if destroy else 0);m.put(manager+0x60,pointer)
  m.uc.reg_write(UC_ARM_REG_R5,manager);m.uc.reg_write(UC_ARM_REG_FP,0x601ff000)
  m.uc.emu_start(0x24f5f14,stop,count=100);assert m.uc.reg_read(UC_ARM_REG_PC)==stop
  gates.append(dict(case=label,native_branch=hex(stop)))
 rows=['captured manager factory block calls compiled create, stores app, preserves final vtable slot and binds init/finalize']
 def focus(state,kind,byte,length=1):
  m.uc.mem_write(buf,bytes([byte]));m.put(parcel+4,length);m.put(parcel+0x10,0)
  result=m.call(event,app,state,kind,parcel)
  return result,bool(m.uc.mem_read(m.symbols['_ZN12_GLOBAL__N_17focusedE'],1)[0]),m.word(parcel+0x10)
 assert m.call(action,app,24,parcel)==0
 rows.append('action blocked before focus')
 for state,kind,byte,length,wanted in [(10,1,1,1,(1,True,1)),(10,1,0,1,(1,False,1)),(10,1,255,1,(1,True,1)),(10,1,1,0,(1,False,0)),(12 if v22 else 11,1,1,1,(0,False,0)),(10,2,1,1,(0,False,0))]:
  got=focus(state,kind,byte,length);assert got==wanted,(got,wanted);rows.append(dict(state=state,kind=kind,byte=byte,length=length,result=got))
 for value in range(256):assert focus(10,1,value)==(1,bool(value),1)
 assert focus(12 if v22 else 11,1,0)==(0,True,0);assert focus(10,2,0)==(0,True,0)
 assert focus(10,1,1,0)==(1,False,0)
 rows.append('all 256 bool bytes normalize correctly; unrelated events preserve existing focus; empty event revokes focus')
 assert m.call(action,app,24,parcel)==0;assert m.call(action,app,25,parcel)==0
 if v22:
  assert m.call(action,app,29,parcel)==0 and m.call(action,app,27,parcel)==0 and m.call(action,app,28,parcel)==0
  # Actual second-state registration and Parcel decoding; writes remain host-tested.
  for value in range(256):
   focus(11,1,value);assert bool(m.uc.mem_read(m.symbols['_ZN12_GLOBAL__N_110rpmFocusedE'],1)[0])==bool(value)
  focus(11,1,0);assert m.call(action,app,27,parcel)==0
  assert m.call(action,app,99,parcel)==0

 m.call('_ZN12_GLOBAL__N_18finalizeEPN3bmw9PluginAppE',app)
 assert focus(10,1,1)==(0,False,0);assert m.call(action,app,24,parcel)==0
 rows.append('late focus/action rejected after finalize')
 if v22:
  assert len(m.models)==258*3 and set(m.models)=={(34,False),(36,True),(42,True)}
  assert len(m.texts)==256 and all(x==(38,'Shift light: 6500 RPM') for x in m.texts)
  assert m.call(action,app,27,parcel)==0 and m.call(action,app,29,parcel)==0
 else:assert len(m.models)==258 and all(x==(34,False) for x in m.models)
 return dict(passed=True,loader_entry_validation=gates,cases=rows,model_update_count=len(m.models),text_model_updates=len(m.texts),v22=v22,model_updates_unique=sorted(set(m.models)),external_boundaries=sorted(m.used),inputs={**{str(p):sha for p,e,b,sha in m.images},str(hmi):hashlib.sha256(raw).hexdigest()},native_page_loaded=False,scope='Native ARM plugin init/finalize/focus and captured framework registration/maps/event/action dispatch/Parcel readBool. Captured HMI manager factory block calls compiled create with a pre-resolved pluginAppInfo. Native constructor/BasicString, initial maps, missing file/errno, text formatting and model delivery are fixtures. No ManagedPluginApp loading, XML parsing, QNX boot, physical input, visible page, or successful toggle-write claim.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--runtime',type=Path,required=True);p.add_argument('--plugin',type=Path,required=True);p.add_argument('--hmi',type=Path,required=True);p.add_argument('--v22',action='store_true');a=p.parse_args();print(json.dumps(verify(a.runtime,a.plugin,a.hmi,a.v22),indent=2))
