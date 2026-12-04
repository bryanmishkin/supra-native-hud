"""Compiled adapter controls, disclosed synthetic service/owner and OS boundaries.

Not external admission or graphics proof: those require the paired run.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_perf_resource_008 import Resource,SERVICE,APP,CONTROLLER,SHA
from ric_resource import encode_bitmap_body
from ric_rle32 import encode_bgra
from verify_hud_perf_bitmap_008 import render
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--build',type=Path,required=True);a=p.parse_args()
code=a.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
manifest=json.loads((a.build/'patches.json').read_text());n=Resource(code)
for patch in manifest['patches']:n.u.mem_write(int(patch['address'],16),bytes.fromhex(patch['after']))
n.u.mem_map(0xf60000,0x10a0000)
n.u.mem_map(0x2054000,0x1000)
n.words(0x2054718,APP-0xcf078)
n.words(APP,0x61a32c);n.words(APP+0x110,0x3020000,CONTROLLER);n.words(CONTROLLER,0x61af38)
n.words(SERVICE,0x51abcc);n.u.mem_write(SERVICE+0x58,b'\1');n.words(SERVICE+0x5c,100,APP);n.words(SERVICE+0x68,0x3030000)
stride=struct.unpack_from('<I',code,0x2bf800-65536)[0]
for i in range(10):n.words(CONTROLLER+0x49c+i*stride+0x1c,0x14000)
n.words(0xf23a84,SERVICE,SERVICE);n.words(0x4500000+0x88,0x502b80);n.call(0x161e2b)
mb=APP-0xcf078+manifest['mailbox']['offset'];n.words(mb,0x58444233);rows=[]
def mailbox():return dict(zip(manifest['mailbox']['fields'],struct.unpack('<'+'I'*len(manifest['mailbox']['fields']),n.u.mem_read(mb,manifest['mailbox']['header_bytes']))))
def message(method,body,label):
 request=0x4600000;wire=0x4700000
 n.u.mem_write(request,bytes(0x30));n.u.mem_write(wire,bytes(16)+body)
 n.u.mem_write(request,struct.pack('<HH',0xb006,method));n.words(request+12,len(body)+8);n.words(request+24,wire,16)
 end={3:0x163d46,8:0x165fbe}[method]
 for r,v in ((UC_ARM_REG_R0,0x4500000),(UC_ARM_REG_R1,request),(UC_ARM_REG_R2,0),(UC_ARM_REG_SP,0x31fe000),(UC_ARM_REG_LR,0x31ff000)):n.u.reg_write(r,v)
 n.u.emu_start(0x1634cb,end,count=10000000);assert n.u.reg_read(UC_ARM_REG_PC)==end
 rows.append(dict(label=label,mailbox=mailbox(),native_success=n.u.reg_read(UC_ARM_REG_R0)))
 (a.build/'adapter-controls-partial.json').write_text(json.dumps(rows,indent=2)+'\n')
 return rows[-1]
ident=0x01000008;image=render(0);encoded=encode_bgra(image.tobytes('raw','BGRA'))
for label,data,dims in [('valid',encoded,(408,132)),('repeat',encoded,(408,132)),('malformed',b'\xff',(408,132)),('wrong-dimensions',encoded,(132,408))]:
 message(3,encode_bitmap_body(100,ident,1,dims,data),label)
assert mailbox()['accepted']==2 and mailbox()['generation']==2 and mailbox()['rejected']==2,rows
assert bytes(n.u.mem_read(n.word(mb+108),len(encoded)))==encoded
message(8,struct.pack('>II',100,ident),'remove');assert mailbox()['valid']==0 and mailbox()['removed']==1
# The rejected request branches to error-response construction rather than the
# successful-parser return boundary. Test the existing handler rejection itself.
n.words(0x300a000,101,ident,1)
status=n.call(0x1a9be3,SERVICE,0x300a000,0x300a004,0x300a008)[0]
assert status==0x21 and mailbox()['accepted']==2
rows.append(dict(label='wrong-handle decoded-handler boundary',status=status,mailbox=mailbox()))
message(3,encode_bitmap_body(100,ident,1,(408,132),encoded),'replaced');assert mailbox()['accepted']==3 and mailbox()['valid']==1
report=dict(passed=True,scope=__doc__,cases=rows,intercepts=dict(n.intercepts),original_sha256=SHA,component_sha256=manifest['component_sha256'])
(a.build/'adapter-controls.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS compiled callback: accepted/repeated input, malformed/dimension exclusion, removal, reuse, native wrong-handle rejection')
