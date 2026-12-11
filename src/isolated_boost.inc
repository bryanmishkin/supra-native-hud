// Same-executable optional-metric helper. Only this private socket carries samples;
// no diagnostic sender, join or shared native mutex runs on the HUD path.
#if !defined(SUPRA_FACTORY_DIAGNOSTICS) || !defined(SUPRA_V24)
#error "Diagnostic isolation requires the current factory metric implementation"
#endif
#include <sys/wait.h>

namespace {
const unsigned diagnosticMagic=0x53424431,diagnosticVersion=2;
struct DiagnosticWireSample {double value;uint64_t at,generation;unsigned flags;};
struct DiagnosticPacket {
 unsigned magic,version,kind;uint64_t sequence,at;
 DiagnosticWireSample samples[2+MetricCount-MetricOil];
 unsigned gearRaw,gearState,gearFactory;int gear;uint64_t gearAt,gearGeneration;
 double power,torque;uint64_t sportAt;unsigned powerUnit,torqueUnit,sportFlags;
 unsigned provider,connected,self,admitted,poisoned,abandoned,state;
 uint64_t generation,dispatch;
};
static DiagnosticWireSample diagnosticEncode(const Sample& s){
 DiagnosticWireSample w;memset(&w,0,sizeof(w));w.value=s.value;w.at=s.at;w.generation=s.transportGeneration;
 w.flags=(s.valid?1U:0U)|(s.factoryDiagnostics?2U:0U);return w;
}
static bool diagnosticDecode(const DiagnosticWireSample& w,uint64_t at,Sample& s){
 if((w.flags&~3U)||w.at>at||!(w.value==w.value)||w.value<=-1e9||w.value>=1e9)return false;
 s.value=w.value;s.at=w.at;s.transportGeneration=w.generation;s.valid=(w.flags&1)!=0;s.factoryDiagnostics=(w.flags&2)!=0;return true;
}
static bool diagnosticUnpack(const DiagnosticPacket& p,uint64_t at,BoostCandidate& v,FactoryDiagnosticStatus& s){
 if(p.magic!=diagnosticMagic||p.version!=diagnosticVersion||p.kind!=1||p.at>at||at-p.at>250||
    p.gearRaw>255||p.gearState>LeverUnlearned||p.gearFactory>1||p.gearAt>p.at||p.gear< -1||p.gear>6||
    p.admitted>1||p.poisoned>1||p.abandoned>1||p.state>FactoryDiagnosticState::Expired)return false;
 if(p.sportAt>p.at||(p.sportFlags&~3U)||p.powerUnit>255||p.torqueUnit>255||
    !(p.power>=0&&p.power<1e9)||!(p.torque>=0&&p.torque<1e9))return false;
 v.sport.power=p.power;v.sport.torque=p.torque;v.sport.at=p.sportAt;
 v.sport.powerUnit=p.powerUnit;v.sport.torqueUnit=p.torqueUnit;
 v.sport.powerValid=(p.sportFlags&1)!=0;v.sport.torqueValid=(p.sportFlags&2)!=0;
 if(!diagnosticDecode(p.samples[0],p.at,v.absolute)||!diagnosticDecode(p.samples[1],p.at,v.ambient))return false;
 for(unsigned i=0;i<MetricCount-MetricOil;++i)if(!diagnosticDecode(p.samples[i+2],p.at,v.extra.samples[i]))return false;
 if(v.absolute.valid&&v.ambient.valid&&(v.absolute.factoryDiagnostics!=v.ambient.factoryDiagnostics||v.absolute.transportGeneration!=v.ambient.transportGeneration))return false;
 v.factoryDiagnostics=v.absolute.factoryDiagnostics;
 v.gear.raw=p.gearRaw;v.gear.state=(LeverState)p.gearState;v.gear.gear=p.gear;v.gear.at=p.gearAt;
 v.gear.factoryDiagnostics=p.gearFactory!=0;v.gear.transportGeneration=p.gearGeneration;
 s.provider=p.provider;s.connected=p.connected;s.self=p.self;s.admitted=p.admitted!=0;s.poisoned=p.poisoned!=0;
 s.abandoned=p.abandoned!=0;s.state=p.state;s.generation=p.generation;s.dispatchMs=p.dispatch;return true;
}
static DiagnosticPacket diagnosticPack(const BoostCandidate& v,const FactoryDiagnosticStatus& s,uint64_t sequence){
 DiagnosticPacket p;memset(&p,0,sizeof(p));p.magic=diagnosticMagic;p.version=diagnosticVersion;p.kind=1;p.sequence=sequence;p.at=now();
 p.samples[0]=diagnosticEncode(v.absolute);p.samples[1]=diagnosticEncode(v.ambient);
 for(unsigned i=0;i<MetricCount-MetricOil;++i)p.samples[i+2]=diagnosticEncode(v.extra.samples[i]);
 p.gearRaw=v.gear.raw;p.gearState=v.gear.state;p.gearFactory=v.gear.factoryDiagnostics;p.gear=v.gear.gear;p.gearAt=v.gear.at;p.gearGeneration=v.gear.transportGeneration;
 p.power=v.sport.power;p.torque=v.sport.torque;p.sportAt=v.sport.at;
 p.powerUnit=v.sport.powerUnit;p.torqueUnit=v.sport.torqueUnit;p.sportFlags=(v.sport.powerValid?1U:0U)|(v.sport.torqueValid?2U:0U);
 p.provider=s.provider;p.connected=s.connected;p.self=s.self;p.admitted=s.admitted;p.poisoned=s.poisoned;p.abandoned=s.abandoned;p.state=s.state;p.generation=s.generation;p.dispatch=s.dispatchMs;return p;
}
struct DiagnosticControl {unsigned magic,version,kind;};
struct DiagnosticWatch {int fd;pid_t parent;};
static void* diagnosticWatch(void* ptr){
 DiagnosticWatch& w=*(DiagnosticWatch*)ptr;uint64_t seen=now();
 for(;;){
  for(unsigned i=0;i<8;++i){
   unsigned char bytes[sizeof(DiagnosticControl)+1];ssize_t n=recv(w.fd,bytes,sizeof(bytes),0);
   if(n<0){if(errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR)break;_exit(0);}
   if(n!=(ssize_t)sizeof(DiagnosticControl))_exit(0);
   DiagnosticControl c;memcpy(&c,bytes,sizeof(c));
   if(c.magic!=diagnosticMagic||c.version!=diagnosticVersion||c.kind!=0)_exit(0);
   seen=now();
  }
  // This thread never calls native DSI, takes its locks or waits for a reader.
  if(getppid()!=w.parent||now()-seen>2000)_exit(0);
  usleep(5000);
 }
 return 0;
}
static int diagnosticHelperMain(int argc,char** argv){
 if(argc!=7||strcmp(argv[2],"3")||(strcmp(argv[6],"0")&&strcmp(argv[6],"1")))return 64;
 int kind=0;socklen_t size=sizeof(kind);sockaddr_un peer;socklen_t peerSize=sizeof(peer);
 if(getsockopt(3,SOL_SOCKET,SO_TYPE,&kind,&size)||kind!=SOCK_DGRAM||getpeername(3,(sockaddr*)&peer,&peerSize)||peer.sun_family!=AF_UNIX)return 64;
 if(fcntl(3,F_SETFL,O_NONBLOCK))return 64;
 signal(SIGPIPE,SIG_IGN);signal(SIGTERM,SIG_DFL);signal(SIGINT,SIG_DFL);
 DiagnosticWatch watch;watch.fd=3;watch.parent=getppid();pthread_t watchdog;
 if(pthread_create(&watchdog,0,diagnosticWatch,&watch))return 70;
 // This sole diagnostic owner also owns optional sport requests. It never
 // polls RPM. A blocked open/send is confined to this process.
 try{
  if(!startFactoryDiagnosticOwner())_exit(71);
  AsyncBoost reader;if(!strcmp(argv[6],"1"))reader.start(argv[3],argv[4],argv[5]);uint64_t sequence=0;
  V22FramePreferences preferences;
  for(;;){
   preferences.refresh(now());setFactorySportDemand(preferences.needsFactorySport());
   BoostCandidate value=reader.snapshot();value.sport=latestFactorySport();
   DiagnosticPacket p=diagnosticPack(value,factoryDiagnosticStatus(),++sequence);
   ssize_t n=send(3,&p,sizeof(p),0);
   if(n<0&&errno!=EAGAIN&&errno!=EWOULDBLOCK&&errno!=EINTR)_exit(0);
   // Full socket: drop this snapshot. Never delay acquisition or the parent,
   // and never update a sample's original timestamp when publishing its cache.
   usleep(20000);
  }
 }catch(...){_exit(72);}
 return 0;
}
}

