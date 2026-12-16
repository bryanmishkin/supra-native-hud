#ifndef SUPRA_NORMAL_BOOT_TRIAL_HPP
#define SUPRA_NORMAL_BOOT_TRIAL_HPP
// Opt-in bound for our own normal-boot resident. Factory startup files, enabled
// and preferences are untouched. No midstream launch or automatic restoration.
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <sys/statvfs.h>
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
namespace supra_boot_trial {
static volatile sig_atomic_t stopping=0;
static void halt(int){stopping=1;}
static unsigned long long tick(){timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))return 0;return (unsigned long long)t.tv_sec*1000+t.tv_nsec/1000000;}
static bool absent(const std::string&p){struct stat s;return lstat(p.c_str(),&s)&&errno==ENOENT;}
static bool directory(const std::string&p){struct stat s;return !lstat(p.c_str(),&s)&&S_ISDIR(s.st_mode)&&s.st_uid==geteuid()&&!(s.st_mode&0022);}
static std::string read(const std::string&p){
 struct stat s,o;if(lstat(p.c_str(),&s)||!S_ISREG(s.st_mode)||s.st_uid!=geteuid()||(s.st_mode&0022)||s.st_size<0||s.st_size>16384)return "";
 int f=open(p.c_str(),O_RDONLY|O_NONBLOCK);if(f<0)return "";
 if(fstat(f,&o)||!S_ISREG(o.st_mode)||s.st_dev!=o.st_dev||s.st_ino!=o.st_ino||s.st_size!=o.st_size){close(f);return "";}
 char b[1024];ssize_t n;std::string out;while((n=::read(f,b,sizeof(b)))>0){out.append(b,n);if(out.size()>16384){out.clear();break;}}close(f);return n<0?"":out;
}
static bool writeall(int f,const char*p,size_t n){while(n){ssize_t k=write(f,p,n);if(k<0&&errno==EINTR)continue;if(k<=0)return false;p+=k;n-=k;}return true;}
static bool event(int f,const char*name,pid_t child){char b[256];int n=snprintf(b,sizeof(b),"{\"event\":\"%s\",\"monotonic_ms\":%llu,\"guard_pid\":%ld,\"child_pid\":%ld}\n",name,tick(),(long)getpid(),(long)child);return n>0&&n<(int)sizeof(b)&&writeall(f,b,n)&&!fsync(f);}
static int enter(int argc,char**argv,int(*resident)(int,char**)){
 if(argc!=4)return resident(argc,argv);
 std::string root=argv[1],state=argv[2],request=root+"/dual-trial-request",consumed=root+"/dual-trial-consumed";
 if(absent(request)&&absent(consumed))return resident(argc,argv);
 unsigned seconds=120,grace=8000;
#ifdef SUPRA_BOOT_TRIAL_HOST_TEST
 seconds=1;grace=1000;
#endif
#if defined(SUPRA_BOOT_TRIAL_HOST_TEST) || defined(SUPRA_BOOT_TRIAL_HOST_PATHS)
 if(root.compare(0,22,"/tmp/supra-boot-trial-")!=0||strcmp(argv[3],"test-only"))return 64;
#else
 if(root!="/var/opt/supra-hud/v1"||state!="/tmp/supra-hud-v1"||strcmp(argv[3],"vlan73"))return 64;
#endif
 const std::string token="SUPRA-DUAL-BOOT-TRIAL-1\n120\n";
 if(!directory(root)||!directory(state)||!absent(consumed)||read(request)!=token||
    !absent(state+"/resident.lock")||!absent(state+"/ready")||!absent(state+"/factory.sock"))return 65;
 std::string dir=root+"/dual-trial-evidence";
 // Retain prior evidence; refuse before consuming a new token. Reserve includes
 // the three bounded role logs and guard records, not a promise about later I/O.
 struct statvfs space;
 if(!absent(dir)||statvfs(root.c_str(),&space)||
    (unsigned long long)space.f_bavail*space.f_frsize<2*1024*1024)return 65;
 // Atomic persistent claim: another boot cannot repeat an unreviewed trial.
 // Existing factory gates retain their bounded readiness wait and fallback.
 if(link(request.c_str(),consumed.c_str()))return 65;
 int claim=open(consumed.c_str(),O_RDONLY);if(claim<0)return 74;bool durable=!fsync(claim);close(claim);if(!durable)return 74;sync();
 if(mkdir(dir.c_str(),0700))return 65;
 int events=open((dir+"/events.jsonl").c_str(),O_WRONLY|O_CREAT|O_EXCL,0600),result=open((dir+"/result.json").c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);
 if(events<0||result<0)return 74;
 int p[2];if(pipe(p))return 74;long maxfd=sysconf(_SC_OPEN_MAX);if(maxfd<4||maxfd>1048576)return 74;
 signal(SIGPIPE,SIG_IGN);signal(SIGTERM,halt);signal(SIGINT,halt);signal(SIGHUP,halt);
 unsigned long long start=tick();if(!start)return 74;
 pid_t child=fork();if(child<0)return 74;
 if(!child){
  if(setenv("SUPRA_DUAL_EVIDENCE_DIR",dir.c_str(),1))_exit(126);
  close(p[0]);if(setsid()!=getpid())_exit(126);if(!writeall(p[1],"S",1))_exit(126);close(p[1]);
  for(int f=3;f<maxfd;++f)close(f);
  signal(SIGTERM,SIG_DFL);signal(SIGINT,SIG_DFL);signal(SIGHUP,SIG_DFL);
  _exit(resident(argc,argv));
 }
 close(p[1]);bool session=false,done=false,forced=false,term=false,evidence=event(events,"child_created",child);unsigned long long termAt=0;int status=0;
 while(!done){
  if(!session){fd_set f;FD_ZERO(&f);FD_SET(p[0],&f);timeval t={0,0};if(select(p[0]+1,&f,0,0,&t)>0){char b=0;session=::read(p[0],&b,1)==1&&b=='S';if(session)evidence=event(events,"owned_session",child)&&evidence;}}
  pid_t got=waitpid(child,&status,WNOHANG);if(got==child){done=true;break;}if(got<0&&errno!=EINTR){evidence=false;break;}
  unsigned long long now=tick();if(!now){stopping=1;evidence=false;}
  if(!term&&(stopping||now-start>=seconds*1000||!evidence)){term=true;termAt=now;evidence=event(events,"graceful_stop_requested",child)&&evidence;if(kill(child,SIGTERM)&&errno!=ESRCH)evidence=false;}
  if(term&&now-termAt>=grace){forced=true;evidence=event(events,"forced_exit_cleanup_unknown",child)&&evidence;
   if(kill(session?-child:child,SIGKILL)&&errno!=ESRCH)evidence=false;
   unsigned long long end=tick()+2000;while(tick()<end){got=waitpid(child,&status,WNOHANG);if(got==child){done=true;break;}if(got<0&&errno!=EINTR)break;usleep(10000);}break;}
  usleep(10000);
 }
 evidence=event(events,done?"resident_reaped":"resident_wait_unknown",child)&&evidence;
 close(p[0]);bool groupGone=session&&kill(-child,0)<0&&errno==ESRCH;
 bool clean=done&&!forced&&session&&WIFEXITED(status)&&WEXITSTATUS(status)==0&&groupGone&&
  read(root+"/last-resident.status")=="STOPPED\ncleanup_proven=true\n"&&read(state+"/resident.status")=="STOPPED\n"&&
  absent(state+"/factory.sock")&&absent(state+"/active.jsonl.handoff")&&absent(root+"/disabled");
 if(!absent(state+"/worker.starts")){supra::WorkerOutcome w=supra::workerOutcome(read(state+"/worker.result"));clean=clean&&w.valid&&w.clean;}
 evidence=event(events,clean?"native_cleanup_recorded":"cleanup_unknown",child)&&evidence;clean=clean&&evidence;
 char b[768];int n=snprintf(b,sizeof(b),"{\"schema\":1,\"elapsed_ms\":%llu,\"limit_seconds\":%u,\"grace_ms\":%u,\"guard_pid\":%ld,\"child_pid\":%ld,\"wait_status\":%d,\"owned_session\":%s,\"forced_exit\":%s,\"process_group_gone\":%s,\"native_cleanup_recorded\":%s,\"evidence_complete\":%s,\"automatic_restore\":false,\"physical_display_clear_verified\":false,\"permanent_enable_modified\":false,\"request_consumed\":true}\n",tick()-start,seconds,grace,(long)getpid(),(long)child,status,session?"true":"false",forced?"true":"false",groupGone?"true":"false",clean?"true":"false",evidence?"true":"false");
 bool saved=n>0&&n<(int)sizeof(b)&&writeall(result,b,n)&&!fsync(result);if(fsync(events))saved=false;close(result);close(events);return saved&&clean?0:2;
}
}
#endif
