// Bounded, separate experiment owner. No network access or installed-file writes.
// A forced exit is UNCERTAIN, never evidence of native graphics cleanup.
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <sys/select.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <errno.h>
#include <time.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <string>
#include "worker_outcome.hpp"
static volatile sig_atomic_t requested=0;
static void halt(int){requested=1;}
static unsigned long long ms(){timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))return 0;return (unsigned long long)t.tv_sec*1000+t.tv_nsec/1000000;}
static bool absent(const std::string&p){struct stat s;return lstat(p.c_str(),&s)&&errno==ENOENT;}
static bool directory(const std::string&p){struct stat s;return !lstat(p.c_str(),&s)&&S_ISDIR(s.st_mode)&&s.st_uid==geteuid()&&!(s.st_mode&077);}
static std::string read(const std::string&p){
 struct stat s;if(lstat(p.c_str(),&s)||!S_ISREG(s.st_mode)||s.st_uid!=geteuid()||s.st_size<0||s.st_size>16384)return "";
 int f=open(p.c_str(),O_RDONLY|O_NONBLOCK);if(f<0)return "";
 // QNX 6.5 does not expose O_NOFOLLOW. Compare the opened object with lstat
 // and reject substitutions, nonregular files and size changes explicitly.
 struct stat opened;if(fstat(f,&opened)||!S_ISREG(opened.st_mode)||opened.st_dev!=s.st_dev||opened.st_ino!=s.st_ino||opened.st_size!=s.st_size){close(f);return "";}
 std::string b;char c[1024];ssize_t n;
 while((n=::read(f,c,sizeof(c)))>0){b.append(c,n);if(b.size()>16384){b.clear();break;}}
 close(f);return n<0?"":b;
}
static bool writeall(int f,const char*p,size_t n){while(n){ssize_t k=write(f,p,n);if(k<0&&errno==EINTR)continue;if(k<=0)return false;p+=k;n-=k;}return true;}
static int exclusive(const std::string&p){return open(p.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);}
static bool event(int f,const char*k,pid_t pid){char b[256];int n=snprintf(b,sizeof(b),"{\"event\":\"%s\",\"monotonic_ms\":%llu,\"pid\":%ld}\n",k,ms(),(long)pid);
#ifdef SUPRA_TRIAL_NATIVE_TRACE
 fprintf(stderr,"DUAL_TRIAL_GUARD_EVENT %s pid=%ld ms=%llu\n",k,(long)pid,ms());
#endif
 return n>0&&n<(int)sizeof(b)&&writeall(f,b,n);}
