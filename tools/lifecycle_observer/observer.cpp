// Separate bounded information subscriber. Never controls the HUD or vehicle power.
#include "dsi_client.hpp"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <sys/wait.h>
#include <sys/mman.h>
#include <sys/select.h>
#include <sys/resource.h>
#include <limits.h>
#include <time.h>

static const uint32_t ATTRIBUTE=0xc0000000U;
static volatile sig_atomic_t stopped=0;
static void stopSignal(int){stopped=1;}
static uint64_t stamp(clockid_t clock){timespec t;if(clock_gettime(clock,&t))return 0;return uint64_t(t.tv_sec)*1000000000ULL+t.tv_nsec;}
static bool closeInherited(){struct rlimit l;if(getrlimit(RLIMIT_NOFILE,&l)||l.rlim_cur>1048576)return false;for(int f=3;uint64_t(f)<uint64_t(l.rlim_cur);++f)close(f);return true;}
static bool digits(const char*s){return s&&*s&&strspn(s,"0123456789")==strlen(s);}
static bool number(const char*s,unsigned long lo,unsigned long hi,unsigned long&v){if(!digits(s))return false;errno=0;char*e;v=strtoul(s,&e,10);return !errno&&!*e&&v>=lo&&v<=hi;}
static bool token(const char*s){return strlen(s)==32&&strspn(s,"0123456789abcdef")==32;}
static bool directory(const char*p){struct stat s;char resolved[PATH_MAX];return !lstat(p,&s)&&S_ISDIR(s.st_mode)&&s.st_uid==geteuid()&&(s.st_mode&077)==0&&realpath(p,resolved)&&!strcmp(p,resolved);}
static ssize_t outputWrite(int fd,const char*b,size_t n){
#ifdef LIFECYCLE_OBSERVER_TEST
 const char*f=getenv("LIFECYCLE_WRITE_FAULT");static unsigned calls=0;++calls;
 if(f&&!strcmp(f,"fail")&&calls>8){errno=ENOSPC;return -1;}
 if(f&&!strcmp(f,"short")&&n>3)n=3;
#endif
 return write(fd,b,n);
}
static bool writeAll(int fd,const char*b,size_t n){while(n){ssize_t w=outputWrite(fd,b,n);if(w<0&&errno==EINTR)continue;if(w<=0)return false;b+=w;n-=w;}return true;}
static int fresh(const char*p){return open(p,O_WRONLY|O_CREAT|O_EXCL,0600);}
static bool space(const char*p,uint64_t reserve){
#ifdef LIFECYCLE_OBSERVER_TEST
 static unsigned calls=0;++calls;if(getenv("LIFECYCLE_SPACE_FAULT")&&calls>3)return false;
#endif
 struct statvfs s;if(statvfs(p,&s))return false;return uint64_t(s.f_bavail)*s.f_frsize>=reserve;}
