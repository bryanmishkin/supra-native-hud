#!/usr/bin/env python3
"""Real host processes test guard ownership and bounds, not native rendering."""
import argparse, hashlib, json, os, signal, subprocess, sys, time, uuid
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
out=a.output.resolve();out.mkdir(exist_ok=False);repo=Path(__file__).resolve().parents[2]
argv=['c++','-std=c++98','-Wall','-Wextra','-Werror','-O2','-DSUPRA_TRIAL_HOST_TEST','-Isrc','tools/dual_display_20261212/trial_guard.cpp','-o',str(out/'guard')]
with (out/'build.log').open('w') as f:subprocess.run(argv,cwd=repo,stdout=f,stderr=subprocess.STDOUT,check=True)
fixture='''#!PYTHON
import json,os,signal,sys,time
from pathlib import Path
release,state,iface=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
mode=(release/'mode').read_text();state.mkdir(mode=0o700)
if mode=='exit':sys.exit(7)
if mode=='hang':signal.signal(signal.SIGTERM,signal.SIG_IGN)
else:signal.signal(signal.SIGTERM,lambda *_:globals().update(stop=True))
stop=False
assert os.environ['SUPRA_MINIMAL_FILE']==str(release/'minimal-display')
assert os.environ['SUPRA_V24_DISPLAY_FILE']==str(release/'display-profile')
assert 'LD_PRELOAD' not in os.environ
assert os.getsid(0)==os.getpid() and os.getpgrp()==os.getpid()
try:os.fstat(127);raise AssertionError('leaked descriptor')
except OSError:pass
(state/'observed.json').write_text(json.dumps(dict(argv=sys.argv,pid=os.getpid(),session=os.getsid(0))))
(state/'worker.starts').write_text('1\\n')
if mode=='startup':sys.exit(127)
while not stop:time.sleep(.01)
record=dict(reason='signal',frames=10,cleanup_verified=mode!='unclean',factory_activity=False,monitor_unknown=False,automatic_resume=False,shared_instance_preserved=True)
(state/'worker.result').write_text(json.dumps(record,separators=(',',':'))+'\\n')
if mode=='polluted':
 with (state/'worker.result').open('a') as f:f.write('unrelated output\\n')
if mode=='socket':(state/'active.jsonl.handoff').write_text('stale')
(state/'resident.status').write_text('STOPPED\\n')
(release/'last-resident.status').write_text('STOPPED\\ncleanup_proven=true\\n')
'''.replace('PYTHON',sys.executable)
cases=[]
def run(mode,action=None):
 root=Path('/tmp/supra-dual-trial-'+uuid.uuid4().hex[:16]);root.mkdir(mode=0o700);release=root/'release';release.mkdir(mode=0o700)
 (release/'mode').write_text(mode);exe=release/'supra-resident-qnx';exe.write_text(fixture);exe.chmod(0o700)
 if mode=='missing':exe.unlink()
 if mode=='noexec':exe.chmod(0o600)
 if mode=='stale':(root/'guard').mkdir(mode=0o700)
 if mode=='state':(root/'state').mkdir(mode=0o700)
 if mode=='stop':(root/'stop').touch()
 command=[str(out/'guard'),str(root),str(root/'state'),'test-only','1']
 fd=os.open('/dev/null',os.O_RDONLY);os.dup2(fd,127);os.close(fd);os.set_inheritable(127,True)
 started=time.monotonic()
 with (out/(mode+'-'+str(action)+'.stdout')).open('w') as f:
  proc=subprocess.Popen(command,stdout=f,stderr=subprocess.STDOUT,pass_fds=(127,))
  os.close(127)
  if action:
   end=time.monotonic()+3
   while not (root/'state/observed.json').exists() and proc.poll() is None and time.monotonic()<end:time.sleep(.01)
   assert (root/'state/observed.json').exists()
   if action=='signal':proc.send_signal(signal.SIGHUP)
   elif action=='stopfile':(root/'stop').touch()
   elif action=='concurrent':
    second=subprocess.run(command,capture_output=True,timeout=2);assert second.returncode in (64,65)
  proc.wait(timeout=8)
 elapsed=time.monotonic()-started
 f=root/'guard/result.json';result=json.loads(f.read_text()) if f.exists() and f.stat().st_size else None
 expected=mode=='clean';assert (proc.returncode==0)==expected,(mode,proc.returncode,result)
 assert elapsed<5,(mode,elapsed)
 if result:
  assert result['native_cleanup_recorded']==expected
  assert not result['automatic_restore'] and not result['installed_files_changed']
  if mode=='hang':assert result['forced_exit'] and result['process_group_gone']
 cases.append(dict(mode=mode,action=action,elapsed_seconds=elapsed,returncode=proc.returncode,result=result,private_root=str(root)))
 (out/'case-progress.json').write_text(json.dumps(cases,indent=2)+'\n')
 # Preserve all original outputs; no blanket deletion of failed runs.
 dst=out/(mode+'-'+str(action));dst.mkdir()
 for f in root.rglob('*'):
  if f.is_file():d=dst/f.relative_to(root);d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(f.read_bytes())
for mode in ('clean','unclean','polluted','socket','hang','exit','startup','missing','noexec','stale','state','stop'):run(mode)
for action in ('signal','stopfile','concurrent'):run('clean',action)
report=dict(passed=True,cases=cases,build_command=argv,guard_sha256=hashlib.sha256((out/'guard').read_bytes()).hexdigest(),source_sha256=hashlib.sha256((repo/'tools/dual_display_20261212/trial_guard.cpp').read_bytes()).hexdigest(),scope=__doc__)
(out/'result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(passed=True,cases=len(cases))))
