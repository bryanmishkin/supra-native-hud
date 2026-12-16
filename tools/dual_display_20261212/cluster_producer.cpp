// Owned secondary-display producer. No telemetry requests or Guidance owner.
#include "dual_display_process.hpp"
#include "dual_trial_evidence.hpp"
#include "native_screen.hpp"
#include "displaysink_runtime.hpp"
#include <sys/stat.h>
#include <signal.h>
#include <poll.h>
#include <stdio.h>
static volatile sig_atomic_t ending=0;
static void stop(int){ending=1;}
static bool outputEmpty(){
#ifdef SUPRA_DUAL_HOST_TEST
 return true; // Only the explicit host Screen boundary fixture.
#else
 FILE* f=fopen("/dev/screen/0/dpy-2","rb");if(!f)return false;
 char b[8193];size_t n=fread(b,1,8192,f);bool ok=!ferror(f)&&n<8192;fclose(f);b[n]=0;
 return ok&&strstr(b,"device_id = OTHER2\n")&&strstr(b,"video mode = 800 x 480 @")&&strstr(b,"scene = (empty)\n")&&strstr(b,"windows = (none)\n");
#endif
}
static bool reply(unsigned state,bool clean,unsigned posts){
 supra::ClusterReply r={supra::ClusterReply::Version,state,unsigned(clean),posts};
 for(unsigned i=0;i<20;++i){ssize_t n=send(3,&r,sizeof(r),0);if(n==sizeof(r))return true;
  if(n>=0||(errno!=EAGAIN&&errno!=EWOULDBLOCK&&errno!=EINTR))return false;usleep(1000);}
 return false;
}
int main(int argc,char** argv){
 if(argc!=5||strcmp(argv[1],"--owned-channel")||strcmp(argv[2],"3"))return 64;
 struct stat channel;if(fstat(3,&channel)||!S_ISSOCK(channel.st_mode))return 65;
 setvbuf(stdout,0,_IOLBF,0);signal(SIGTERM,stop);signal(SIGINT,stop);signal(SIGPIPE,SIG_IGN);
 pid_t parent=getppid();if(parent<=1)return 65;
 supra_pip::DisplaySink sink;
 // Retained native LayerManager routing qualifies this unlisted surface.
 // Ownership is the private context/channel, not an arbitrary PID caption.
 const char* identity="268444457";
 kombi::pip::corrected_screen::ScreenOutput screen={0,0,0,0,identity,1,0x0f000004};
 bool ok=supra::dualTrialEvent("producer","begin")&&outputEmpty();const char* reason=ok?"startup":"secondary-display-occupied-or-unqualified";
 unsigned sinkPort=30503,sdPort=30490;
#ifdef SUPRA_DUAL_HOST_TEST
 if(strcmp(argv[3],"127.0.0.1")||strcmp(argv[4],"127.0.0.1"))return 64;
 const char* sp=getenv("SUPRA_DUAL_TEST_SINK_PORT"),*dp=getenv("SUPRA_DUAL_TEST_SD_PORT");
 if(!sp||!dp)return 64;sinkPort=strtoul(sp,0,10);sdPort=strtoul(dp,0,10);
#endif
 if(ok){ok=sink.open(argv[3],argv[4],sinkPort,sdPort,0);reason="sink-open";}
 uint64_t deadline=supra::dualNow()+2500;
 while(ok&&!ending&&getppid()==parent&&!sink.negotiated_cluster()&&supra::dualNow()<deadline)ok=sink.pump();
 ok=ok&&!ending&&getppid()==parent&&sink.negotiated_cluster();
 if(ok){reason="screen-create";ok=screen.inspect(1)&&screen.create();}
 supra::ClusterMessage latest;latest.settings.mode=supra::ClusterDashboard::Independent;
 unsigned posts=0;uint64_t first=supra::dualNow(),lastPost=0,maxPost=0;bool have=false,requested=false;
 unsigned picture=0; // Native 16-bit picture sequence; no speculative restart offset.
 if(ok){std::vector<unsigned char> p=supra::renderClusterDashboard(latest.settings,latest.samples,first,false);ok=(++posts,screen.present(&p[0],++picture,false));}
 if(ok)ok=reply(supra::ClusterReply::Ready,false,posts);
 while(ok&&!ending&&!requested&&getppid()==parent){
  for(unsigned i=0;i<32;++i){unsigned char b[sizeof(supra::ClusterMessage)+1];ssize_t n=recv(3,b,sizeof(b),0);
   if(n<0&&(errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR))break;
   if(n!=sizeof(latest)){ok=false;reason="channel-record-size";break;}
   supra::ClusterMessage m;memcpy(&m,b,sizeof(m));
   if(m.version==m.Version&&m.kind==m.Stop&&!m.reserved){requested=true;break;}
   uint64_t t=supra::dualNow();
   if(!m.valid(t)|| (have&&int32_t(m.sequence-latest.sequence)<=0)){ok=false;reason="channel-contract";break;}
   latest=m;have=true;
  }
  if(!ok||requested)break;
  uint64_t t=supra::dualNow();bool stale=have?(t<latest.sentAt||t-latest.sentAt>500):t-first>1500;
  if(stale){for(unsigned i=0;i<supra::MetricCount;++i)latest.samples.value[i]=supra::Sample();}
  if(!lastPost||t-lastPost>=100||stale){
   std::vector<unsigned char> p=supra::renderClusterDashboard(latest.settings,latest.samples,t,false);
   uint64_t before=supra::dualNow();ok=(++posts,screen.present(&p[0],++picture,false));uint64_t duration=supra::dualNow()-before;if(duration>maxPost)maxPost=duration;lastPost=t;
   if(!ok){reason="screen-post";break;}
  }
  if(stale){ok=false;reason="source-watchdog";break;}
  ok=sink.pump()&&sink.negotiated_cluster();if(!ok)reason=sink.failure();
 }
 if(requested)reason="owned-stop";else if(ending)reason="signal";else if(getppid()!=parent){ok=false;reason="parent-ended";}
 // Screen destruction alone is not receiver PiP withdrawal. Parent separately
 // empties its owned model/removes the resource before acknowledging CLEAN.
 bool closed=screen.close(),released=sink.close();bool clean=closed&&released;
 if(!supra::dualTrialEvent("producer","cleanup",parent,clean?1:0))clean=false;
 bool delivered=reply(requested||ending?supra::ClusterReply::Stopped:supra::ClusterReply::Failed,clean,posts);
 printf("CLUSTER_PRODUCER_END reason=%s posts=%u max_post_ms=%llu screen_released=%u unsubscribe_sent=%u terminal_delivered=%u\n",reason,posts,(unsigned long long)maxPost,unsigned(closed),unsigned(released),unsigned(delivered));
 return clean&&delivered?(requested||ending?0:2):3;
}
