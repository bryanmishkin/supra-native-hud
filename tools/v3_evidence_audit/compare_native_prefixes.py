"""Compare known 008 entry prefixes against retained 004; candidates are not function proofs."""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
p=argparse.ArgumentParser();p.add_argument('--old',type=Path,required=True);p.add_argument('--new',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
old=a.old.read_bytes();new=a.new.read_bytes();cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
entries={'vfs_acquire':0x1d642,'vfs_setup':0x1d1fa,'vfs_init':0x1da34,'mount':0x1eac2,'asset_init':0x2b7376,'service_manager_init':0x15c858,'service_add':0x17552c}
r=[]
for name,va in entries.items():
 pat=new[va-0x10000:va-0x10000+24];starts=[];at=0
 while (at:=old.find(pat,at))>=0:starts.append(at+0x10000);at+=1
 row={'name':name,'008_entry':hex(va),'prefix24_sha256':hashlib.sha256(pat).hexdigest(),'004_exact_prefix_candidates':list(map(hex,starts))}
 if name.startswith('vfs'):
  for ver,b in [('008',new),('004',old)]:
   row[ver+'_instructions']=[{'pc':hex(i.address),'op':i.mnemonic,'args':i.op_str} for i in cs.disasm(b[va-0x10000:va-0x10000+96],va)]
  row['same_mnemonic_sequence']=[i['op'] for i in row['008_instructions']]==[i['op'] for i in row['004_instructions']]
 r.append(row)
a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps([{k:v for k,v in x.items() if 'instructions' not in k} for x in r],indent=2))
