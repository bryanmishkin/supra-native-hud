#!/usr/bin/env python3
"""Actual worker + inert child; loopback receiver records resource ownership."""
import argparse,json,os,signal,struct,subprocess,tempfile,time,shutil
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact
from ric_rle32 import decode_bgra
class Peer(V22Server):
 def ric(self,c):
  while not self.stop:
   h=exact(c,16);svc,m,n,client,seq,pv,iv,k,rc=struct.unpack('>HHIHHBBBB',h);b=exact(c,n-8);self.requests.append((m,b));assert (svc,client,pv,iv,k,rc)==(0xb006,0x5348,1,1,0,0);assert m not in (1,7);answer=b''
   rid=int.from_bytes(b[4:8],'big') if len(b)>=8 else 0
   if m==2:answer=bytes([rid in self.resources])
   elif m==3:
    assert rid not in self.resources
    if rid==0x02000004:assert b[8]==2;self.resources[rid]=b'owned-cluster-descriptor'
    else:self.resources[rid]=decode_bgra(b[30:],230*36);self.uploads+=1
   elif m==8:assert rid in self.resources;del self.resources[rid]
   c.sendall(struct.pack('>HHIHHBBBB',svc,m,len(answer)+8,client,seq,1,1,128,0)+answer)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('worker','helper','profile','output'):p.add_argument('--'+n,type=lambda s:Path(s).resolve(),required=True)
 a=p.parse_args();a.output.mkdir(exist_ok=False);results=[]
 for mode in ('normal','hang'):
  root=Path(tempfile.mkdtemp(prefix='dual-owned-'));(root/'cluster').write_text('SUPRA-CLUSTER-1\nmode=1\nlayout=0\nslots=0,1,2,3\n');(root/'cluster').chmod(0o600)
  env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')};env.update(SUPRA_CLUSTER_DISPLAY_FILE=str(root/'cluster'),SUPRA_CLUSTER_PRODUCER=str(a.helper),DUAL_CHILD_CASE=mode)
  peer=Peer('gears',root);proc=None;child=None
  try:
   peer.start();proc=subprocess.Popen([str(a.worker),'--parked-v2-wide-combined-candidate',str(a.profile),*(['127.0.0.1']*3),'test-only','1',str(root/'journal')],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
   end=time.monotonic()+10
   while proc.poll() is None and time.monotonic()<end:time.sleep(.01)
   assert proc.poll() is not None,'worker failed bounded exit'
   rows=[json.loads(x) for x in (root/'journal').read_text().splitlines()];child=next(x['cluster_process'] for x in rows if 'cluster_process' in x)
   if mode=='hang':
    assert os.getpgid(child)==proc.pid;os.kill(child,0)
    assert 0x02000004 in peer.resources
    assert not any(m==8 and int.from_bytes(b[4:8],'big')==0x02000004 for m,b in peer.requests)
    os.kill(child,signal.SIGKILL);child=None
   stdout,stderr=proc.communicate(timeout=5);result=json.loads(stdout);assert result['cleanup_verified']==(mode=='normal');assert not peer.errors,peer.errors
   if mode=='normal':assert not peer.resources
   (root/'stdout').write_bytes(stdout);(root/'stderr').write_bytes(stderr);results.append(dict(case=mode,outcome=result,cluster_resource_retained=0x02000004 in peer.resources,requests=len(peer.requests),passed=True))
  finally:
   if proc and proc.poll() is None:proc.terminate();proc.wait(timeout=5)
   if child and mode=='hang':
    try:
     if os.getpgid(child)==proc.pid:os.kill(child,signal.SIGKILL)
    except ProcessLookupError:pass
   peer.close();shutil.copytree(root,a.output/mode,ignore=shutil.ignore_patterns('*.handoff'));shutil.rmtree(root)
   (a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n')
 print(json.dumps(results))
if __name__=='__main__':main()
