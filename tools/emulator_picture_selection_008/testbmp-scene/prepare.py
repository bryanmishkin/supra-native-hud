"""Controlled emulator-only NAND asset substitution; never changes original runtime."""
import argparse,hashlib,json,struct,zlib,shutil,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
r=a.workspace.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
source=r/'outputs/hud-full-emulator-008/supra-mid';target=out/'work/supra-mid'
shutil.copytree(source,target,ignore=shutil.ignore_patterns('run','out'))
sys.path.insert(0,str(r/'work/supra-native-hud/tools'))
from verify_hud_perf_bitmap_008 import render
assert hashlib.sha256((source/'boot/49800000.bin').read_bytes()[:12870136]).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
original=(source/'5ffe.bin').read_bytes();asset=bytearray(original);rows=[]
strings=struct.unpack_from('<I',asset,0x58)[0];kind,table,base,_=struct.unpack_from('<4I',asset,0xb0);assert kind==7
count=struct.unpack_from('<I',asset,table+4)[0]
for i in range(count):
 namekey,left,right,offset,length=struct.unpack_from('<5I',asset,table+12+i*20)
 at=strings+namekey+2;name=bytes(asset[at:asset.index(0,at)]).decode()
 variant=0 if '#0x5c_' in name and 'hud_TestBmp' in name else 1 if '#0x5d_' in name and 'hud_TestBmp' in name else None
 if variant is None:continue
 at=base+offset;stored,typ,key=struct.unpack_from('<3I',asset,at);assert typ==7 and key==namekey
 raw=zlib.decompress(asset[at+12:at+stored]);assert struct.unpack_from('<II',raw,4)==(408,132)
 im=render(variant);pixels=im.tobytes();custom=raw[:36]+pixels;assert len(custom)==len(raw)
 compressed=zlib.compress(custom,9);assert len(compressed)<=stored-12
 # Preserve record size and all package offsets. Decoder ignores trailing padding.
 asset[at+12:at+stored]=compressed+bytes(stored-12-len(compressed))
 assert zlib.decompress(asset[at+12:at+stored])==custom
 im.save(out/f'expected-{variant}.png')
 rows.append(dict(name=name,variant=variant,offset=at,stored=stored,compressed=len(compressed),rgba_sha256=hashlib.sha256(pixels).hexdigest()))
assert len(rows)==2
(target/'5ffe.bin').write_bytes(asset)
# Load only the checksum function definitions from the established NAND builder.
script=r/'work/hmiemu-reference/hmiemu/setup/g30high_nand.py';text=script.read_text().split("f = open(d + '/' + ASSETS")[0]
sys.argv=[str(script),str(target),'--assets','5ffe.bin','--libs','1','--routines','3AF120,3AF0D6,3B2400'];ns={};exec(compile(text,str(script),'exec'),ns)
nand=bytearray((source/'nand.img').read_bytes());start=struct.unpack_from('<I',(source/'flt.bin').read_bytes(),0x20)[0]
blocks=sorted({o//0x20000 for row in rows for o in range(row['offset'],row['offset']+row['stored'])})
for block in blocks:
 data=bytes(asset[block*0x20000:(block+1)*0x20000]);crc=struct.pack('<I',zlib.crc32(data))
 for page in range(64):
  pg=data[page*2048:(page+1)*2048];at=((start+block)*64+page)*2112
  expected=original[block*0x20000+page*2048:block*0x20000+(page+1)*2048]
  assert nand[at:at+2048]==expected
  oob=bytearray(nand[at+2048:at+2112])
  if page==0:
   assert ns['hamming'](expected[:256])==oob[8:11]
   assert ns['bch'](expected[:512])==oob[0x20:0x28]
  oob[4:8]=crc
  for s in range(4):
   for h in range(2):oob[8+6*s+3*h:11+6*s+3*h]=ns['hamming'](pg[512*s+256*h:512*s+256*h+256])
   oob[0x20+8*s:0x28+8*s]=ns['bch'](pg[512*s:512*s+512])
  nand[at:at+2048]=pg;nand[at+2048:at+2112]=oob
(target/'nand.img').write_bytes(nand)
files=['5ffb.bin','5ffc.bin','5ffd.bin','5ffe.bin','nor.bin','full.bin','k_image.bin','nand.img']
report={'scope':'Emulator asset substitution only. Original runtime unchanged. No external asset delivery claim.','assets':rows,'nand_blocks':blocks,'files':{f:{'source':hashlib.sha256((source/f).read_bytes()).hexdigest(),'experiment':hashlib.sha256((target/f).read_bytes()).hexdigest()} for f in files}}
assert all(v['source']==v['experiment'] for f,v in report['files'].items() if f not in ('5ffe.bin','nand.img'))
(out/'asset-substitution.json').write_text(json.dumps(report,indent=2));print(json.dumps({'prepared':str(out),'assets':rows,'blocks':blocks}))
