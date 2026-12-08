"""Kernel-enforced host file-size failure, with real worker and loopback peers."""
import json,os,resource,shutil,signal,subprocess,sys,tempfile
from pathlib import Path
from v22_integration import V22Server
exe,profile,out=map(lambda x:Path(x).resolve(),sys.argv[1:]);out.mkdir(parents=True,exist_ok=False)
root=Path(tempfile.mkdtemp(prefix='v222-log-full-'));server=V22Server('gears',root);server.start()
def limits():
 resource.setrlimit(resource.RLIMIT_FSIZE,(8192,8192));signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
try:
 env=dict(os.environ,SUPRA_V2_SHIFT_MODE='flash',SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
 p=subprocess.run([str(exe),'--parked-v2-wide-combined-candidate',str(profile),*(['127.0.0.1']*3),'test-only','6',str(root/'journal')],env=env,capture_output=True,timeout=12,preexec_fn=limits,restore_signals=False)
 (root/'stdout').write_bytes(p.stdout);(root/'stderr').write_bytes(p.stderr)
 result=json.loads(p.stdout);assert p.returncode==0 and result['cleanup_verified'] and not server.errors and not server.resources,(result,p.stderr,server.errors)
 assert p.stderr.count(b'RAM journal unavailable')==2,p.stderr
 assert server.uploads>35 and server.cycle>45,(server.uploads,server.cycle)
 sizes={n:(root/n).stat().st_size for n in ('journal','journal.pressure.jsonl')};assert max(sizes.values())<=8192
 result.update(uploaded_frames=server.uploads,diagnostic_cycles=server.cycle,journal_bytes=sizes,limit_bytes=8192,coverage_incomplete=True)
 (root/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
finally:
 server.close()
 for f in root.iterdir():
  if f.is_file():shutil.copyfile(f,out/f.name)
