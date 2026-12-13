// Emulator-only QNX process-control rehearsal. No sockets, Screen or telemetry.
#define main guard_entry
#define SUPRA_TRIAL_NATIVE_TRACE
#include "trial_guard.cpp"
#undef main
static bool save(const std::string&p,const char*b){int f=exclusive(p);if(f<0)return false;bool ok=writeall(f,b,strlen(b));close(f);return ok;}
static bool copyself(const char*source,const std::string&dest){
 int in=open(source,O_RDONLY),out=exclusive(dest);if(in<0||out<0)return false;char b[4096];ssize_t n;bool ok=true;
 while((n=::read(in,b,sizeof(b)))>0)if(!writeall(out,b,n)){ok=false;break;}
 ok=ok&&n==0&&!fchmod(out,0700);close(in);close(out);return ok;
}
static int failed(const char*stage){printf("DUAL_TRIAL_GUARD_FAILURE stage=%s errno=%d text=%s\nDUAL_TRIAL_GUARD_END passed=0\n",stage,errno,strerror(errno));return 3;}
static int fixture(int argc,char**argv){
 (void)argc;std::string root=argv[1],state=argv[2];if(mkdir(state.c_str(),0700))return 2;
 std::string mode=read(root+"/mode");if(mode=="exit")return 7;
 if(getsid(0)!=getpid()||getpgrp()!=getpid())return 3;
 struct stat s;if(!fstat(127,&s))return 4;
 if(!getenv("SUPRA_MINIMAL_FILE")||std::string(getenv("SUPRA_MINIMAL_FILE"))!=root+"/minimal-display")return 5;
 requested=0;signal(SIGTERM,mode=="hang"?SIG_IGN:halt);
 if(!save(state+"/worker.starts","1\n"))return 6;
 while(!requested)usleep(10000);
 if(!save(state+"/worker.result","{\"reason\":\"signal\",\"frames\":10,\"cleanup_verified\":true,\"factory_activity\":false,\"monitor_unknown\":false,\"automatic_resume\":false,\"shared_instance_preserved\":true}\n"))return 8;
 return save(state+"/resident.status","STOPPED\n")&&save(root+"/last-resident.status","STOPPED\ncleanup_proven=true\n")?0:9;
}
int main(int argc,char**argv){
 if(argc==5)return guard_entry(argc,argv);
 if(argc==4)return fixture(argc,argv);
 if(argc!=1)return 64;
 setvbuf(stdout,0,_IONBF,0);puts("DUAL_TRIAL_GUARD_BEGIN scope=native-QNX-inert-processes-only");
 const char*modes[]={"clean","exit","hang"};bool all=true;
 for(unsigned i=0;i<3;++i){
  printf("DUAL_TRIAL_GUARD_CASE_BEGIN mode=%s ms=%llu\n",modes[i],ms());
  if(!absent("/tmp/supra-hud-v1")){puts("REFUSE_EXISTING_RUNTIME");return 2;}
  char path[100];snprintf(path,sizeof(path),"/tmp/supra-dual-trial-0000000000000c%02u",i);
  std::string root=path;
  if(mkdir(path,0700))return failed("mkdir-trial-root");
  if(mkdir((root+"/release").c_str(),0700))return failed("mkdir-release");
  if(!copyself(argv[0],root+"/release/supra-resident-qnx"))return failed("copy-executable");
  if(!save(root+"/release/mode",modes[i]))return failed("save-mode");
  int f=open("/dev/null",O_RDONLY);if(f<0||dup2(f,127)!=127)return 4;close(f);
  unsigned long long start=ms();pid_t child=fork();if(child<0)return 5;
  // Execute the exact separately built target artifact, not guard_entry in
  // this traced fixture binary. The emulator runner copies and hashes it.
  if(!child){execl("/tmp/supra-dual-guard-qnx","/tmp/supra-dual-guard-qnx",path,"/tmp/supra-hud-v1","vlan73","30",(char*)0);_exit(127);}
  printf("DUAL_TRIAL_GUARD_FORK child=%ld\n",(long)child);
  close(127);int status=0;if(waitpid(child,&status,0)!=child)return 6;
  std::string report=read(root+"/guard/result.json");bool expected=i==0;
  bool good=WIFEXITED(status)&&((WEXITSTATUS(status)==0)==expected)&&report.find(expected?"\"native_cleanup_recorded\":true":"\"native_cleanup_recorded\":false")!=std::string::npos&&ms()-start<43000;
  if(i==2)good=good&&report.find("\"forced_exit\":true")!=std::string::npos;
  printf("DUAL_TRIAL_GUARD_CASE mode=%s passed=%u elapsed_ms=%llu status=%d\n%s",modes[i],unsigned(good),ms()-start,status,report.c_str());all=all&&good;
  if(!absent("/tmp/supra-hud-v1")&&rename("/tmp/supra-hud-v1",(root+"/retained-state").c_str()))return 7;
 }
 printf("DUAL_TRIAL_GUARD_END passed=%u physical_execution=0 native_graphics_cleanup=0\n",unsigned(all));return all?0:2;
}
