"""Bounded static VFS resource-name and mount-table inventory of exact008 inputs."""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_ARM
p=argparse.ArgumentParser();p.add_argument('--decoded',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
name=b'__ghs_VFSClientConnection\0';files=[]
for f in sorted(a.decoded.glob('*.bin')):
 b=f.read_bytes();hits=[];at=0
 while (at:=b.find(name,at))>=0:hits.append(hex(at));at+=1
 files.append({'file':f.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'exact_name_offsets':hits})
refs=[]
for fn,target in [('5ffc-49800000.bin',0xc56178),('5ffc-49490000.bin',0x3d214)]:
 b=(a.decoded/fn).read_bytes()
 literals=[hex(i+0x10000) for i in range(0,len(b)-3,2) if struct.unpack_from('<I',b,i)[0]==target]
 candidates=[]
 for mode in [CS_MODE_THUMB,CS_MODE_ARM]:
  d=Cs(CS_ARCH_ARM,mode);d.skipdata=True
  for ins in d.disasm(b,0x10000):
   if ins.mnemonic=='movw' and ins.op_str.endswith('#0x%x'%(target&65535)):
    context=[{'pc':hex(x.address),'mnemonic':x.mnemonic,'operands':x.op_str} for x in d.disasm(b[ins.address-0x10000:ins.address-0x10000+24],ins.address)]
    candidates.append({'mode':'thumb' if mode==CS_MODE_THUMB else 'arm','context':context})
 refs.append({'file':fn,'target':hex(target),'raw_offset':hex(target-0x10000),'first_word':struct.unpack_from('<I',b,target-0x10000)[0],'literal_candidates':literals,'movw_candidates':candidates})
r={'scope':'Exact string matches across all decoded components plus bounded constant-reference candidates. Flash payloads can contain compressed/duplicated bytes; absence of plaintext or direct constants is not whole-program absence proof. Reference candidates require context validation. No secrets extracted.','files':files,'mount_tables':refs};a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'exact_name_occurrences':[{k:v for k,v in f.items() if k in ('file','exact_name_offsets')} for f in files if f['exact_name_offsets']],'mount_tables':refs},indent=2))
