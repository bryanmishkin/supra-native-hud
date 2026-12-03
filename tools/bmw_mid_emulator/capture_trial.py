from pathlib import Path
import os,sys,json,time,socket,struct,subprocess,threading,re,select,shutil,hashlib
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--family',choices=('g30-mid','supra-mid'),default='g30-mid');parser.add_argument('--root',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--observe',action='store_true');parser.add_argument('--diagnostic-start',action='store_true');parser.add_argument('--diagnostic-apix',action='store_true');parser.add_argument('--diagnostic-hud',action='store_true');parser.add_argument('--embedded-bitmap',action='store_true');parser.add_argument('--alternate-bitmap-id',action='store_true');parser.add_argument('--bitmap-position-refresh',action='store_true');parser.add_argument('--maneuver-type',type=int,choices=(1,3,5),default=1);parser.add_argument('--bitmap-width',type=int,default=277);parser.add_argument('--bitmap-height',type=int,default=160);args=parser.parse_args()
assert not args.diagnostic_hud or args.diagnostic_apix or args.embedded_bitmap
assert not args.embedded_bitmap or (not args.diagnostic_apix and not args.diagnostic_start), 'Embedded OABR test preserves the stock link selector'
assert not (args.alternate_bitmap_id or args.bitmap_position_refresh) or args.embedded_bitmap
assert 1 <= args.bitmap_width <= 460 and 1 <= args.bitmap_height <= 237
diagnostic=args.diagnostic_start or args.diagnostic_apix or args.diagnostic_hud
assert args.family=='g30-mid' or not diagnostic, 'Mid diagnostic addresses cannot be used with Supra'
assert not diagnostic or args.observe, 'diagnostic needs observer'
assert not (args.diagnostic_start and args.diagnostic_apix)
root=args.root.resolve();out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
work=out/'work';fam=work/args.family
source_family=root/('outputs/v3-bmw-mid-paired-2026-12-03/work/g30-mid' if args.family=='g30-mid' else 'outputs/hud-full-emulator-008/supra-mid')
shutil.copytree(source_family,fam,ignore=shutil.ignore_patterns('run','out','state'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
sys.path.insert(0,str(root/'work/hmiemu-reference'))
from hmiemu.probe import load_controls,plan,Message
from hmiemu.ports.endpoints import pack_can
from hmiemu.ports.display_sink import DisplaySink
from hmiemu.ports.someip_gate import ric_string
from hmiemu.ports.pip_picture import frame
from PIL import Image,ImageDraw
sys.path.insert(0,str(root/'work/supra-native-hud/tools'))
from run_corrected_pip_trial import plan as pip_plan
from pip_trial import descriptor,detail,steps as pip_steps,withdrawal
if args.embedded_bitmap:
 from v3_oabr_20261203.hg_bitmap import descriptor as bitmap_descriptor
 from b006_ccp_position import encode as position_body
import inspect
manifest={'runtime_files':{str(p.relative_to(fam)):sha(p) for p in fam.rglob('*') if p.is_file()},'patch_manifest':json.loads((fam/'.setup/image.json').read_text()) if (fam/'.setup/image.json').exists() else {'inherited_runtime':True,'notes':'Existing Supra emulator image includes kernel compatibility changes, function-processor timing/coding and projector stand-ins; no new changes. Exact files hashed.'},'helpers':{},'family':args.family,'embedded_bitmap':args.embedded_bitmap,'bitmap_position_refresh':args.bitmap_position_refresh,'alternate_bitmap_id':args.alternate_bitmap_id,'maneuver_type':args.maneuver_type,'bitmap_dimensions':[args.bitmap_width,args.bitmap_height],'diagnostic_start':args.diagnostic_start,'diagnostic_apix':args.diagnostic_apix,'diagnostic_hud':args.diagnostic_hud,'runner_sha256':sha(__file__),'scope':'Explicit diagnostic native action if requested; otherwise observation only; original firmware preserved; two disclosed upstream compatibility patches in runtime copy.'}
for fn in (plan,Message,DisplaySink,frame,pip_plan,descriptor,pip_steps,withdrawal):
 p=Path(inspect.getfile(fn));manifest['helpers'][str(p)]=sha(p)
manifest['profile']={'path':str(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin'),'sha256':sha(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin'),'contribution':'Imported Supra graph support: current-state thresholds, distance, position, withdrawal. day/69 planner arguments; no claim these are native Mid coding.'}
if args.embedded_bitmap:
 frozen=out/'frozen-helpers';frozen.mkdir()
 for fn in (bitmap_descriptor,position_body):
  source=Path(inspect.getfile(fn));manifest['helpers'][str(source)]=sha(source);shutil.copyfile(source,frozen/source.name)
shutil.copyfile(__file__,out/'runner.py')
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
art=[]
for i,c in enumerate(('red','blue')):
 im=Image.new('RGBA',(args.bitmap_width,args.bitmap_height) if args.embedded_bitmap else (277,160),c);ImageDraw.Draw(im).text((10,60),'V3 '+args.family+' '+str(i),fill='white');art.append(im);im.save(out/('source-'+str(i)+'.png'))
plane=0 if args.diagnostic_hud else 1
(out/'video.raw').write_bytes(frame(art[0],1,plane));frame_id=1;frame_records=[];shots=[]
env=dict(os.environ,PYTHONPATH=str(root/'work/hmiemu-reference'),HMIEMU_QEMU=str(root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3/build-x86/qemu-system-arm'),MINIDIG_CAPTURE=str(out/'video.raw'),MINIDIG_CAPLIVE='1')
if args.embedded_bitmap:
 env.pop('MINIDIG_CAPTURE',None);env.pop('MINIDIG_CAPLIVE',None)
for k in list(env):
 if k.startswith('HMIEMU_DEV_'):env.pop(k)
(out/'gpu-spool').mkdir();env['HMIEMU_DEV_KEEPSPOOL']=str(out/'gpu-spool')
from hmiemu.families.g30_high import statechart
if args.family=='g30-mid':
 app=(fam/'3318_full.bin').read_bytes()[0x398f000:0x4180000]
else:
 app=b'\0'*65536+(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
 assert hashlib.sha256(app[65536:]).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
 statechart.SWITCH_KI=b'Logic_NaviParentHUD.r.L.r1.NaviParentHUD_Off'
chart=statechart.Chart(app)
observer_stop=threading.Event();observations=[];observer=None
if args.observe:
 probe=socket.socket();probe.bind(('127.0.0.1',0));gdbport=probe.getsockname()[1];probe.close()
 wrapper=out/'qemu-observe';real=env['HMIEMU_QEMU']
 wrapper.write_text('#!'+sys.executable+'\nimport os,sys,json\na=sys.argv[1:]\nif "minidig" in a:os.environ["MINIDIG_CAPTURE"]='+repr(str(out/'video.raw'))+'\nif "minidig" in a:a += ["-gdb", "tcp:127.0.0.1:'+str(gdbport)+'", "-S"]\nopen('+repr(str(out/'launches.jsonl'))+',"a").write(json.dumps({"args":a,"environment":{k:v for k,v in os.environ.items() if k.startswith(("MINIDIG_","MINIKSS_"))}})+"\\n")\nos.execv('+repr(real)+',['+repr(real)+']+a)\n');
 if args.embedded_bitmap:
  wrapper.write_text('\n'.join(line for line in wrapper.read_text().splitlines() if 'os.environ["MINIDIG_CAPTURE"]=' not in line)+'\n')
 wrapper.chmod(0o755);env['HMIEMU_QEMU']=str(wrapper)
 def observe():
  from hmiemu.run.qgdb import G as BaseG
  class G(BaseG):
   def cmd(self,command):
    self.send(command);reply=self.recv(5)
    if reply is None:raise TimeoutError(command)
    return reply
  g=None
  try:
   deadline=time.monotonic()+30
   while time.monotonic()<deadline:
    try:g=G(gdbport);break
    except OSError:time.sleep(.1)
   if g is None:raise TimeoutError('no observation port')
   def checked(command):
    reply=g.cmd(command)
    if reply!=b'OK':raise RuntimeError((command,reply))
   points=(0x270a14,0x270a3c,0x270a54,0x270a5c,0x270a84,0x270f88,0x270bfa,0x270dfc,0x1515a2,0x1f72c2,0x200df2,0x270cd2,0x270cc0,0x1f2182)
   if args.embedded_bitmap and args.family=='g30-mid':points=(0x376f0,0x37716,0x3773e,0x36d14,0x36d4c,0xdcfce,0x1f0940,0x470c8)
   if args.family=='supra-mid':points=(0x1a6744,0x427594,0x10e91e,0x10ecb0,0x2b7ecc,0x28f0c2)
   for pc in points:g.cmd('Z1,%x,4'%pc);g.bps.add(pc)
   injected=set();pending=None;saved=None;hook=0x144780;last_snapshot=0;phase_index=0;restore_payload=None;original_coding=None;original_hud_status=None
   while not observer_stop.is_set():
    if diagnostic and pending is None:
     for phase in ('start','stop'):
      if phase not in injected and (out/('diagnostic-'+phase)).exists():
       pending=phase;g.cmd('Z1,%x,4'%hook);g.bps.add(hook);break
    _,hit=g.go(.5)
    if hit and g.regs()[15]==hook and pending:
     if saved is None:
      saved=g.regs();target=0x62c0d if pending=='start' else 0x62c13
      if args.diagnostic_hud:
       target=0x200df3 if phase_index==0 else 0x5ad89
       if phase_index==0:
        restore_payload=g.mem(0x109bfa4,0xc5)
        assert len(restore_payload)==0xc5
        if original_coding is None:
         original_coding=restore_payload;original_hud_status=g.mem(0xdcbb0e,1)
         assert original_hud_status==b'\0'
        payload=bytearray(original_coding)
        if pending=='start':
         payload[0x20]|=4;payload[0x30]|=4
         if not args.embedded_bitmap:payload[0xc3]=0
        checked('M109bfa4,c5:'+payload.hex());checked('P0='+struct.pack('<I',0x109bfa4).hex())
        observations.append({'diagnostic_coding':pending,'before':restore_payload.hex(),'published':payload.hex()})
       else:
        checked('P0='+struct.pack('<I',0x565d22 if pending=='start' else 0x565d1f).hex());checked('P1='+struct.pack('<I',0xd9).hex())
      elif args.diagnostic_apix:
       before=g.mem(0xdcbb11,1)
       if pending=='start' and before!=b'\1':raise RuntimeError(('APIX hypothesis precondition not met',before))
       target=0x5ad89
       checked('P0='+struct.pack('<I',0x565d06 if pending=='start' else 0x565d07).hex());checked('P1='+struct.pack('<I',0xe1).hex())
       observations.append({'diagnostic_link_signal':pending,'before':before.hex(),'expected_after':'00' if pending=='start' else '01'})
      checked('Pe='+struct.pack('<I',hook|1).hex());checked('Pf='+struct.pack('<I',target).hex());continue
     else:
      for n in range(16):checked('P%x=%s'%(n,struct.pack('<I',saved[n]).hex()))
      checked('P19='+struct.pack('<I',saved[16]).hex());g.cmd('z1,%x,4'%hook);g.bps.discard(hook)
      if restore_payload is not None:
       checked('M109bfa4,c5:'+restore_payload.hex());restore_payload=None
      if args.diagnostic_hud and phase_index==0:
       phase_index=1;saved=None;g.cmd('Z1,%x,4'%hook);g.bps.add(hook);continue
      phase_index=0
      observations.append({'diagnostic_action':pending,'completed_ns':time.time_ns()});(out/('diagnostic-'+pending+'-done')).write_text('completed');injected.add(pending);pending=None;saved=None
    if time.monotonic()-last_snapshot>2:
     if args.family=='g30-mid':
      state=g.mem(0x188de88,0x78);snap={'time_ns':time.time_ns(),'state':state.hex(),'buffers':[]}
      active=g.mem(0x82d17c,0xc54);count=1578;pointer_table=0x55ee0c;size_table=0x55fbb0
      wanted=[1,0xd9,0xda,0x1bb,0x1bc,0xe1,0x203,*range(0x110,0x11b)]
      if len(state)==0x78:
       for off in (0,32):
        ptr=struct.unpack_from('<I',state,off)[0]
        if ptr:snap['buffers'].append({'address':hex(ptr),'prefix':g.mem(ptr,96).hex(),'row1':g.mem(ptr+3456,32).hex()})
     else:
      state=g.mem(0xd38b1c,8);snap={'time_ns':time.time_ns(),'capture_request':state.hex(),'buffers':[]}
      active=g.mem(0xd10690,0x493*2);count=0x493;pointer_table=0x51b55c;size_table=0x51cb5c
      wanted=[4,0x126,0x188,0x1c4,0x1ee,0x2bc,*range(0x11c,0x126)]
      for literal in (0x10f00c,0x10f010):
       holder=struct.unpack_from('<I',app,literal)[0];data=g.mem(holder,4)
       if len(data)==4:
        ptr=struct.unpack('<I',data)[0]
        if ptr:snap['buffers'].append({'address':hex(ptr),'prefix':g.mem(ptr,96).hex(),'row1':g.mem(ptr+3456,32).hex()})
     if len(active)==count*2:
      ids=struct.unpack('<%dH'%count,active)
      snap['active_states']=[(n,chart.names_states[n]) for n in ids if n<len(chart.names_states) and any(s in chart.names_states[n] for s in ('Navi','Hud','HUD'))]
     snap['signals']={hex(n):g.mem(struct.unpack_from('<I',app,pointer_table+n*4)[0],struct.unpack_from('<H',app,size_table+n*2)[0]).hex() for n in wanted}
     with (out/'buffer-observation.jsonl').open('a') as f:f.write(json.dumps(snap)+'\n')
     last_snapshot=time.monotonic()
    if hit:
     regs=g.regs();pc=regs[15];r={'time_ns':time.time_ns(),'pc':hex(pc),'regs':regs,'capture_state':g.mem(0x188de88,0x78).hex() if args.family=='g30-mid' else g.mem(0xd38b1c,8).hex(),'stack':g.mem(regs[13],16).hex()};observations.append(r)
     if pc==0x200df2:r['coding_record']=g.mem(regs[0],0xc5).hex()
     if args.embedded_bitmap:
      r['argument_memory']={str(n):g.mem(regs[n],0x180).hex() for n in range(3) if 0x10000<regs[n]<0x20000000}
      if pc==0xdcfce:
       widget=struct.unpack('<I',g.mem(regs[0]+0x20,4))[0];data=g.mem(widget,0x200)
       r['widget']=hex(widget);r['widget_memory']=data.hex()
       if len(data)==0x200:r['expected_dimensions']=[struct.unpack_from('<f',data,0x1fc)[0]-struct.unpack_from('<f',data,0x1e8)[0],struct.unpack_from('<f',data,0x1ec)[0]-struct.unpack_from('<f',data,0x1c4)[0]]
       source=struct.unpack('<I',g.mem(regs[2],4))[0];r['bitmap_pointer']=hex(source)
       if source:r['bitmap_dimensions']=list(struct.unpack('<HH',g.mem(source+0x85150,4)))
     with (out/'native-observation.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
     if sum(x.get('pc')==hex(pc) for x in observations)>20:g.cmd('z1,%x,4'%pc);g.bps.discard(pc)
   for pc in list(g.bps):g.cmd('z1,%x,4'%pc)
   g.cmd('D')
  except BaseException as e:
   observations.append({'observer_error':repr(e)})
   if g:
    try:
     for pc in list(g.bps):g.cmd('z1,%x,4'%pc)
     g.cmd('D')
    except BaseException:pass
  finally:
   if g:g.k.close()
log=(out/'video-run.jsonl').open('w');boot=subprocess.Popen([sys.executable,'-m','hmiemu','run',args.family,'--work',str(work),'--json'],env=env,stdin=subprocess.PIPE,stdout=log,stderr=log)
stop=threading.Event();rows=[];events=[];errors=[];sock=None;sink=None;cancelled=False
try:
 for _ in range(100):
  try:
   ports=json.loads((fam/'run/ports.json').read_text())
   if ports['pid']==boot.pid:break
  except (OSError,ValueError):pass
  time.sleep(.1)
 else:raise RuntimeError('no own ports')
 controls=load_controls(args.family);msgs=[]
 for name,arg in [('ignition','on'),('rpm','3000'),('speed','40')]:
  todo,err=plan(controls,name,[arg]);assert not err
  for m,v in todo:msgs.append([Message(controls,m,v),int(m['id'],16),m.get('cycle_ms',100)/1000,0])
 def feed():
  udp=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
  while not stop.wait(.005):
   now=time.monotonic()
   for m in msgs:
    if now>=m[3]:udp.sendto(pack_can(m[1],m[0].next()),('127.0.0.1',ports['can'][0]['port']));m[3]=now+m[2]
  udp.close()
 th=threading.Thread(target=feed);th.start()
 if args.observe:observer=threading.Thread(target=observe);observer.start()
 deadline=time.monotonic()+70
 while time.monotonic()<deadline:
  if boot.poll() is not None:raise RuntimeError('emulator exited before ready')
  if (fam/'out/cluster.png').exists() and '"event":"frame"' in (out/'video-run.jsonl').read_text():break
  time.sleep(.2)
 else:raise TimeoutError('No observed fresh cluster frame')
 def shot(label,transition=None):
  transition=transition or time.time_ns();deadline=time.monotonic()+4
  while time.monotonic()<deadline:
   if all((fam/'out'/f'{d}.png').exists() and (fam/'out'/f'{d}.png').stat().st_mtime_ns>transition for d in ('hud','cluster')):break
   time.sleep(.1)
  for d in ('hud','cluster'):
   p=fam/'out'/f'{d}.png';fresh=p.exists() and p.stat().st_mtime_ns>transition
   rec={'label':label,'display':d,'transition_ns':transition,'available':fresh,'mtime_ns':p.stat().st_mtime_ns if p.exists() else None}
   if fresh:shutil.copyfile(p,out/f'{label}-{d}.png');rec['sha256']=sha(out/f'{label}-{d}.png')
   shots.append(rec)
 shot('baseline');sink=DisplaySink(ports['someip']['sd_port'],ports['someip']['tcp']['30503'])
 from hmiemu.ports.display_sink import sd_message, sd_entries
 discovery=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);discovery.settimeout(.25);deadline=time.monotonic()+45;offered=False;last_find=0
 try:
  while time.monotonic()<deadline and not offered:
   now=time.monotonic()
   if now-last_find>=2:
    discovery.sendto(sd_message(struct.pack('>BBBBHHB',0,0,0,0,0xb006,0xffff,0xff)+b'\xff\xff\xff'+struct.pack('>I',0xffffffff)),('127.0.0.1',ports['someip']['sd_port']));last_find=now
   try:
    packet=discovery.recv(65536)
    offered=any(t==1 and service==0xb006 and ttl for t,service,ttl in sd_entries(packet))
    if offered:(out/'guidance-offer.json').write_text(json.dumps({'time_ns':time.time_ns(),'packet':packet.hex()}))
   except socket.timeout:pass
 finally:discovery.close()
 assert offered,'No native Guidance service offer'
 sock=socket.create_connection(('127.0.0.1',ports['someip']['tcp']['30502']),timeout=8);sock.settimeout(8);seq=0
 def read(n):
  b=b''
  while len(b)<n:
   x=sock.recv(n-len(b))
   if not x:raise EOFError()
   b+=x
  return b
 def call(m,b):
  global seq
  seq+=1;sock.sendall(struct.pack('>HHIHHBBBB',0xb006,m,len(b)+8,0x5348,seq,1,1,0,0)+b)
  while True:
   h=read(16);length=struct.unpack_from('>I',h,4)[0];assert 8<=length<=65544;r=read(length-8)
   if struct.unpack_from('>H',h,10)[0]!=seq:continue
   assert struct.unpack('>HHIHHBBBB',h)==(0xb006,m,len(r)+8,0x5348,seq,1,1,h[14],h[15]),h.hex()
   assert h[14]==128 or (args.embedded_bitmap and args.family=='supra-mid' and m==3 and h[14]==129),h.hex()
   assert h[15]==0 or (args.embedded_bitmap and args.family=='supra-mid' and m==3),h.hex()
   rows.append(dict(method=m,session=seq,message_type=h[14],rc=h[15],response=r.hex(),request=b.hex(),time_ns=time.time_ns()));return r if h[15]==0 else b'\xff'+bytes([h[15]])+r
 def poll(seconds):
  global frame_id
  end=time.monotonic()+seconds;k=0
  while time.monotonic()<end:
   now=time.monotonic();sink.tick(now)
   for sk in select.select(sink.sockets(),[],[],.05)[0]:events.extend(sink.on_readable(sk,now))
   k+=1
   if args.embedded_bitmap:continue
   frame_id+=1;tmp=out/'video.next';raw=frame(art[(k//10)%2],frame_id,plane);tmp.write_bytes(raw);tmp.replace(out/'video.raw');frame_records.append({'id':frame_id,'plane':plane,'art_index':(k//10)%2,'sha256':hashlib.sha256(raw).hexdigest(),'time_ns':time.time_ns()})
 response=call(1,ric_string('BMW.IC.Guidance')+ric_string('ICGuidanceControl')+ric_string('')+struct.pack('>III',3,3,1))
 packet=struct.pack('>HHIHHBBBB',0xb006,1,len(response)+8,0x5348,1,1,1,128,0)+response
 a=pip_plan(packet,(root/'outputs/hud-receiver-inputs-2026-11-19/supra-profile.bin').read_bytes(),'day',69)
 call(4,struct.pack('>I',200));poll(3)
 if args.embedded_bitmap:a['resource_id']=0x0b000000;a['width']=args.bitmap_width;a['height']=args.bitmap_height
 def position_refresh(clear=False):
  for model_id in (0x1e000000,0x1e000001):
   call(9,position_body(200,model_id,(0,0),0xffffffff if clear else a['resource_id'],0))
 def bitmap_detail():
  body=bytearray(detail(a));body[22]=args.maneuver_type;return bytes(body)
 def upload_bitmap(index):
  if args.alternate_bitmap_id:a['resource_id']=0x0b000000+(len(frame_records)%2)
  payload=bitmap_descriptor(art[index],a['resource_id'])
  result=call(3,payload)
  frame_records.append({'id':len(frame_records)+1,'art_index':index,'sha256':hashlib.sha256(art[index].tobytes()).hexdigest(),'resource_id':a['resource_id'],'wire_sha256':hashlib.sha256(payload).hexdigest(),'time_ns':time.time_ns(),'response':result.hex()})
  return result
 check=struct.pack('>II',200,a['resource_id'])+bytes([11 if args.embedded_bitmap else 2]);assert call(2,check)==b'\0'
 admission=upload_bitmap(0) if args.embedded_bitmap else call(3,descriptor(a))
 if admission!=b'':
  assert call(2,check)==b'\0','Rejected resource unexpectedly present'
  cancelled=True
  raise RuntimeError('Resource admission rejected: '+admission.hex())
 assert call(2,check)==b'\1'
 if args.alternate_bitmap_id:assert call(2,struct.pack('>II',200,0x0b000001)+b'\x0b')==b'\0'
 if args.diagnostic_apix or args.diagnostic_hud:
  transition=time.time_ns()
  (out/'diagnostic-start').write_text('diagnostic coding/projector configuration before model binding; stock OABR retained for bitmap test; not external activation proof')
  poll(3)
  assert (out/'diagnostic-start-done').exists(),'Native configuration call did not return'
  if args.diagnostic_hud:
   poll(8);shot('configured-baseline',transition)
 graph_transition=time.time_ns()
 for method,b in pip_steps(a):
  if args.embedded_bitmap and method==11:b=bitmap_detail()
  if args.bitmap_position_refresh and method==10 and b[8]==15:
   b=bytearray(b);b[23]=1;b=bytes(b) # traced previous_joined, synthetic graph context
  call(method,b)
 if args.bitmap_position_refresh:position_refresh()
 poll(3)
 if args.diagnostic_start:(out/'diagnostic-start').write_text('request diagnostic native action; not external proof')
 transition=graph_transition if args.embedded_bitmap else time.time_ns();poll(12);shot('active-a',transition)
 if args.family=='supra-mid':
  todo,err=plan(controls,'speed',['50']);assert not err
  for m,v in todo:
   for f in msgs:
    if f[1]==int(m['id'],16):f[0]=Message(controls,m,v)
 transition=time.time_ns()
 if args.embedded_bitmap:
  assert upload_bitmap(1)==b''
  call(11,bitmap_detail())
  if args.bitmap_position_refresh:position_refresh()
 poll(8);shot('active-b',transition)
 if args.embedded_bitmap:
  for n in range(4):
   transition=time.time_ns();assert upload_bitmap(n%2)==b'';call(11,bitmap_detail())
   if args.bitmap_position_refresh:position_refresh()
   poll(2);shot('update-'+str(n),transition)
 if args.family=='supra-mid':
  todo,err=plan(controls,'speed',['40']);assert not err
  for m,v in todo:
   for f in msgs:
    if f[1]==int(m['id'],16):f[0]=Message(controls,m,v)
  transition=time.time_ns();poll(4);shot('speed-restored',transition)
 if diagnostic and not args.diagnostic_hud:
  (out/'diagnostic-stop').write_text('request native off action');poll(4)
 transition=time.time_ns()
 for method,b in withdrawal(a):call(method,b)
 if args.bitmap_position_refresh:position_refresh(clear=True)
 for owned_id in ([0x0b000000,0x0b000001] if args.alternate_bitmap_id else [a['resource_id']]):
  assert call(8,struct.pack('>II',200,owned_id))==b''
  assert call(2,struct.pack('>II',200,owned_id)+bytes([11 if args.embedded_bitmap else 2]))==b'\0'
 cancelled=True;poll(3);shot('cleared',transition)
 if args.diagnostic_hud:
  transition=time.time_ns();(out/'diagnostic-stop').write_text('restore original diagnostic coding/projector after owned resource cleanup')
  deadline=time.monotonic()+18;restored=False
  while time.monotonic()<deadline:
   poll(.5);picture=fam/'out/hud.png'
   if (out/'diagnostic-stop-done').exists() and picture.exists() and picture.stat().st_mtime_ns>transition:
    try:
     with Image.open(picture) as im:restored=im.convert('RGB').getbbox() is None
    except OSError:pass
    if restored:break
  assert restored,'Restored coding/status but HUD has not completed its shutdown delay'
  shot('configuration-restored',transition)
except Exception as e:errors.append(repr(e))
finally:
 stop.set()
 if 'th' in globals():th.join(2)
 if sock:sock.close()
 if sink:sink.close()
 observer_stop.set()
 if observer:observer.join(5)
 boot.terminate()
 try:boot.wait(timeout=15)
 except subprocess.TimeoutExpired:boot.kill();boot.wait()
 errors.extend(x['observer_error'] for x in observations if 'observer_error' in x)
 log.close();(out/'video-result.json').write_text(json.dumps(dict(transactions=rows,sink_events=events,errors=errors,cleanup_ack=cancelled,exit=boot.returncode,observations=observations,shots=shots,frame_records=frame_records,allocation=a if 'a' in globals() else None,scope={'family':args.family,'input':'B006 serialized HgBitmapImage upload' if args.embedded_bitmap else 'file-backed modeled CSI, not physical head-unit video transport','debugger':'scheduled native diagnostic publications plus observation' if diagnostic else 'read-only observation' if args.observe else 'none','application_code_unchanged':True,'inherited_emulator_adaptations':'See manifest and launch environment; this is not a physical stock configuration claim.'}),indent=2));print(json.dumps(dict(calls=len(rows),events=events,errors=errors,cleanup=cancelled)))
