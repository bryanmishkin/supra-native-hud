"""Combined wide worker with real socket pressure fixtures and factory feed stub."""
import os,json,signal,socket,subprocess,sys,tempfile,time,statistics,threading
from pathlib import Path
from v2_integration import V2Servers,exact
exe,profile,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=False);results=[]
for mode in ('paired','positive','vacuum','timeout','partial','slow-pair','drop-recover','signal','yield','gear-stale','ramp','menu-file'):
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp);server=V2Servers(mode if mode not in ('signal','yield','gear-stale','ramp','menu-file') else 'positive',root/'trigger');server.expected_pixels=230*36;server.start()
  env=dict(os.environ)
  if mode=='gear-stale':env['SUPRA_TEST_GEAR_STALE']='1'
  if mode=='ramp':env['SUPRA_TEST_RPM_RAMP']='1'
  setting_thread=None
  if mode=='menu-file':
   setting=root/'shift-mode';setting.write_text('steady\n');env['SUPRA_V2_SHIFT_MODE_FILE']=str(setting)
   def change_mode():
    time.sleep(.5);temp=setting.with_suffix('.new');temp.write_text('flash\n');temp.replace(setting)
    time.sleep(.7);temp.write_text('steady\n');temp.replace(setting)
   setting_thread=threading.Thread(target=change_mode,daemon=True);setting_thread.start()
  try:
   proc=subprocess.Popen([str(exe.resolve()),'--parked-v2-wide-combined-candidate',str(profile.resolve()),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','4' if mode=='drop-recover' else '2',str(root/'journal')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   if mode in ('signal','yield'):
    deadline=time.monotonic()+3
    while server.pressures<2 and time.monotonic()<deadline:time.sleep(.01)
    assert server.pressures>=2
    time.sleep(.2)
    if mode=='signal':proc.send_signal(signal.SIGTERM)
    else:
     with socket.socket(socket.AF_UNIX) as c:
      c.settimeout(3);c.connect(str(root/'journal')+'.handoff');c.sendall(b'YIELD1\n');assert exact(c,6)==b'CLEAN\n'
   stdout,stderr=proc.communicate(timeout=8);report=json.loads(stdout)
   assert proc.returncode==0 and report['cleanup_verified'] and not server.errors and not server.resources,(mode,report,stderr,server.errors)
   rows=[json.loads(l) for l in (root/'journal').read_text().splitlines()]
   frames=[r for r in rows if r.get('v2_frame')];assert frames
   gear=[r for r in rows if r.get('factory_gear')];assert gear and all(r['raw']==7 for r in gear)
   if mode in ('timeout','partial'):assert all(not r['boost_visible'] for r in frames)
   elif mode=='drop-recover':
    visible=[r['boost_visible'] for r in frames];assert any(visible) and visible[-1]
    first=visible.index(True);assert False in visible[first:]
   else:assert any(r['boost_visible'] for r in frames)
   if mode in ('positive','ramp','gear-stale'):assert all(abs(r['boost_psi']-14.503774)<.00001 for r in frames if r['boost_visible'])
   if mode=='vacuum':assert all(abs(r['boost_psi']+7.251887)<.00001 for r in frames if r['boost_visible'])
   samples=[r['sample_ms'] for r in rows if 'rpm' in r and 'sample_ms' in r];gaps=[b-a for a,b in zip(samples,samples[1:])]
   if mode not in ('signal','yield'):
    assert len(samples)>=15 and max(gaps)<=200,(mode,samples,gaps)
   if mode=='ramp':assert server.uploads>=15
   # Gear expiry must change only its own nine-pixel-wide top-row box.
   if mode=='gear-stale':
    import numpy as np
    last=np.frombuffer(server.images[-1],dtype=np.uint8).reshape(36,230,4)
    isolated=False
    for raw_image in server.images[:-1]:
     first=np.frombuffer(raw_image,dtype=np.uint8).reshape(36,230,4)
     ys,xs=np.where(np.any(first!=last,axis=2))
     if len(xs) and xs.min()>=201 and xs.max()<210 and ys.min()>=0 and ys.max()<10:isolated=True
    assert isolated,'No isolated fresh-to-stale gear transition'
   if mode=='menu-file':
    import numpy as np
    isolated=False
    for raw in server.images:
     a=np.frombuffer(raw,dtype=np.uint8).reshape(36,230,4)
     for other in server.images:
      b=np.frombuffer(other,dtype=np.uint8).reshape(36,230,4);ys,xs=np.where(np.any(a!=b,axis=2))
      if len(xs) and xs.min()>=215 and xs.max()<229 and ys.min()>=1 and ys.max()<8:isolated=True
    assert isolated,'Settings file did not change only the shift light'
   report.update(case=mode,pressure_requests=server.pressures,uploads=server.uploads,rpm_samples=len(samples),max_rpm_gap_ms=max(gaps) if gaps else None,median_rpm_gap_ms=statistics.median(gaps) if gaps else None)
   results.append(report)
   for suffix in ('','.pressure.jsonl'):(out/(mode+suffix+'.jsonl')).write_bytes((root/('journal'+suffix)).read_bytes())
  finally:
   if setting_thread:setting_thread.join(2)
   server.close()
(out/'summary.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))