int main(int argc,char**argv){
 if(argc!=5){fprintf(stderr,"usage: trial-guard PRIVATE_TRIAL_ROOT FRESH_STATE INTERFACE SECONDS\nNo installed HUD files are changed. Not a car-readiness declaration.\n");return 64;}
 std::string root=argv[1],state=argv[2],prefix="/tmp/supra-dual-trial-";
 if(root.compare(0,prefix.size(),prefix)||root.size()!=prefix.size()+16)return 64;
 for(size_t i=prefix.size();i<root.size();++i)if(!strchr("0123456789abcdef",root[i]))return 64;
 char*end=0;unsigned long seconds=strtoul(argv[4],&end,10);
 unsigned minSeconds=30,grace=8000;
#ifdef SUPRA_TRIAL_HOST_TEST
 minSeconds=1;grace=1000;
 if(state!=root+"/state"||strcmp(argv[3],"test-only"))return 64;
#else
 if(state!="/tmp/supra-hud-v1"||strcmp(argv[3],"vlan73"))return 64;
#endif
 if(!*argv[4]||*end||seconds<minSeconds||seconds>120||!directory(root)||!directory(root+"/release")||!absent(state))return 64;
 if(!absent(root+"/stop"))return 64;
 // mkdir/O_EXCL establish one owner and refuse stale or repeated execution.
 if(mkdir((root+"/guard").c_str(),0700))return 65;
 int events=exclusive(root+"/guard/events.jsonl"),result=exclusive(root+"/guard/result.json"),out=exclusive(root+"/guard/resident.stdout"),err=exclusive(root+"/guard/resident.stderr");
 if(events<0||result<0||out<0||err<0)return 74;
 int p[2];if(pipe(p))return 74;
 signal(SIGPIPE,SIG_IGN);signal(SIGINT,halt);signal(SIGTERM,halt);signal(SIGHUP,halt);
 long limit=sysconf(_SC_OPEN_MAX);if(limit<4||limit>1048576)return 74;
 unsigned long long start=ms();if(!start)return 74;
 std::string exe=root+"/release/supra-resident-qnx";
 // In particular, never inherit the factory application's preload or the
 // installed minimal/metric preference defaults into this temporary process.
 unsetenv("LD_PRELOAD");
 setenv("SUPRA_V24_DISPLAY_FILE",(root+"/release/display-profile").c_str(),1);
 setenv("SUPRA_MINIMAL_FILE",(root+"/release/minimal-display").c_str(),1);
 pid_t child=fork();if(child<0)return 74;
 if(!child){
  close(p[0]);if(setsid()!=getpid())_exit(126);
  char ok='S';if(!writeall(p[1],&ok,1))_exit(126);close(p[1]);
  int input=open("/dev/null",O_RDONLY);if(input<0||dup2(input,0)!=0||dup2(out,1)!=1||dup2(err,2)!=2)_exit(126);
  for(int i=3;i<limit;++i)close(i);
  execl(exe.c_str(),exe.c_str(),(root+"/release").c_str(),state.c_str(),argv[3],(char*)0);_exit(127);
 }
 close(p[1]);close(out);close(err);
 bool evidence=event(events,"child_created",child),session=false,done=false,forced=false,term=false;int status=0;
 unsigned long long termAt=0;
 while(!done){
  if(!session){fd_set f;FD_ZERO(&f);FD_SET(p[0],&f);timeval t={0,0};
   if(select(p[0]+1,&f,0,0,&t)>0){char b=0;session=::read(p[0],&b,1)==1&&b=='S';if(session)evidence=event(events,"owned_session",child)&&evidence;}}
  pid_t got=waitpid(child,&status,WNOHANG);
  if(got==child){done=true;break;}if(got<0&&errno!=EINTR){evidence=false;break;}
  unsigned long long now=ms();if(!now){requested=1;evidence=false;}
  if(!term&&(requested||!absent(root+"/stop")||now-start>=seconds*1000||!evidence)){
   term=true;termAt=now;evidence=event(events,"graceful_stop_requested",child)&&evidence;
   if(kill(child,SIGTERM)&&errno!=ESRCH)evidence=false;
  }
  if(term&&now-termAt>=grace){
   // The direct child is still unreaped. Its acknowledged private session
   // cannot be reused by an unrelated process. Never signal an observed PID
   // from a file or a previously reaped child.
   forced=true;evidence=event(events,"forced_exit_cleanup_unknown",child)&&evidence;
   if(kill(session?-child:child,SIGKILL)&&errno!=ESRCH)evidence=false;
   unsigned long long endKill=ms()+2000;
   while(ms()<endKill){pid_t got=waitpid(child,&status,WNOHANG);if(got==child){done=true;break;}if(got<0&&errno!=EINTR)break;usleep(10000);}
   if(!done)evidence=false;
   break;
  }
  usleep(10000);
 }
 close(p[0]);
 bool groupGone=session&&kill(-child,0)<0&&errno==ESRCH;
 bool clean=done&&!forced&&session&&WIFEXITED(status)&&WEXITSTATUS(status)==0&&groupGone&&
  read(root+"/release/last-resident.status")=="STOPPED\ncleanup_proven=true\n"&&read(state+"/resident.status")=="STOPPED\n"&&
  absent(state+"/factory.sock")&&absent(state+"/active.jsonl.handoff")&&absent(root+"/release/disabled");
 if(!absent(state+"/worker.starts")){supra::WorkerOutcome w=supra::workerOutcome(read(state+"/worker.result"));clean=clean&&w.valid&&w.clean;}
 evidence=event(events,clean?"native_cleanup_recorded":"cleanup_unknown",child)&&evidence;
 clean=clean&&evidence;
 char body[1024];int n=snprintf(body,sizeof(body),"{\"schema\":1,\"elapsed_ms\":%llu,\"limit_seconds\":%lu,\"grace_ms\":%u,\"child_wait_status\":%d,\"owned_session\":%s,\"forced_exit\":%s,\"process_group_gone\":%s,\"native_cleanup_recorded\":%s,\"evidence_complete\":%s,\"automatic_restore\":false,\"physical_display_clear_verified\":false,\"installed_files_changed\":false}\n",ms()-start,seconds,grace,status,session?"true":"false",forced?"true":"false",groupGone?"true":"false",clean?"true":"false",evidence?"true":"false");
 bool saved=n>0&&n<(int)sizeof(body)&&writeall(result,body,n)&&!fsync(result);
 if(fsync(events))saved=false;close(result);close(events);
 return saved&&clean?0:2;
}