static bool lockFile(int fd){struct flock l;memset(&l,0,sizeof(l));l.l_type=F_WRLCK;l.l_whence=SEEK_SET;return !fcntl(fd,F_SETLK,&l);}
static int safeLock(const char*p){struct stat before,after;int exists=lstat(p,&before)==0;if(exists&&(!S_ISREG(before.st_mode)||before.st_uid!=geteuid()||(before.st_mode&077)))return -1;int fd=open(p,O_RDWR|O_CREAT,0600);if(fd<0)return -1;if(fstat(fd,&after)||!S_ISREG(after.st_mode)||after.st_uid!=geteuid()||(after.st_mode&077)||(exists&&(before.st_ino!=after.st_ino||before.st_dev!=after.st_dev))||!lockFile(fd)){close(fd);return -1;}return fd;}
struct Counters{volatile uint32_t attempted,dropped;};
struct Event{uint32_t magic,kind,serial,generation,type,id,seq,bytes,copied,connected;uint64_t mono,utc;unsigned char payload[32];};
struct Channel{int fd;Counters*counts;uint32_t generation;bool connected;pthread_mutex_t mutex;Channel(int f,Counters*c):fd(f),counts(c),generation(0),connected(false){pthread_mutex_init(&mutex,0);}};
static void emit(Channel*c,uint32_t kind,uint32_t type=0,uint32_t id=0,uint32_t seq=0,const uint8_t*p=0,uint32_t len=0){
 pthread_mutex_lock(&c->mutex);Event e;memset(&e,0,sizeof(e));e.magic=0x4c434f31;e.kind=kind;e.serial=++c->counts->attempted;e.generation=c->generation;e.connected=c->connected;e.type=type;e.id=id;e.seq=seq;e.bytes=len;e.copied=len<32?len:32;e.mono=stamp(CLOCK_MONOTONIC);e.utc=stamp(CLOCK_REALTIME);if(e.copied&&p)memcpy(e.payload,p,e.copied);
 ssize_t n;do{n=write(c->fd,&e,sizeof(e));}while(n<0&&errno==EINTR);if(n!=ssize_t(sizeof(e)))++c->counts->dropped;pthread_mutex_unlock(&c->mutex);
}
static void attached(nbt::DsiClient*c,void*v){Channel*x=static_cast<Channel*>(v);pthread_mutex_lock(&x->mutex);++x->generation;x->connected=true;pthread_mutex_unlock(&x->mutex);emit(x,2);emit(x,3);bool invoked=c->setNotification(ATTRIBUTE);emit(x,4,invoked?1:0);}
static void detached(nbt::DsiClient*,void*v){Channel*x=static_cast<Channel*>(v);pthread_mutex_lock(&x->mutex);x->connected=false;pthread_mutex_unlock(&x->mutex);emit(x,5);}
static void data(nbt::DsiClient*,uint32_t type,uint32_t id,uint32_t seq,const uint8_t*p,uint32_t n,void*v){emit(static_cast<Channel*>(v),6,type,id,seq,p,n);}
static void child(int fd,Counters*counts,unsigned seconds){
 signal(SIGALRM,SIG_DFL);alarm(seconds+5);
 signal(SIGTERM,SIG_DFL);signal(SIGINT,SIG_DFL);signal(SIGHUP,SIG_IGN);signal(SIGPIPE,SIG_IGN);
 int null=open("/dev/null",O_RDWR);if(null>=0){dup2(null,0);dup2(null,1);dup2(null,2);if(null>2)close(null);}
 Channel channel(fd,counts);emit(&channel,1);static nbt::DsiClient client;client.setQuiet(true);client.setQuietTx(true);client.setCallbacks(attached,data,&channel);client.setDetachCallback(detached);
 bool opened=client.open("DSYSNBTLifecycleInfo","PowerStateController",3,4);emit(&channel,7,opened?1:0);if(!opened)_exit(3);
 for(;;)pause(); // owned process exit closes native objects; no unqualified destructor/cross-thread send
}
static const char*kind(uint32_t k){switch(k){case 1:return "open_begin";case 2:return "attached";case 3:return "subscribe_attempt";case 4:return "subscribe_returned";case 5:return "detached";case 6:return "notification";case 7:return "open_returned";default:return "invalid_record";}}
struct Output{int fd;uint64_t used,limit,reserve;const char*root;unsigned records,valid,invalid,truncated,errors;Output(int f,uint64_t u,uint64_t l,uint64_t r,const char*p):fd(f),used(u),limit(l),reserve(r),root(p),records(0),valid(0),invalid(0),truncated(0),errors(0){}
 bool record(const Event&e){char raw[65];const char*hex="0123456789abcdef";for(unsigned i=0;i<e.copied&&i<32;++i){raw[2*i]=hex[e.payload[i]>>4];raw[2*i+1]=hex[e.payload[i]&15];}raw[(e.copied<=32?e.copied:32)*2]=0;
 uint32_t mode=e.copied>=4?(uint32_t(e.payload[0])|(uint32_t(e.payload[1])<<8)|(uint32_t(e.payload[2])<<16)|(uint32_t(e.payload[3])<<24)):0xffffffffU;
 bool ok=e.kind==6&&e.connected&&e.id==ATTRIBUTE&&e.type==0x202&&e.bytes==4&&e.copied==4&&mode<=38;
 char b[800];int n=snprintf(b,sizeof(b),"{\"event\":\"%s\",\"serial\":%u,\"generation\":%u,\"connected\":%s,\"mono_ns\":%llu,\"utc_ns\":%llu,\"type\":%u,\"attribute\":%u,\"native_sequence\":%u,\"bytes\":%u,\"copied\":%u,\"raw_hex\":\"%s\",\"valid_mode\":%s,\"mode\":%u}\n",kind(e.kind),e.serial,e.generation,e.connected?"true":"false",(unsigned long long)e.mono,(unsigned long long)e.utc,e.type,e.id,e.seq,e.bytes,e.copied,raw,ok?"true":"false",mode);
 if(n<=0||n>=int(sizeof(b))||used+uint64_t(n)+4096>limit||!space(root,reserve+uint64_t(n)+4096)){++errors;return false;}
 if(!writeAll(fd,b,n)||fsync(fd)){++errors;return false;}used+=n;++records;if(ok)++valid;else if(e.kind==6)++invalid;if(e.bytes>e.copied)++truncated;return true;
 }};
