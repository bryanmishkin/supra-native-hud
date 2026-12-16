#!/usr/bin/env python3
"""Original boot-gate source plus actual guard, with inert host-only boundaries.

No pcap, native factory application, Screen or vehicle service is executed.
The host-only guard selector uses test-only in place of recorded vlan73; its
one-second deadline is a fixture. Production guard remains 120 seconds.
"""
import argparse,json,os,signal,subprocess,time,uuid,hashlib
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);repo=Path(__file__).resolve().parents[2]
source=r'''
#include "tools/dual_display_20261212/normal_boot_trial.hpp"
#include <sys/socket.h>
#include <sys/un.h>
static volatile sig_atomic_t done;static void halt(int){done=1;}
static bool put(const std::string&p,const std::string&b){int f=open(p.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(f<0)return false;bool ok=supra_boot_trial::writeall(f,b.data(),b.size());close(f);return ok;}
static int child(int argc,char**argv){
 (void)argc;std::string root=argv[1],state=argv[2];std::string mode=supra_boot_trial::read(root+"/mode");if(mode=="exit")return 7;
 signal(SIGTERM,halt);int fd=-1;
 if(mode=="clean"){
  fd=socket(AF_UNIX,SOCK_STREAM,0);sockaddr_un s;memset(&s,0,sizeof(s));s.sun_family=AF_UNIX;std::string path=state+"/factory.sock";if(path.size()>=sizeof(s.sun_path))return 9;strcpy(s.sun_path,path.c_str());if(bind(fd,(sockaddr*)&s,sizeof(s))||listen(fd,2))return 10;
  char b[96];snprintf(b,sizeof(b),"%llu\n",supra_boot_trial::tick());if(!put(state+"/ready-at",b)||!put(state+"/ready","CAPTURE_READY\n"))return 11;
 }
 while(!done)usleep(10000);
 if(fd>=0){close(fd);unlink((state+"/factory.sock").c_str());}
 return put(state+"/resident.status","STOPPED\n")&&put(root+"/last-resident.status","STOPPED\ncleanup_proven=true\n")?0:12;
}
int main(int argc,char**argv){
 if(argc!=4||strcmp(argv[3],"vlan73"))return 64;
 if(!put(std::string(argv[2])+"/original-interface",std::string(argv[3])+"\n"))return 65;
 argv[3]=const_cast<char*>("test-only");return supra_boot_trial::enter(argc,argv,child);
}
'''
(out/'resident-fixture.cpp').write_text(source)
binary=out/'resident-fixture';cmd=['c++','-std=c++98','-O2','-Wall','-Wextra','-Werror','-DSUPRA_BOOT_TRIAL_HOST_TEST','-I'+str(repo),'-I'+str(repo/'src'),str(out/'resident-fixture.cpp'),'-o',str(binary)]
r=subprocess.run(cmd,capture_output=True,text=True);(out/'build.json').write_text(json.dumps(dict(argv=cmd,returncode=r.returncode,stderr=r.stderr)));r.check_returncode()
cases=[]
for mode in ['clean','noload','exit','noready','consumed','missing-artifact']:
 root=Path('/tmp/supra-boot-trial-'+uuid.uuid4().hex[:12]);root.mkdir(mode=0o700);state=root/'state';factory=root/'factory';report=root/'factory.json'
 factory.write_text('#!/usr/bin/env python3\nimport json,os,time,sys\nfrom pathlib import Path\nPath('+repr(str(report))+').write_text(json.dumps(dict(pid=os.getpid(),argv=sys.argv[1:],ms=int(time.clock_gettime(time.CLOCK_MONOTONIC)*1000),role=os.getenv("SUPRA_HUD_FACTORY_ROLE"),sentinel=os.getenv("SUPRA_GATE_SENTINEL"),fds=[i for i in range(3,128) if os.path.exists("/dev/fd/"+str(i))])))\n');factory.chmod(0o700)
 for n in ['supra-resident-qnx','supra-standalone-parked-qnx','supra-profile.bin','libsupra-navigation-handoff-experimental.so']:
  (root/n).write_bytes(binary.read_bytes() if n=='supra-resident-qnx' else b'inert fixture');(root/n).chmod(0o700)
 if mode=='noload':(root/'supra-resident-qnx').write_bytes(b'not an executable')
 if mode=='missing-artifact':(root/'supra-profile.bin').unlink()
 (root/'mode').write_text(mode);(root/'enabled').write_bytes(b'SUPRA-PERSISTENT-1\n');enabled=(root/'enabled').stat();(root/'dual-trial-request').write_text('SUPRA-DUAL-BOOT-TRIAL-1\n120\n')
 if mode=='consumed':os.link(root/'dual-trial-request',root/'dual-trial-consumed')
 gate=root/'gate';argv=['cc','-O2','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-DSUPRA_RELEASE="'+str(root)+'"','-DSUPRA_RUNTIME="'+str(state)+'"','-DSUPRA_FACTORY="'+str(factory)+'"',str(repo/'tools/persistent_boot_gate.c'),'-o',str(gate)]
 subprocess.run(argv,capture_output=True,check=True)
 env=dict(os.environ,SUPRA_GATE_SENTINEL='unchanged');env.pop('LD_PRELOAD',None);start=time.monotonic();proc=subprocess.Popen([str(gate),'argument with spaces','--unchanged'],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);stdout,stderr=proc.communicate(timeout=5);elapsed=time.monotonic()-start
 assert proc.returncode==0 and elapsed<4
 j=json.loads(report.read_text());assert j['pid']==proc.pid and j['argv']==['argument with spaces','--unchanged'] and j['sentinel']=='unchanged' and j['fds']==[]
 if mode=='clean':assert j['role']=='nav' and int((state/'ready-at').read_text())<=j['ms'] and elapsed<1
 else:assert j['role'] is None
 if mode in ['clean','noready']:
  end=time.monotonic()+4
  while not (root/'dual-trial-evidence/result.json').stat().st_size and time.monotonic()<end:time.sleep(.02)
  guard=json.loads((root/'dual-trial-evidence/result.json').read_text());assert guard['native_cleanup_recorded']
  assert not (state/'factory.sock').exists()
 after=(root/'enabled').stat();assert (root/'enabled').read_bytes()==b'SUPRA-PERSISTENT-1\n' and (enabled.st_ino,enabled.st_mtime_ns)==(after.st_ino,after.st_mtime_ns)
 case=dict(mode=mode,passed=True,elapsed_seconds=elapsed,factory=j,root=str(root));cases.append(case)
 d=out/mode;d.mkdir();(d/'result.json').write_text(json.dumps(case,indent=2));(d/'stderr').write_bytes(stderr)
 for f in [root/'last-gate-nav.status',state/'original-interface',root/'dual-trial-evidence/result.json']:
  if f.is_file():(d/f.name).write_bytes(f.read_bytes())
(out/'result.json').write_text(json.dumps(dict(passed=True,scope=__doc__,cases=cases,gate_source_sha256=hashlib.sha256((repo/'tools/persistent_boot_gate.c').read_bytes()).hexdigest()),indent=2)+'\n');print(json.dumps(dict(passed=True,cases=len(cases))))
