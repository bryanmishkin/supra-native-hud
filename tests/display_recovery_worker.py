"""Actual worker with late-read, STOP, handoff and uncertain-peer controls."""
import argparse,json,os,shutil,signal,socket,subprocess,tempfile,time
from pathlib import Path
from display_recovery_server import DisplayServer
from rpm_resident_recovery import wait,rows

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('worker','profile','out'):p.add_argument('--'+k,type=lambda s:Path(s).resolve(),required=True)
 p.add_argument("--isolated",action="store_true");a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);result=[]
 for case in ('yield','stop','display-lost','display-bad','display-write','display-factory'):
  tmp=Path(tempfile.mkdtemp(prefix='display-r-'));server=DisplayServer('display-header' if case in ('yield','stop') else case,tmp);server.start();proc=None
  try:
   env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')};env.update(SUPRA_TEST_DSI_LOG=str(tmp/'dsi.jsonl'),SUPRA_TEST_FACTORY_TRIGGER=str(server.trigger))
   if a.isolated:
    (tmp/'dsi').mkdir();env.pop('SUPRA_TEST_DSI_LOG');env['SUPRA_TEST_DSI_DIR']=str(tmp/'dsi')
   (tmp/'style').write_text('6\n');env['SUPRA_V23_STYLE_FILE']=str(tmp/'style')
   proc=subprocess.Popen([str(a.worker),'--parked-v2-wide-combined-candidate',str(a.profile),*(['127.0.0.1']*3),'test-only','4',str(tmp/'journal')],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   wait(lambda:server.injected,4);boundary=len(server.requests)
   if case=='yield':
    with socket.socket(socket.AF_UNIX) as c:
     c.settimeout(3);c.connect(str(tmp/'journal.handoff'));c.sendall(b'YIELD1\n');assert c.recv(64)==b'CLEAN\n'
   elif case=='stop':proc.send_signal(signal.SIGTERM)
   stdout,stderr=proc.communicate(timeout=7);(tmp/'stdout').write_bytes(stdout);(tmp/'stderr').write_bytes(stderr);report=json.loads(stdout)
   events=rows(tmp/'journal');notes=[r for r in events if r.get('display_io')]
   if case in ('yield','stop'):
    assert proc.returncode==0 and report['cleanup_verified'] and not server.resources,report
    assert report['reason']==('factory_navigation_request' if case=='yield' else 'signal')
    assert any(r['display_io']=='read_query_resynchronized' for r in notes)
   else:
    assert proc.returncode==2 and not report['cleanup_verified'],report
    assert not [m for m,b in server.requests[boundary:] if m==8 or (m==9 and len(b)==59 and b[30] in (0,5))]
    assert not any(r['display_io']=='read_query_resynchronized' for r in notes)
   assert not server.errors,server.errors
   result.append(dict(case=case,worker=report,display_io=notes,passed=True));print(case,'passed',flush=True)
  finally:
   if proc and proc.poll() is None:proc.terminate();proc.wait(timeout=6)
   server.close();shutil.copytree(tmp,a.out/case,ignore=shutil.ignore_patterns('*.handoff','*.sock'));shutil.rmtree(tmp)
 (a.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
