#!/usr/bin/env python3
"""Real process/file rehearsal of the opt-in normal-boot guard, not native factory startup."""
import argparse,hashlib,json,os,signal,subprocess,time,uuid
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);repo=Path(__file__).resolve().parents[2]
source=r'''
#include "tools/dual_display_20261212/normal_boot_trial.hpp"
static volatile sig_atomic_t done=0;
static void stop_child(int){done=1;}
static void put(const std::string&p,const std::string&b){int f=open(p.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(f<0||!supra_boot_trial::writeall(f,b.data(),b.size()))_exit(90);close(f);}
static int child(int argc,char**argv){
 std::string root=argv[1],state=argv[2],mode=supra_boot_trial::read(root+"/mode");(void)argc;
 if(mode=="ordinary"){put(state+"/direct","yes\n");return 0;}
 if(mode=="exit")return 7;
 if(getsid(0)!=getpid()||getpgrp()!=getpid()||fcntl(127,F_GETFD)>=0||strcmp(argv[3],"test-only"))return 93;
 signal(SIGTERM,mode=="hang"?SIG_IGN:stop_child);
 put(state+"/capture-ready","ready\n");put(state+"/worker.starts","1\n");
 while(!done)usleep(10000);
 std::string rec="{\"reason\":\"signal\",\"frames\":1,\"cleanup_verified\":"+std::string(mode=="unclean"?"false":"true")+",\"factory_activity\":false,\"monitor_unknown\":false,\"automatic_resume\":false,\"shared_instance_preserved\":true}\n";
 if(mode=="polluted")rec+="unrelated output\n";
 put(state+"/worker.result",rec);put(state+"/resident.status","STOPPED\n");put(root+"/last-resident.status","STOPPED\ncleanup_proven=true\n");
 if(mode=="socket")put(state+"/factory.sock","stale");return 0;
}
int main(int argc,char**argv){return supra_boot_trial::enter(argc,argv,child);}
'''
(out/'fixture.cpp').write_text(source);command=['c++','-std=c++98','-O2','-Wall','-Wextra','-Werror','-DSUPRA_BOOT_TRIAL_HOST_TEST','-I'+str(repo),'-I'+str(repo/'src'),str(out/'fixture.cpp'),'-o',str(out/'fixture')]
r=subprocess.run(command,capture_output=True,text=True);(out/'build.stdout').write_text(r.stdout);(out/'build.stderr').write_text(r.stderr);r.check_returncode()
cases=[];token=b'SUPRA-DUAL-BOOT-TRIAL-1\n120\n'
for mode in ['ordinary','clean','unclean','polluted','socket','hang','exit','invalid','ready','lock','consumed','concurrent','signal','replay','stale-evidence']:
 root=Path('/tmp/supra-boot-trial-'+uuid.uuid4().hex[:16]);root.mkdir(mode=0o700);state=root/'state';state.mkdir(mode=0o700)
 (root/'mode').write_text('clean' if mode in ['concurrent','signal','replay','stale-evidence'] else mode)
 saved={n:(b'SUPRA-PERSISTENT-1\n' if n=='enabled' else b'unchanged setting\n') for n in ['enabled','display-profile','minimal-display','dashboard-mode','shift-rpm']}
 for n,b in saved.items():(root/n).write_bytes(b)
 identity={n:((root/n).stat().st_ino,(root/n).stat().st_mtime_ns) for n in saved}
 if mode!='ordinary':(root/'dual-trial-request').write_bytes(token if mode!='invalid' else b'bad\n')
 if mode in ['ready','lock']:(state/('ready' if mode=='ready' else 'resident.lock')).write_text('existing')
 if mode=='stale-evidence':(root/'dual-trial-evidence').mkdir(mode=0o700)
 if mode=='consumed':(root/'dual-trial-consumed').write_bytes(token)
 cmd=[str(out/'fixture'),str(root),str(state),'test-only'];fd=os.open('/dev/null',os.O_RDONLY);os.dup2(fd,127);os.close(fd);os.set_inheritable(127,True)
 start=time.monotonic();proc=subprocess.Popen(cmd,pass_fds=(127,),stdout=subprocess.PIPE,stderr=subprocess.PIPE);os.close(127)
 if mode in ['concurrent','signal']:
  end=time.monotonic()+3
  while not (state/'capture-ready').exists() and proc.poll() is None and time.monotonic()<end:time.sleep(.01)
  assert (state/'capture-ready').exists()
  if mode=='concurrent':assert subprocess.run(cmd,capture_output=True,timeout=2).returncode==65
  else:proc.send_signal(signal.SIGHUP)
 stdout,stderr=proc.communicate(timeout=8);elapsed=time.monotonic()-start
 expected=mode in ['ordinary','clean','concurrent','signal','replay'];assert (proc.returncode==0)==expected,(mode,proc.returncode,stderr)
 assert elapsed<5,(mode,elapsed)
 for n,b in saved.items():assert (root/n).read_bytes()==b and identity[n]==((root/n).stat().st_ino,(root/n).stat().st_mtime_ns)
 if mode=='replay':
  fresh=root/'next-state';fresh.mkdir(mode=0o700);assert subprocess.run([cmd[0],str(root),str(fresh),'test-only'],capture_output=True,timeout=2).returncode==65
  assert not (fresh/'capture-ready').exists()
 result=root/'dual-trial-evidence/result.json';j=json.loads(result.read_text()) if result.exists() and result.stat().st_size else None
 if j:assert j['native_cleanup_recorded']==expected and not j['automatic_restore'] and not j['permanent_enable_modified']
 if mode=='stale-evidence':assert not (root/'dual-trial-consumed').exists()
 if mode=='hang':assert j['forced_exit'] and j['process_group_gone']
 cases.append(dict(mode=mode,returncode=proc.returncode,elapsed_seconds=elapsed,result=j,preserved_files=len(saved),private_root=str(root)))
 dest=out/mode;dest.mkdir();(dest/'stdout').write_bytes(stdout);(dest/'stderr').write_bytes(stderr)
 for f in root.rglob('*'):
  if f.is_file():d=dest/f.relative_to(root);d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(f.read_bytes())
 (out/'progress.json').write_text(json.dumps(cases,indent=2)+'\n')
report=dict(passed=True,cases=cases,command=command,source_sha256=hashlib.sha256((repo/'tools/dual_display_20261212/normal_boot_trial.hpp').read_bytes()).hexdigest(),scope=__doc__)
(out/'result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(passed=True,cases=len(cases))))
