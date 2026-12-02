"""Execute the exact008 generic-resource converter and record its payload boundary."""
import argparse, hashlib, json, sys
from pathlib import Path
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
n=Native(b);dst=0x3009000;n.u.mem_write(dst,b'\xa5'*64)
trace=[];writes=[]
n.u.hook_add(UC_HOOK_CODE,lambda u,pc,size,data:trace.append(hex(pc)))
n.u.hook_add(UC_HOOK_MEM_WRITE,lambda u,access,addr,size,value,data:writes.append(dict(address=hex(addr),size=size,value=hex(value))) if dst<=addr<dst+64 else None)
result=n.call(0x2bc4a7,0,dst,0x07000070,7)[0]
assert result==0 and n.word(dst)==0x07000070 and n.word(dst+4)==7
assert bytes(n.u.mem_read(dst+8,56))==b'\xa5'*56
assert '0x2bc576' in trace and not n.intercepts
report=dict(image_sha256=SHA,return_status=result,output=n.u.mem_read(dst,64).hex(),trace=trace,output_writes=writes,intercepts=dict(n.intercepts),payload_decoder_entered=False,scope='Exact native converter with synthetic output structure. Type7 writes only resource ID/type and returns success without reading a payload argument. No socket admission, renderer or cleanup proof is implied here; paired external experiment is separate.')
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
