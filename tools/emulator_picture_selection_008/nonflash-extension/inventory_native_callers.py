"""Bounded direct-branch inventory for the successful native rendering operations.

Instruction-encoding candidates, not complete indirect call reachability or
external-interface evidence. Each hit is independently decoded by Capstone.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM,CS_MODE_THUMB
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import SHA
TARGETS={0x2e111c:'package_register_facade',0x2e1144:'package_remove_facade',0x2e5bf8:'package_register',0x193f24:'asset_list_setter_veneer',0x193f26:'asset_list_setter',0x2e9de4:'named_bitmap_get',0x2e9dec:'named_bitmap_release',0x365a4c:'image_wrapper_constructor',0x365b48:'image_bitmap_bind',0x365ce0:'gpu_image_release',0x365bd0:'gpu_image_create',0x19fcfc:'render_target_invalidate',0x366ce0:'gpu_use_acquire',0x366d38:'gpu_use_release'}
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--target',action='append',default=[],help='Override defaults with address:name (repeatable)');a=p.parse_args();
if a.target:TARGETS={int(v.split(':',1)[0],0):v.split(':',1)[1] for v in a.target}
b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
mds={'thumb':Cs(CS_ARCH_ARM,CS_MODE_THUMB),'arm':Cs(CS_ARCH_ARM,CS_MODE_ARM)}
rows=[]
def candidate(off,mode,target):
 if target not in TARGETS:return
 ins=list(mds[mode].disasm(b[off:off+4],off+65536,count=1))
 if len(ins)!=1 or ins[0].size!=4 or ins[0].mnemonic not in ('bl','blx','b','b.w'):return
 i=ins[0]
 if not i.op_str.startswith('#') or int(i.op_str[1:],0)!=target:return
 context=[dict(address=hex(j.address),mnemonic=j.mnemonic,operands=j.op_str) for j in mds[mode].disasm(b[max(0,off-12):off+12],max(0,off-12)+65536)]
 rows.append(dict(site=hex(i.address),target=hex(target),operation=TARGETS[target],mode=mode,instruction=i.mnemonic+' '+i.op_str,encoding=b[off:off+4].hex(),context=context,code_boundary_verified=False))
# Bound to the application/kernel executable-prefix region, excluding most assets/RTTI.
end=min(len(b)-4,0x440000-65536)
for off in range(0,end,2):
 h1,h2=struct.unpack_from('<HH',b,off)
 if h1&0xf800!=0xf000:continue
 cls=h2&0xd000
 if cls not in (0xd000,0xc000,0x9000):continue
 s=(h1>>10)&1;j1=(h2>>13)&1;j2=(h2>>11)&1;i1=1^(j1^s);i2=1^(j2^s)
 imm=(s<<24)|(i1<<23)|(i2<<22)|((h1&0x3ff)<<12)|((h2&0x7ff)<<1)
 if s:imm-=1<<25
 pc=off+65536+4
 if cls==0xc000:pc&=~3;imm&=~3
 candidate(off,'thumb',(pc+imm)&0xffffffff)
for off in range(0,end,4):
 w=struct.unpack_from('<I',b,off)[0]
 if w&0x0e000000!=0x0a000000:continue
 imm=(w&0xffffff)<<2
 if imm&(1<<25):imm-=1<<26
 if w>>28==15:imm|=(w>>23)&2
 candidate(off,'arm',(off+65536+8+imm)&0xffffffff)
result=dict(image_sha256=SHA,scan_virtual_range=['0x10000','0x440000'],operations={hex(k):v for k,v in TARGETS.items()},candidates=rows,scope='Bounded ARM/Thumb immediate-branch encoding scan. Independent Capstone decode confirms branch syntax and target, not executable function membership. Data false positives, indirect calls, tail dispatch, dynamically constructed pointers and external reachability require separate validation.')
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({name:[r['site']+' '+r['mode'] for r in rows if r['target']==hex(addr)] for addr,name in TARGETS.items()},indent=2))
