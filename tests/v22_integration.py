"""Offline real worker, serialized diagnostic replies and captured output pixels."""
import json,os,socket,struct,subprocess,sys,time,tempfile,shutil
from pathlib import Path
from standalone_integration import Servers,exact
class V22Server(Servers):
 def __init__(self,mode,root):
  super().__init__('normal',root/'trigger');self.case=mode;self.expected_pixels=230*36;self.begin=time.monotonic();self.order=[];self.cycle=0;self.connections=0
 def rpm(self,c):
  self.connections+=1
  while not self.stop:self.diagnostic(c)
 def diagnostic(self,c):
  n,kind=struct.unpack('>IH',exact(c,6));q=exact(c,n);assert kind==1 and q[:2]==b'\xf4\x12'
  if q[2:]==b'\x01\x0c':c.sendall(bytes.fromhex('00000006000112f4410c6590'));return
  did=int.from_bytes(q[3:],'big');assert did in (0x4205,0x4201,0x5940);self.order.append(did)
  if did==0x4205:self.cycle+=1
  elapsed=time.monotonic()-self.begin
  if did!=0x5940 and ((self.case=='single-loss' and self.cycle==8) or (self.case=='sustained-loss' and 0.7<elapsed<2.0)):
   time.sleep(.105);return
  if did==0x5940:
   raw=[0x0c,0xc0,0x81,0x82,0x84,0x88,0x90,0xa0][min(7,int(elapsed/.35))]
   if self.case=='invalid-gear':raw=0xff
   if self.case=='transition':raw=0x01
   if self.case=='unverified-neutral':raw=0x03
   if self.case=='gear-loss' and elapsed>.7:time.sleep(.105);return
   body=b'\x12\xf4\x62\x59\x40'+bytes([raw])
   if self.case=='wrong-gear-did':body=b'\x12\xf4\x62\x58\x81\x01'
  else:
   body=b'\x12\xf4\x62'+did.to_bytes(2,'big')+(25600).to_bytes(2,'big')
   if self.case=='pressure-sentinel' and elapsed>.7:body=body[:-2]+b'\xff\xff'
  c.sendall(struct.pack('>IH',len(body),1)+body)
def run(exe,profile,out):
 out.mkdir(exist_ok=False,parents=True);summary=[]
 for mode in ('gears','single-loss','sustained-loss','gear-loss','invalid-gear','transition','unverified-neutral','wrong-gear-did','pressure-sentinel'):
  dest=out/mode;dest.mkdir();root=Path(tempfile.mkdtemp(prefix='v22-'));server=V22Server(mode,root);server.start()
  try:
   env=dict(os.environ,SUPRA_V2_BOOST_ERRORS=str(root/'boost-errors'),SUPRA_V22_TRIP_BASE=str(root/'trip'))
   for suffix in ('.lock','.jsonl','.previous.jsonl'):
    f=root/('trip'+suffix);f.touch();f.chmod(0o600)
   p=subprocess.run([str(exe),'--parked-v2-wide-combined-candidate',str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','4',str(root/'journal')],env=env,capture_output=True,timeout=9)
   (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr)
   def no_duplicates(items):
    d={}
    for k,v in items:
     assert k not in d,('duplicate key',k)
     d[k]=v
    return d
   for line in (root/'trip.jsonl').read_text().splitlines():json.loads(line,object_pairs_hook=no_duplicates)
   result=json.loads(p.stdout);assert p.returncode==0 and result['cleanup_verified'] and not server.resources and not server.errors,(mode,result,p.stderr,server.errors)
   rows=[json.loads(l) for l in (root/'journal').read_text().splitlines()]
   gears=[r for r in rows if r.get('manual_gear')];frames=[r for r in rows if r.get('v2_frame')]
   samples=[r['sample_ms'] for r in rows if 'rpm' in r];gap=max(b-a for a,b in zip(samples,samples[1:]));assert gap<=200,(mode,gap)
   if mode=='gears':assert {r['gear'] for r in gears if r['valid']}=={-1,0,1,2,3,4,5,6};assert len(set(map(bytes,server.images)))>=8
   if mode in ('invalid-gear','transition','unverified-neutral','wrong-gear-did'):assert not any(r['valid'] for r in gears)
   if mode=='gear-loss':assert any(r['valid'] for r in gears) and not gears[-1]['valid'];assert frames[-1]['boost_visible']
   # Initial frame may legitimately precede the first diagnostic cycle.
   if mode=='single-loss':assert all(r['boost_visible'] for r in frames[4:])
   if mode=='sustained-loss':assert any(not r['boost_visible'] for r in frames[8:-5]) and frames[-1]['boost_visible']
   if mode=='pressure-sentinel':assert any(r['boost_visible'] for r in frames[:7]) and not any(r['boost_visible'] for r in frames[12:])
   for r in frames:
    if r['boost_visible']:assert 0<=r['monotonic_ms']-r['absolute_ms']<=301 and 0<=r['monotonic_ms']-r['ambient_ms']<=301
   (root/'request-order.json').write_text(json.dumps(server.order));
   for i,b in enumerate(server.images):(root/f'upload-{i:03}.bgra').write_bytes(b)
   summary.append(dict(case=mode,cleanup=True,max_rpm_gap_ms=gap,frames=len(frames),uploads=len(server.images),gears=sorted({r['gear'] for r in gears if r['valid']})))
  finally:
   server.close()
   for f in root.iterdir():
    if f.is_file():shutil.copyfile(f,dest/f.name)
 (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
if __name__=='__main__':run(*(Path(x).resolve() for x in sys.argv[1:4]))