class IsolatedBoost {
 int fd_;pid_t pid_;BoostCandidate latest_;FactoryDiagnosticStatus status_;
 uint64_t received_,sequence_,ping_;unsigned health_,rejected_;
 bool reap(){
  if(pid_<=0)return true;
  int status=0;pid_t r=waitpid(pid_,&status,WNOHANG);
  if(r==pid_||(r<0&&errno==ECHILD)){pid_=0;health_=3;latest_=BoostCandidate();if(fd_>=0){close(fd_);fd_=-1;}return true;}
  return false;
 }
public:
 IsolatedBoost():fd_(-1),pid_(0),received_(0),sequence_(0),ping_(0),health_(0),rejected_(0){}
 ~IsolatedBoost(){shutdown();}
 void start(const char* local,const char* gateway,const char* journal,const char* executable,bool diagnostics=true){
  // Optional acquisition failure does not fail HUD startup. No automatic
  // respawn: a crashed or poisoned owner supplies no late-reply drain witness.
  health_=4;if(!executable||!*executable||pid_>0)return;
  int pair[2];if(socketpair(AF_UNIX,SOCK_DGRAM,0,pair))return;
  if(fcntl(pair[0],F_SETFL,O_NONBLOCK)||fcntl(pair[1],F_SETFL,O_NONBLOCK)||fcntl(pair[0],F_SETFD,FD_CLOEXEC)||fcntl(pair[1],F_SETFD,FD_CLOEXEC)){close(pair[0]);close(pair[1]);return;}
  long maximum=sysconf(_SC_OPEN_MAX);if(maximum<4){close(pair[0]);close(pair[1]);return;}
  char* args[]={const_cast<char*>(executable),const_cast<char*>("--diagnostic-helper"),const_cast<char*>("3"),const_cast<char*>(local),const_cast<char*>(gateway),const_cast<char*>(journal),const_cast<char*>(diagnostics?"1":"0"),0};
  pid_t child=fork();
  if(child==0){
   // Async-signal-safe operations only, including if a dependency started a
   // background thread. Close inherited display/control/journal descriptors.
   if(dup2(pair[1],3)<0||fcntl(3,F_SETFD,0)<0)_exit(126);
   for(long fd=4;fd<maximum;++fd)close((int)fd);
   execv(executable,args);_exit(127);
  }
  close(pair[1]);if(child<0){close(pair[0]);return;}
  fd_=pair[0];pid_=child;health_=1;ping_=0;snapshot();
 }
 BoostCandidate snapshot(){
  if(reap()||fd_<0)return BoostCandidate();
  const uint64_t at=now();
  if(!ping_||at-ping_>=50){DiagnosticControl c={diagnosticMagic,diagnosticVersion,0};send(fd_,&c,sizeof(c),0);ping_=at;}
  // Bounded work and nonblocking syscalls only on the rendering thread.
  for(unsigned i=0;i<8;++i){
   unsigned char bytes[sizeof(DiagnosticPacket)+1];ssize_t n=recv(fd_,bytes,sizeof(bytes),0);
   if(n<0){if(errno!=EAGAIN&&errno!=EWOULDBLOCK&&errno!=EINTR){health_=4;latest_=BoostCandidate();}break;}
   DiagnosticPacket p;BoostCandidate value;FactoryDiagnosticStatus status;
   if(n!=(ssize_t)sizeof(p)){++rejected_;latest_=BoostCandidate();continue;}
   memcpy(&p,bytes,sizeof(p));
   if(p.sequence<=sequence_||!diagnosticUnpack(p,at,value,status)){++rejected_;latest_=BoostCandidate();continue;}
   sequence_=p.sequence;received_=p.at;latest_=value;status_=status;health_=2;
  }
  if(!received_||at<received_||at-received_>250){latest_=BoostCandidate();if(received_)health_=5;}
  return latest_;
 }
 FactoryDiagnosticStatus status()const{return status_;}
 unsigned health()const{return health_;}
 unsigned rejected()const{return rejected_;}
 pid_t pid()const{return pid_;}
 bool shutdown(){
  if(pid_>0&&!reap()){
   DiagnosticControl c={diagnosticMagic,diagnosticVersion,1};if(fd_>=0)send(fd_,&c,sizeof(c),0);
   uint64_t end=now()+100;while(!reap()&&now()<end)usleep(1000);
   if(pid_>0){kill(pid_,SIGKILL);end=now()+200;while(!reap()&&now()<end)usleep(1000);}
  }
  if(fd_>=0){close(fd_);fd_=-1;}latest_=BoostCandidate();return pid_==0;
 }
private:IsolatedBoost(const IsolatedBoost&);IsolatedBoost& operator=(const IsolatedBoost&);
};
