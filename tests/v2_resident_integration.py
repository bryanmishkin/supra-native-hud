"""Real resident + real native worker; local fake cluster/RPM only."""
import sys,tempfile,socket,struct,time,subprocess,json,shutil,os
from pathlib import Path
from v2_integration import V2Servers,exact
resident,worker,profile,out=map(Path,sys.argv[1:])
def wait(fn,limit=4):
 end=time.monotonic()+limit
 while time.monotonic()<end:
  if fn():return
  time.sleep(.01)
 raise AssertionError('condition deadline')
def packet(role,method,seq,idle):
 b=struct.pack('>I',100 if role else 200)
 if method==9:
  ident,kind=(101,46) if role else (0x21000000,33)
  payload=struct.pack('>IB',ident,kind)
  payload+=struct.pack('>I',0xffffffff if idle else 109) if role else struct.pack('>IIBQQdI',0xffffffff,0xffffffff,0 if idle else 2,0,0,0.,0xffffffff)
  b+=struct.pack('>IBII',ident,kind,len(payload),3 if role else 2)+payload
 return struct.pack('>HHIHHBBBB',0xb00e if role else 0xb006,method,len(b)+8,1,seq,1,1,0,0)+b
cycles=int(os.environ.get('SUPRA_TEST_CYCLES','6'));soak=float(os.environ.get('SUPRA_TEST_SOAK','0'))
assert 1<=cycles<=1000 and 0<=soak<=3600
results=[]
for failure in (False,True):
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp)/'release';state=Path(tmp)/'state';root.mkdir(mode=0o700)
  shutil.copy(worker,root/'supra-standalone-parked-qnx');shutil.copy(profile,root/'supra-profile.bin');(root/'shift-mode').write_text('flash\n')
  server=V2Servers('positive',Path(tmp)/'trigger');server.expected_pixels=230*36;server.start()
  if os.environ.get('SUPRA_TEST_DASHBOARD')=='1':(root/'dashboard-mode').write_text('off\n')
  proc=subprocess.Popen([str(resident.resolve()),str(root),str(state),'test-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  seq=0
  def command(header,payload=b''):
   with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(4);s.connect(str(state/'factory.sock'));s.sendall(header+payload);return s.recv(64)
  def event(role,method,idle,acknowledge=True):
   global seq
   seq+=1;p=packet(role,method,seq,idle)
   assert command(b'PRE1'+bytes([role,0,0,0]),struct.pack('>I',len(p))+p)==b'CLEAN\n'
   assert not server.resources,'CLEAN preceded resource cleanup'
   assert command(b'TESTREQ1',struct.pack('>I',len(p))+p)==b'OK\n'
   if acknowledge:
    ack=p[:4]+struct.pack('>I',8)+p[8:14]+b'\x80\x00'
    assert command(b'TESTACK1',struct.pack('>I',len(ack))+ack)==b'OK\n'
   return p
  def state_event(role,idle):event(role,9,idle);event(role,4,idle)
  try:
   wait(lambda:(state/'ready').exists());time.sleep(.25);assert not server.uploads
   state_event(0,True);time.sleep(.25);assert not server.uploads
   state_event(1,True)
   if os.environ.get('SUPRA_TEST_DASHBOARD')=='1':
    time.sleep(.4);assert not server.uploads and not json.loads((state/'acceptance.json').read_text())['worker_running']
    temp=root/'dashboard-new';temp.write_text('on\n');temp.replace(root/'dashboard-mode')
    results.append({'case':'saved off on new supervisor startup','no_worker_or_uploads':True})
   wait(lambda:server.uploads>=3)
   if failure:
    server.mode='lost-remove-ack';stdout,stderr=proc.communicate(timeout=8)
    assert proc.returncode==2 and (root/'disabled').exists(),(stdout,stderr)
    result=json.loads((root/'fault-first.json').read_text());assert not json.loads(result['worker.result'])['cleanup_verified']
    results.append({'case':'uncertain cleanup','quarantined':True})
   else:
    if os.environ.get('SUPRA_TEST_DASHBOARD')=='1':
     def setting(value):
      temp=root/'dashboard-mode.test-new';temp.write_text(value+'\n');temp.replace(root/'dashboard-mode')
     starts=int((state/'worker.starts').read_text());setting('off')
     wait(lambda:not server.resources and not json.loads((state/'acceptance.json').read_text())['worker_running'])
     before=server.uploads;time.sleep(.3);assert server.uploads==before and not (root/'disabled').exists()
     state_event(0,False);setting('on');time.sleep(.4);assert server.uploads==before
     state_event(0,True);wait(lambda:server.uploads>before and int((state/'worker.starts').read_text())>starts)
     setting('invalid');wait(lambda:not server.resources and not json.loads((state/'acceptance.json').read_text())['worker_running']);assert not (root/'disabled').exists()
     setting('on');wait(lambda:bool(server.resources));assert not (root/'disabled').exists()
     results.append({'case':'dashboard off/on/invalid preference','clean_withdrawal':True,'factory_priority_preserved':True,'invalid_suppresses_drawing':True,'automatic_return':True})
    for cycle in range(cycles):
     role=1 if cycle%2==0 else 0
     starts=int((state/'worker.starts').read_text());state_event(role,False);before=server.uploads;time.sleep(.35);assert server.uploads==before
     assert json.loads((state/'last-result').read_text())['cleanup_verified']
     event(role,9,True)
     pending=event(role,4,True,acknowledge=False)
     time.sleep(.35);assert server.uploads==before,'Unacknowledged idle permitted drawing'
     ack=pending[:4]+struct.pack('>I',8)+pending[8:14]+b'\x80\x00'
     assert command(b'TESTACK1',struct.pack('>I',len(ack))+ack)==b'OK\n'
     wait(lambda:int((state/'worker.starts').read_text())>starts and server.uploads>before+2)
    # Sustained operation, repeated loss/recovery, and bounded RAM logs.
    soak_start=time.monotonic();soak_starts=int((state/'worker.starts').read_text());soak_uploads=server.uploads
    max_logs={};last_beat=None;last_sample=None;checks=0
    while time.monotonic()-soak_start<soak:
     server.boost_mode='timeout' if int(time.monotonic()-soak_start)%20>=10 else 'positive'
     time.sleep(1)
     assert proc.poll() is None and int((state/'worker.starts').read_text())==soak_starts
     beat=(state/'heartbeat').read_text()
     age=time.clock_gettime(time.CLOCK_MONOTONIC)*1000-int(beat);assert 0<=age<1500,('heartbeat age',age)
     last_beat=beat
     raw=(state/'active.jsonl').read_text();lines=raw.splitlines()
     # Snapshot may end during an in-flight append; only complete lines count.
     if raw and not raw.endswith('\n'):lines=lines[:-1]
     samples=[json.loads(x)['sample_ms'] for x in lines if '"sample_ms"' in x]
     if samples:
      assert last_sample is None or samples[-1]>last_sample
      last_sample=samples[-1]
     for name in ('active.jsonl','active.jsonl.pressure.jsonl'):
      size=(state/name).stat().st_size;max_logs[name]=max(max_logs.get(name,0),size)
      assert size<1048576+16384,(name,size)
     checks+=1
    if soak:
     assert server.uploads>soak_uploads and checks>0
     results.append({'case':'sustained pressure loss/recovery','seconds':time.monotonic()-soak_start,'checks':checks,'worker_restarts':0,'max_log_bytes':max_logs})
    # Lost pressure does not block native RPM or trigger a supervisor restart.
    starts=int((state/'worker.starts').read_text());server.boost_mode='timeout';before=server.uploads;time.sleep(1.2);assert server.uploads>before;assert int((state/'worker.starts').read_text())==starts
    rows=[json.loads(l) for l in (state/'active.jsonl').read_text().splitlines()]
    assert any(r.get('v2_frame') and not r['boost_visible'] for r in rows)
    assert command(b'STOPAPP1')==b'CLEAN\n';proc.communicate(timeout=6);assert proc.returncode==0 and not server.resources
    assert not (root/'disabled').exists();assert not server.errors,server.errors
    results.append({'case':'V2 radio/navigation automatic return','cycles':cycles,'unacknowledged_idle_blocks_drawing':True,'worker_starts':starts,'pressure_failure_keeps_rpm_running':True,'final_cleanup':True})
  except Exception:
   failure_dir=Path(tempfile.mkdtemp(prefix='failed-stress-',dir=str(out.parent)))
   ignore_special=lambda directory,names:[n for n in names if not (Path(directory)/n).is_file() and not (Path(directory)/n).is_dir()]
   shutil.copytree(state,failure_dir/'state',ignore=ignore_special);shutil.copytree(root,failure_dir/'release',ignore=ignore_special)
   print('Preserved failure evidence:',failure_dir)
   for f in state.glob("*"):
    if f.is_file():
     try:print(f.name,f.read_text()[-1500:])
     except (UnicodeDecodeError,OSError):pass
   raise
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=6)
   server.close()
   if os.environ.get('SUPRA_TEST_SAVE_LOGS'):
    saved=Path(os.environ['SUPRA_TEST_SAVE_LOGS'])/('uncertain' if failure else 'normal');saved.mkdir(parents=True,exist_ok=False)
    for parent in (root,state):
     for f in parent.rglob('*'):
      if f.is_file():
       target=saved/parent.name/f.relative_to(parent);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,target)
out.write_text(json.dumps(results,indent=2));print(json.dumps(results))
