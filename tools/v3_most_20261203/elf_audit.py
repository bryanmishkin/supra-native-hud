"""Exact ARM ELF address/relocation evidence helpers; read only."""
import struct
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
class View:
 def __init__(self,path):
  with open(path,'rb') as f:
   e=ELFFile(f);self.segments=[(s['p_vaddr'],s.data()) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
 def read(self,address,size):
  for a,d in self.segments:
   if a<=address and address+size<=a+len(d):return d[address-a:address-a+size]
  raise ValueError(hex(address))
 def find(self,needle):
  result=[]
  for a,d in self.segments:
   off=0
   while True:
    off=d.find(needle,off)
    if off<0:break
    result.append(a+off);off+=1
  return result
 def literal_users(self,addresses):
  out=[]
  for a,d in self.segments:
   for off in range(0,len(d)-3,4):
    w=struct.unpack_from('<I',d,off)[0];pc=a+off
    if w&0x0f7f0000==0x051f0000:
     target=pc+8+(w&4095)*(1 if w&(1<<23) else -1)
     if target in addresses:out.append(pc)
  return out
 def dump(self,a,z):
  c=Cs(CS_ARCH_ARM,CS_MODE_ARM);c.skipdata=True
  return ['%08x %s %s'%(i.address,i.mnemonic,i.op_str) for i in c.disasm(self.read(a,z),a)]
 def callers(self,target):
  out=[]
  for a,d in self.segments:
   for off in range(0,len(d)-3,4):
    w=struct.unpack_from('<I',d,off)[0]
    if w&0x0f000000==0x0b000000:
     imm=w&0xffffff;imm=imm-(1<<24) if imm&(1<<23) else imm
     if a+off+8+imm*4==target:out.append(a+off)
  return out
if __name__=='__main__':
 import sys
 v=View(sys.argv[1]);needle=sys.argv[2].encode();p=v.find(needle)
 print('strings',[hex(x) for x in p])
 refs=sum([v.find(struct.pack('<I',a)) for a in p],[]);print('references',[hex(x) for x in refs]);print('literal users',[hex(x) for x in v.literal_users(refs)])