static bool stopRequested(const char*p,const char*run){struct stat s;if(lstat(p,&s)||!S_ISREG(s.st_mode)||s.st_uid!=geteuid()||(s.st_mode&077)||s.st_size!=32)return false;int f=open(p,O_RDONLY);if(f<0)return false;char b[33];ssize_t n=read(f,b,33);close(f);return n==32&&!memcmp(b,run,32);}
static int guardian(const char*root,const char*run,unsigned long seconds,unsigned long budget,unsigned long reserve,int ready){
 sigset_t mask;sigemptyset(&mask);sigprocmask(SIG_SETMASK,&mask,0);signal(SIGTERM,stopSignal);signal(SIGINT,stopSignal);signal(SIGHUP,SIG_IGN);signal(SIGPIPE,SIG_IGN);signal(SIGALRM,SIG_DFL);alarm(seconds+10);umask(077);
 uint64_t began=stamp(CLOCK_MONOTONIC),utc=stamp(CLOCK_REALTIME);if(!began||!utc||strlen(root)>PATH_MAX-160||!directory(root))return 65;
 char lock[PATH_MAX],dir[PATH_MAX],eventPath[PATH_MAX],summaryPath[PATH_MAX],identityPath[PATH_MAX],stopPath[PATH_MAX];
 if(snprintf(lock,sizeof(lock),"%s/observer.lock",root)>=int(sizeof(lock))||snprintf(dir,sizeof(dir),"%s/%s",root,run)>=int(sizeof(dir)))return 65;
 int owner=safeLock(lock);if(owner<0)return 73;if(!space(root,uint64_t(reserve)+budget)||mkdir(dir,0700)){close(owner);return 74;}
 snprintf(eventPath,sizeof(eventPath),"%s/events.jsonl",dir);snprintf(summaryPath,sizeof(summaryPath),"%s/summary.json",dir);snprintf(identityPath,sizeof(identityPath),"%s/identity.json",dir);snprintf(stopPath,sizeof(stopPath),"%s/stop",dir);
 int events=fresh(eventPath),summary=fresh(summaryPath),identity=fresh(identityPath);if(events<0||summary<0||identity<0)return 74;
 Counters*counts=static_cast<Counters*>(mmap(0,sizeof(Counters),PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANON,-1,0));if(counts==MAP_FAILED)return 74;counts->attempted=0;counts->dropped=0;
 int p[2];if(pipe(p)||fcntl(p[0],F_SETFL,O_NONBLOCK)||fcntl(p[1],F_SETFL,O_NONBLOCK))return 74;
 pid_t pid=fork();if(pid<0)return 71;if(!pid){close(p[0]);close(owner);close(events);close(summary);close(identity);if(ready>=0)close(ready);child(p[1],counts,seconds);_exit(3);}close(p[1]);
 char line[1300];int n=snprintf(line,sizeof(line),"{\"schema\":1,\"run\":\"%s\",\"guardian_pid\":%ld,\"child_pid\":%ld,\"mono_ns\":%llu,\"utc_ns\":%llu,\"seconds\":%lu,\"combined_byte_budget\":%lu,\"free_reserve\":%lu,\"service\":\"PowerStateController.DSYSNBTLifecycleInfo\",\"version\":\"3.4\",\"attribute\":3221225472,\"startup_changes\":false,\"power_commands\":0,\"persistent_after_capture\":\"evidence files and lock inode only\",\"provider_acceptance\":\"requires valid notification\",\"native_prefilter_rejections\":\"not exposed by reused client\"}\n",run,(long)getpid(),(long)pid,(unsigned long long)began,(unsigned long long)utc,seconds,budget,reserve);
 bool good=n>0&&n<int(sizeof(line))&&writeAll(identity,line,n)&&!fsync(identity);close(identity);
 if(ready>=0){char ack[120];int size=snprintf(ack,sizeof(ack),"LAUNCHED %s %ld %ld\n",run,(long)getpid(),(long)pid);if(good)good=writeAll(ready,ack,size);close(ready);}
 Output out(events,n>0?n:0,budget,reserve,root);const char*reason=good?"duration":"initialization_error";bool stopping=!good,reaped=false;int status=0;uint64_t stopAt=0;bool killSent=false;unsigned framing=0,unwritten=0;unsigned char buffer[sizeof(Event)*64];size_t used=0;
 while(true){
  uint64_t now=stamp(CLOCK_MONOTONIC);
  if(!stopping&&(stopped||stopRequested(stopPath,run))){reason="requested_stop";stopping=true;}
  if(!stopping&&now-began>=uint64_t(seconds)*1000000000ULL){reason="duration";stopping=true;}
  if(!stopping&&!out.valid&&now-began>=20000000000ULL){reason="no_valid_notification";stopping=true;}
  if(stopping&&!stopAt){stopAt=now;if(!reaped)kill(pid,SIGTERM);}
  if(!reaped){pid_t w=waitpid(pid,&status,WNOHANG);if(w==pid){reaped=true;if(!stopping){reason="child_exit";stopping=true;}}else if(w<0){reason="wait_error";stopping=true;break;}}
  if(stopping&&!reaped&&now-stopAt>2000000000ULL&&!killSent){kill(pid,SIGKILL);killSent=true;}
  if(stopping&&!reaped&&now-stopAt>4000000000ULL){reason="child_completion_unknown";break;}
  ssize_t got=read(p[0],buffer+used,sizeof(buffer)-used);
  if(got>0){used+=got;size_t offset=0;while(used-offset>=sizeof(Event)){Event e;memcpy(&e,buffer+offset,sizeof(e));offset+=sizeof(e);if(e.magic!=0x4c434f31||e.kind<1||e.kind>7||e.copied>32||e.copied>e.bytes){++framing;reason="event_framing_error";stopping=true;}else if(!good){++unwritten;}else if(!out.record(e)){good=false;++unwritten;reason="output_limit_or_error";stopping=true;}}
   memmove(buffer,buffer+offset,used-offset);used-=offset;continue;
  }
  if(got==0&&reaped)break;
  if(reaped&&got<0&&errno==EAGAIN){reason="pipe_not_closed";break;}
  if(got<0&&errno!=EINTR&&errno!=EAGAIN){reason="pipe_error";stopping=true;}
  fd_set reads;FD_ZERO(&reads);FD_SET(p[0],&reads);timeval delay={0,250000};select(p[0]+1,&reads,0,0,&delay);
 }
 if(used)++framing;
 n=snprintf(line,sizeof(line),"{\"schema\":1,\"run\":\"%s\",\"reason\":\"%s\",\"end_mono_ns\":%llu,\"end_utc_ns\":%llu,\"child_reaped\":%s,\"child_wait_status\":%d,\"kill_escalated\":%s,\"attempted\":%u,\"pipe_dropped\":%u,\"records\":%u,\"valid_modes\":%u,\"invalid_notifications\":%u,\"payloads_truncated\":%u,\"framing_errors\":%u,\"unwritten\":%u,\"output_errors\":%u,\"native_prefilter_rejections\":null,\"complete_shutdown_history\":false,\"electrical_sleep_proven\":false,\"server_listener_release_verified\":false}\n",run,reason,(unsigned long long)stamp(CLOCK_MONOTONIC),(unsigned long long)stamp(CLOCK_REALTIME),reaped?"true":"false",status,killSent?"true":"false",unsigned(counts->attempted),unsigned(counts->dropped),out.records,out.valid,out.invalid,out.truncated,framing,unwritten,out.errors);
 bool final=n>0&&n<int(sizeof(line))&&writeAll(summary,line,n)&&!fsync(summary);close(summary);close(events);close(p[0]);close(owner);munmap(counts,sizeof(Counters));
 return reaped&&final&&good&&!framing&&(!strcmp(reason,"duration")||!strcmp(reason,"requested_stop"))?0:3;
}
int main(int argc,char**argv){
 if(argc==3&&!strcmp(argv[1],"--inspect-root")){char path[PATH_MAX];struct stat s;struct statvfs v;if(lstat(argv[2],&s)||!S_ISDIR(s.st_mode)||s.st_uid!=geteuid()||(s.st_mode&077)||!realpath(argv[2],path)||statvfs(path,&v))return 65;printf("ROOT %s\nFREE_BYTES %llu\nUID %lu\nDEVICE %llu\n",path,(unsigned long long)(uint64_t(v.f_bavail)*v.f_frsize),(unsigned long)s.st_uid,(unsigned long long)s.st_dev);return 0;}

 if(argc==2&&!strcmp(argv[1],"--self-check")){if(sizeof(Event)>512||sizeof(uint32_t)!=4)return 3;puts("lifecycle-observer-v1 self-check: no service opened; local information subscription only");return 0;}
 if(argc==3&&!strcmp(argv[1],"--check-idle")){if(!directory(argv[2]))return 65;char path[PATH_MAX];if(snprintf(path,sizeof(path),"%s/observer.lock",argv[2])>=int(sizeof(path)))return 65;int fd=safeLock(path);if(fd<0)return 73;close(fd);puts("NO_ACTIVE_OBSERVER");return 0;}
 if(argc==4&&!strcmp(argv[1],"--stop")){if(!directory(argv[2])||!token(argv[3]))return 64;char d[PATH_MAX],p[PATH_MAX];if(snprintf(d,sizeof(d),"%s/%s",argv[2],argv[3])>=int(sizeof(d))||!directory(d)||snprintf(p,sizeof(p),"%s/stop",d)>=int(sizeof(p)))return 64;int fd=fresh(p);if(fd<0)return 73;bool ok=writeAll(fd,argv[3],32)&&!fsync(fd);close(fd);return ok?0:74;}
 unsigned long seconds,budget,reserve;
 if(argc!=7||(strcmp(argv[1],"--record")&&strcmp(argv[1],"--launch"))||!token(argv[3])||!number(argv[4],1,1800,seconds)||!number(argv[5],16384,1048576,budget)||!number(argv[6],8388608,1073741824,reserve)){fprintf(stderr,"Usage: --record|--launch PRIVATE_EXISTING_ROOT 32_HEX_RUN SECONDS[1..1800] TOTAL_BYTES[16384..1048576] FREE_RESERVE[>=8388608]; --stop ROOT RUN; --self-check\n");return 64;}
 if(!closeInherited())return 74;
 if(!strcmp(argv[1],"--record"))return guardian(argv[2],argv[3],seconds,budget,reserve,-1);
 if(!directory(argv[2]))return 65;int p[2];if(pipe(p))return 71;pid_t pid=fork();if(pid<0)return 71;
 if(!pid){close(p[0]);if(setsid()<0)_exit(71);int null=open("/dev/null",O_RDWR);if(null<0)_exit(74);dup2(null,0);dup2(null,1);dup2(null,2);if(null>2)close(null);int rc=guardian(argv[2],argv[3],seconds,budget,reserve,p[1]);_exit(rc);}
 close(p[1]);fd_set reads;FD_ZERO(&reads);FD_SET(p[0],&reads);timeval wait={5,0};if(select(p[0]+1,&reads,0,0,&wait)<=0){close(p[0]);fprintf(stderr,"Launch outcome unknown; inspect evidence before retrying\n");return 3;}char b[160];ssize_t n=read(p[0],b,sizeof(b));close(p[0]);if(n<=0)return 3;return writeAll(1,b,n)?0:3;
}
