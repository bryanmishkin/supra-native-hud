#!/usr/bin/env python3
"""Real independent host processes exercise the exact shared-clock header.

The native clock input is explicit fixture data. No receiver/guest code runs.
"""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
repo=Path(__file__).resolve().parents[2];header=repo/'tools/dual_display_20261212/shared_virtual_clock.h'
source=out/'clock.c';source.write_text('#include <stdint.h>\nstatic int64_t native_clock;\nstatic int64_t cpus_get_virtual_clock(void){return native_clock;}\n'+header.read_text()+r'''
int main(void){
 setvbuf(stdout,0,_IONBF,0);
 long long v;
 while(scanf("%lld",&v)==1){native_clock=v;printf("%lld\n",(long long)supra_virtual_clock_ns());}
 return 0;
}
''')
exe=out/'clock';build=subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra',str(source),'-o',str(exe)],capture_output=True,text=True);(out/'build.stderr').write_text(build.stderr);build.check_returncode()
env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_SHARED_CLOCK')}
r=subprocess.run([str(exe)],input='123\n987\n',text=True,capture_output=True,env=env);assert r.returncode==0 and r.stdout=='123\n987\n'
children=[];results=[]
try:
 for role in ('source','follower'):
  log=(out/(role+'.stderr')).open('w');c=subprocess.Popen([str(exe)],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log,env=dict(env,SUPRA_SHARED_CLOCK=str(out/'clock-page'),SUPRA_SHARED_CLOCK_ROLE=role));log.close();children.append(c)
  c.stdin.write('1000\n');c.stdin.flush();results.append(int(c.stdout.readline()))
 assert results==[1000,0]
 for value in (2000,2000,5000,5000,5100):
  s,f=children;s.stdin.write(str(value)+'\n');s.stdin.flush();assert int(s.stdout.readline())==value
  f.stdin.write('999999\n');f.stdin.flush();observed=int(f.stdout.readline());assert observed==value-1000;results.append(observed)
 for c in children:c.stdin.close();c.wait(timeout=3);assert c.returncode==0
 # An unchanged publisher remains unchanged; follower-local fixture time cannot
 # fabricate progression. Missing source time is not reported as live timing.
 d=dict(passed=True,values=results,independent_processes=True,unchanged_source_preserved=True,follower_local_clock_ignored=True,header_sha256=hashlib.sha256(header.read_bytes()).hexdigest(),physical_rate_qualified=False)
 (out/'result.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d))
finally:
 for c in children:
  if c.poll() is None:c.terminate();c.wait(timeout=3)
