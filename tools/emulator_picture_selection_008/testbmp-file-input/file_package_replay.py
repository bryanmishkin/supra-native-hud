"""Native file-stream/package replay with explicit host stdio model; no external endpoint claim."""
from pathlib import Path
import sys,struct,json,hashlib
import argparse
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--workspace',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--variant',type=int,choices=(0,1),default=0)
a=ap.parse_args();root=a.workspace.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
from verify_hud_asset_package_008 import Native,make_package,NAME,SHA
from verify_hud_perf_bitmap_008 import render
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_LR,UC_ARM_REG_PC
class FileNative(Native):
 def __init__(self,code,files):
  self.files=files;self.handles={};self.calls=[];super().__init__(code)
  self.words(0xcc9a3c,0x395348,0x394cb0,0x394914,0x394bac,0x394adc,0x395a58)
 def cstr(self,p):return bytes(self.u.mem_read(p,512)).split(b'\0',1)[0].decode()
 def hook(self,u,a,size,data):
  if a not in (0x395348,0x394cb0,0x394bac,0x394adc,0x395a58):return super().hook(u,a,size,data)
  r=[u.reg_read(x) for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
  row={'stdio':hex(a),'args':[hex(x) for x in r]};ret=0
  if a==0x395348:
   path=self.cstr(r[0]);mode=self.cstr(r[1]);row.update(path=path,mode=mode)
   assert mode=='rb'
   if path in self.files:
    ret=0x3008000+len(self.handles)*16;self.handles[ret]=[self.files[path],0]
  elif a==0x394cb0:
   data,pos=self.handles[r[3]];b=data[pos:pos+r[1]*r[2]]
   if b:u.mem_write(r[0],b)
   self.handles[r[3]][1]+=len(b);ret=len(b)//r[1] if r[1] else 0
  elif a==0x394bac:
   data,pos=self.handles[r[0]];off=struct.unpack('<i',struct.pack('<I',r[1]))[0]
   pos=(0,pos,len(data))[r[2]]+off
   if pos<0:ret=0xffffffff
   else:self.handles[r[0]][1]=pos
  elif a==0x394adc:ret=self.handles[r[0]][1]
  elif a==0x395a58:del self.handles[r[0]]
  row['return']=ret;self.calls.append(row);u.reg_write(UC_ARM_REG_R0,ret);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
code=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
im=render(a.variant)
package,raw,pixels=make_package(a.variant,im.tobytes())
(out/'file-input.ce51').write_bytes(package)
n=FileNative(code,{'/offline/performance.ce51':package})
manager,owner,name,stream,path=0xd12a80,0x3009000,0x3003000,0x3001000,0x3002000
n.words(0xd0e368,1);n.words(manager,0,owner,0,8,0x300a000)
n.u.mem_write(name,NAME+b'\0');n.u.mem_write(path,b'/offline/performance.ce51\0')
n.call(0x2fa030,stream,path)
n.call(0x2e5bf8,manager,owner,stream)
assert n.word(manager+8)==1
payload,descriptor=n.call(0x2e5b10,manager,3,name)
assert payload and descriptor
assert bytes(n.u.mem_read(payload+12,len(raw)))==raw
provider=0x29ce6c8
n.words(provider+0x1c,0xabf634);n.words(provider+0x98,3,manager)
handle,_=n.call(0x2e9de4,provider,name);assert handle
assert n.word(handle+0x18)==408 and n.word(handle+0x1c)==132
actual=bytes(n.u.mem_read(n.word(handle+0x14),len(pixels)));assert actual==pixels
from PIL import Image
Image.frombytes('RGBA',(408,132),actual).save(out/'native-file-decoded-perf.png')
assert n.call(0x2e9dec,provider,name,1)[0]==handle
n.call(0x2e5c88,manager,owner,stream)
assert n.word(manager+8)==0
assert n.call(0x2e5b10,manager,3,name)==(0,0)
n.call(0x2fa160,stream)
assert n.word(stream+8)==0 and not n.handles
n.u.mem_write(path,b'/offline/missing.ce51\0');n.call(0x2fa030,stream+0x100,path)
assert n.call(0x2fa0e0,stream+0x100)[0]==0
report={'passed':True,'dimensions':[408,132],'native_constructor_open_read_seek_package_lookup_decompression_removal':True,'native_bitmap_constructor_exact_pixels':True,'native_provider_cache_evicted':True,'custom_rgba_sha256':hashlib.sha256(pixels).hexdigest(),'handles_empty_after_close':not n.handles,'missing_file_open_returns_false':True,'stdio_calls':n.calls,'external_upload_proven':False,'external_selection_proven':False,'limits':'Native file-stream and package code executed unchanged in Unicorn. Host stdio substitutes five C-library calls; no receiver VFS server execution or external wire input is claimed. Synthetic manager owner and empty caches; allocator/TLS/mutex fixtures inherited. This demonstrates format compatibility, not an upload/select command or car readiness.'}
(out/'file-package-replay.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='stdio_calls'},indent=2))
