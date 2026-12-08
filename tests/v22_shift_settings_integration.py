"""Real worker with live atomic RPM setting changes; loopback telemetry only."""
import json,os,subprocess,sys,tempfile,time,shutil
from pathlib import Path
from v22_integration import V22Server

def run(exe,profile,out):
 out.mkdir(parents=True,exist_ok=False);results=[]
 for mode in ('steady','flash'):
  root=Path(tempfile.mkdtemp(prefix='v22-rpm-'));server=V22Server('gears',root);server.start()
  def put(value):
   p=root/'new';p.write_text(value);p.replace(root/'shift-rpm')
  put('7000\n');(root/'enabled').write_text('on\n')
  try:
   env=dict(os.environ,SUPRA_V22_SHIFT_RPM_FILE=str(root/'shift-rpm'),SUPRA_V2_SHIFT_MODE=mode,SUPRA_V22_SHIFT_ENABLED_FILE=str(root/'enabled'),SUPRA_V2_BOOST_ERRORS=str(root/'boost-errors'))
   with (root/'stdout').open('wb') as so,(root/'stderr').open('wb') as se:
    p=subprocess.Popen([str(exe),'--parked-v2-wide-combined-candidate',str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','5',str(root/'journal')],env=env,stdout=so,stderr=se)
    changes=[]
    for value in ('6500\n','6400\n','off','on','invalid\n','6600\n'):
     time.sleep(.6)
     if value in ('off','on'):
      q=root/'enable-new';q.write_text(value+'\n');q.replace(root/'enabled')
     else:put(value)
     changes.append(dict(value=value,host_monotonic_ns=time.monotonic_ns()))
    assert p.wait(timeout=5)==0
   rows=[json.loads(l) for l in (root/'journal').read_text().splitlines()];frames=[r for r in rows if r.get('shift_setting')]
   uploads=[];current=None
   for row in rows:
    if row.get('shift_setting'):current=row
    if row.get('method')==3:assert current is not None;uploads.append(current)
   assert len(uploads)==len(server.images),(len(uploads),len(server.images))
   assert {r['threshold_rpm'] for r in frames}=={7000,6500,6400,6600}
   assert all(r['active']==(r['enabled'] and r['observed_rpm']>=r['threshold_rpm']) for r in frames)
   by={};previous=False;phase_onsets=[]
   for i,(r,b) in enumerate(zip(uploads,server.images)):
    # Native channel-swap encoding yields R,G,B in the decoder output.
    red=b[(3*230+220)*4];assert red in (0,30,255),red
    if not r['enabled']:assert red==0
    elif not r['active']:assert red==30
    if mode=='steady' and r['active'] and r['enabled']:assert red==255
    if r['active'] and r['enabled'] and not previous:assert red==255;phase_onsets.append(i)
    previous=r['active'] and r['enabled'];by.setdefault(r['threshold_rpm'],set()).add(red)
    (root/f'upload-{i:03}.bgra').write_bytes(b)
   if mode=='flash':assert by[6400]=={0,30,255} and by[6500]=={30,255}
   assert json.loads((root/'stdout').read_text())['cleanup_verified'] and not server.errors and not server.resources
   (root/'changes.json').write_text(json.dumps(changes,indent=2));results.append(dict(mode=mode,frames=len(frames),thresholds=sorted(by),first_active_frames_on=phase_onsets,cleanup=True,all_uploaded_shift_pixels_matched=True))
  finally:
   server.close();shutil.copytree(root,out/mode)
 (out/'results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))
if __name__=='__main__':run(*(Path(x).resolve() for x in sys.argv[1:4]))
