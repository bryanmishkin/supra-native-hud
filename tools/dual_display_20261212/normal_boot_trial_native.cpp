// Disposable QNX rehearsal of normal-boot containment with inert child logic.
// Fixed production guard paths are supplied only inside the copied emulator.
#include "normal_boot_trial.hpp"
using namespace supra_boot_trial;
static volatile sig_atomic_t childStop=0;
static void childHalt(int){childStop=1;}
static bool put(const std::string&p,const std::string&b){int f=open(p.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(f<0)return false;bool ok=writeall(f,b.data(),b.size());close(f);return ok;}
static int fixture(int argc,char**argv){
 (void)argc;std::string root=argv[1],state=argv[2],mode=read(root+"/mode");
 if(mode=="exit")return 7;
 if(getsid(0)!=getpid()||getpgrp()!=getpid()||fcntl(127,F_GETFD)>=0)return 93;
 signal(SIGTERM,mode=="hang"?SIG_IGN:childHalt);
 if(!put(state+"/worker.starts","1\n"))return 94;
 printf("DUAL_BOOT_TRIAL_CHILD_READY pid=%ld\n",(long)getpid());fflush(stdout);
 while(!childStop)usleep(10000);
 if(!put(state+"/worker.result","{\"reason\":\"signal\",\"frames\":1,\"cleanup_verified\":true,\"factory_activity\":false,\"monitor_unknown\":false,\"automatic_resume\":false,\"shared_instance_preserved\":true}\n"))return 95;
 return put(state+"/resident.status","STOPPED\n")&&put(root+"/last-resident.status","STOPPED\ncleanup_proven=true\n")?0:96;
}
int main(int argc,char**argv){
 setvbuf(stdout,0,_IONBF,0);
 if(argc==4)return enter(argc,argv,fixture);
 if(argc!=1)return 64;
 puts("DUAL_BOOT_TRIAL_BEGIN native_QNX=1 inert_child=1");
 const char*root="/var/opt/supra-hud/v1",*state="/tmp/supra-hud-v1",*modes[]={"clean","exit","hang"};bool all=true;
 for(unsigned i=0;i<3;++i){
  if(!absent(root)||!absent(state)){puts("DUAL_BOOT_TRIAL_REFUSE_EXISTING");return 2;}
  if(mkdir(root,0700)||mkdir(state,0700)){printf("DUAL_BOOT_TRIAL_FAILURE mkdir errno=%d\n",errno);return 2;}
  if(!put(std::string(root)+"/mode",modes[i])||!put(std::string(root)+"/dual-trial-request","SUPRA-DUAL-BOOT-TRIAL-1\n120\n")||!put(std::string(root)+"/enabled","SUPRA-PERSISTENT-1\n"))return 3;
  struct stat before,after;if(stat((std::string(root)+"/enabled").c_str(),&before))return 4;
  int f=open("/dev/null",O_RDONLY);if(f<0||dup2(f,127)!=127)return 5;close(f);
  unsigned long long start=tick();pid_t p=fork();if(p<0)return 6;
  if(!p){execl(argv[0],argv[0],root,state,"vlan73",(char*)0);_exit(127);}
  close(127);int status=0;if(waitpid(p,&status,0)!=p)return 7;
  std::string report=read(std::string(root)+"/dual-trial-evidence/result.json");bool expected=i==0;
  bool ok=WIFEXITED(status)&&((WEXITSTATUS(status)==0)==expected)&&report.find(expected?"\"native_cleanup_recorded\":true":"\"native_cleanup_recorded\":false")!=std::string::npos&&tick()-start<135000;
  if(i==2)ok=ok&&report.find("\"forced_exit\":true")!=std::string::npos;
  ok=ok&&!stat((std::string(root)+"/enabled").c_str(),&after)&&before.st_ino==after.st_ino&&before.st_mtime==after.st_mtime&&read(std::string(root)+"/enabled")=="SUPRA-PERSISTENT-1\n";
  char*args[]={argv[0],const_cast<char*>(root),const_cast<char*>(state),const_cast<char*>("vlan73"),0};ok=ok&&enter(4,args,fixture)==65;
  printf("DUAL_BOOT_TRIAL_CASE mode=%s passed=%u elapsed_ms=%llu status=%d\n%s",modes[i],unsigned(ok),tick()-start,status,report.c_str());all=all&&ok;
  if(rename(state,(std::string(root)+"/retained-state").c_str())||rename(root,(std::string(root)+"-completed-"+modes[i]).c_str()))return 8;
 }
 printf("DUAL_BOOT_TRIAL_END passed=%u physical_execution=0 native_graphics=0\n",unsigned(all));return all?0:2;
}
