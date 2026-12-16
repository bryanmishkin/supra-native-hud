#ifdef SUPRA_MINIMAL_HUD
#include "minimal_hud.hpp"
#endif
// Direct QNX parked runtime. Continuous mode requires explicit admission; no auto-resume.
#include "standalone_wire.hpp"
#include "tach_bitmap.hpp"
#include "navigation_guard.hpp"
#include "boost_input.hpp"
#include "background_traffic.hpp"
#include "boost_diagnostics.hpp"
#ifdef SUPRA_V22
#include "trip_journal.hpp"
#endif
#ifdef SUPRA_FACTORY_RPM
#include "factory_rpm.hpp"
#endif
#include <pcap.h>
#include <pthread.h>
#include "v2_shift_preference.hpp"
#ifdef SUPRA_DUAL_DISPLAY
#include "dual_display_process.hpp"
#include "dual_trial_evidence.hpp"
#endif
#ifdef SUPRA_V22
#include "shift_rpm_preference.hpp"
#include "v22_shift_trigger.hpp"
#include "v22_frame_preferences.hpp"
#include "bounded_ram_journal.hpp"
#endif
#include <sys/socket.h>
#include <sys/select.h>
#include <sys/un.h>
#include <sys/stat.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <arpa/inet.h>
#include <fcntl.h>
#include <unistd.h>
#include <signal.h>
#include <time.h>
#include <errno.h>
#include <cstring>
#include <cstdlib>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <fstream>
using namespace supra;
// Allow scheduling jitter while retaining correlation and 300 ms RPM freshness.
static const unsigned DRAW_ACK_MS=500;
static volatile sig_atomic_t stopped=0;
static void stop(int){stopped=1;}
static uint64_t now(){timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))throw std::runtime_error("clock");return uint64_t(t.tv_sec)*1000+t.tv_nsec/1000000;}
static void fail(const char* s){throw std::runtime_error(s);}
struct Fd {int fd;Fd():fd(-1){}~Fd(){if(fd>=0)close(fd);}private:Fd(const Fd&);Fd& operator=(const Fd&);};
struct Monitor {
 int control,peer;std::string controlPath,input;bool yield;BackgroundTraffic background;
 pcap_t* capture;unsigned port,ownAddress,clusterAddress;bool foreign,unhealthy;unsigned packets;
 Monitor():control(-1),peer(-1),yield(false),capture(0),port(0),ownAddress(0),clusterAddress(0),foreign(false),unhealthy(false),packets(0){}
 ~Monitor(){if(capture)pcap_close(capture);if(peer>=0)close(peer);if(control>=0)close(control);if(!controlPath.empty())unlink(controlPath.c_str());}
 void listenControl(const char* journal){
  std::string path=std::string(journal)+".handoff";sockaddr_un a;memset(&a,0,sizeof(a));a.sun_family=AF_UNIX;if(path.size()>=sizeof(a.sun_path))fail("handoff path too long");strcpy(a.sun_path,path.c_str());
  control=socket(AF_UNIX,SOCK_STREAM,0);if(control<0||fcntl(control,F_SETFL,O_NONBLOCK)<0)fail("handoff socket");
  if(bind(control,(sockaddr*)&a,sizeof(a))<0)fail("handoff path already exists/unavailable");controlPath=path;
  if(chmod(path.c_str(),0600)||listen(control,2))fail("handoff listen");
 }
 void finishControl(bool clean){
  if(peer>=0){const char* message=clean?"CLEAN\n":"UNCERTAIN\n";send(peer,message,strlen(message),0);close(peer);peer=-1;}
 }
 void controlPump(){
  if(control<0||yield)return;
  for(unsigned attempts=0;attempts<8;++attempts){
   if(peer<0){peer=accept(control,0,0);if(peer>=0&&fcntl(peer,F_SETFL,O_NONBLOCK)<0){close(peer);peer=-1;}if(peer<0)return;}
   char buf[4096];ssize_t n=recv(peer,buf,sizeof(buf),0);
   if(n>0){input.append(buf,n);
    if(input=="YIELD1\n"){yield=true;return;}
    if(input.size()<=7&&std::string("YIELD1\n").compare(0,input.size(),input)==0)continue;
    bool prefix=input.size()<8?std::string("BGSAFE1\n").compare(0,input.size(),input)==0:input.compare(0,8,"BGSAFE1\n")==0;
    if(prefix&&input.size()<=4108){
     if(input.size()<12)continue;
     unsigned size=bg32((const unsigned char*)input.data()+8);
     if(size<=4096&&size>=20&&input.size()<12+size)continue;
     if(size<=4096&&size>=20&&input.size()==12+size&&background.authorize((const unsigned char*)input.data()+12,size)){
      ssize_t sent=send(peer,"READY\n",6,0);(void)sent;
     }
    }
    close(peer);peer=-1;input.clear();
   }else if(n==0||(n<0&&errno!=EAGAIN&&errno!=EWOULDBLOCK&&errno!=EINTR)){close(peer);peer=-1;input.clear();}
   else return;
  }
 }
 void open(const char* iface,const char* cluster,unsigned ownPort,unsigned ownIp){
  port=ownPort;ownAddress=ownIp;in_addr target;if(inet_pton(AF_INET,cluster,&target)!=1)fail("cluster address");clusterAddress=ntohl(target.s_addr);
#ifdef SUPRA_TEST
  if(!strcmp(iface,"test-only"))return;
#endif
  char err[PCAP_ERRBUF_SIZE];capture=pcap_open_live(iface,65535,0,10,err);if(!capture)fail("navigation monitor unavailable");
  if(pcap_datalink(capture)!=DLT_EN10MB)fail("unsupported monitor link type");
  // Broad Ethernet filter includes tagged traffic; classify endpoint in bounded code.
  std::string expr="ip or vlan";
  bpf_program f;if(pcap_compile(capture,&f,expr.c_str(),1,0xffffffff)<0)fail("monitor filter");int r=pcap_setfilter(capture,&f);pcap_freecode(&f);if(r<0||pcap_setnonblock(capture,1,err)<0)fail("monitor setup");
 }
 void pump(){
  controlPump();
#ifdef SUPRA_TEST
  const char* trigger=getenv("SUPRA_TEST_FACTORY_TRIGGER");if(trigger&&access(trigger,F_OK)==0)foreign=true;
  const char* loss=getenv("SUPRA_TEST_MONITOR_LOSS");if(loss&&access(loss,F_OK)==0)unhealthy=true;
#endif
  if(!capture)return;
  for(unsigned i=0;i<256;++i){pcap_pkthdr* h;const u_char* b;int r=pcap_next_ex(capture,&h,&b);if(r==0)break;if(r<0){fprintf(stderr,"monitor read: %s\n",pcap_geterr(capture));unhealthy=true;break;}++packets;
   Traffic t=classifyTraffic(b,h->caplen,h->len,ownAddress,port,clusterAddress);
   if(t==UnknownTraffic){fprintf(stderr,"monitor unknown packet cap=%u wire=%u\n",(unsigned)h->caplen,(unsigned)h->len);unhealthy=true;break;}
   if(t==FactoryTraffic&&!background.consume(b,h->caplen,h->len))foreign=true;
   if(t==IgnoreTraffic)background.consume(b,h->caplen,h->len); // track exact cookie sequence bytes too
   if(i==255)unhealthy=true;
  }
  pcap_stat stats;memset(&stats,0,sizeof(stats));int status=pcap_stats(capture,&stats);if(status<0||stats.ps_drop||stats.ps_ifdrop){fprintf(stderr,"monitor stats status=%d drop=%u ifdrop=%u error=%s\n",status,stats.ps_drop,stats.ps_ifdrop,pcap_geterr(capture));unhealthy=true;}
 }
 void guard(){pump();if(foreign)fail("factory_activity_quiesced");if(unhealthy)fail("monitor_unknown_quiesced");}
};
static void ready(int fd,bool write,uint64_t deadline,Monitor* m){
 for(;;){if(m)m->guard();uint64_t t=now();if(t>=deadline)fail("I/O deadline");unsigned ms=(unsigned)(deadline-t);if(ms>10)ms=10;timeval tv;tv.tv_sec=0;tv.tv_usec=ms*1000;fd_set set;FD_ZERO(&set);FD_SET(fd,&set);int r=select(fd+1,write?0:&set,write?&set:0,0,&tv);if(r>0)return;if(r<0&&errno!=EINTR)fail("select");}
}
static void connectTo(Fd& s,const char* address,unsigned port,const char* local,uint64_t deadline){
#ifdef SUPRA_TEST
 const char* dualPort=getenv("SUPRA_TEST_DUAL_RIC_PORT");
 if(dualPort&&port==30502){if(strcmp(address,"127.0.0.1"))fail("dual test port requires loopback");char* end=0;unsigned n=strtoul(dualPort,&end,10);if(!end||*end||!n||n>65535)fail("dual test port");port=n;}
 // Separate loopback ports allow endurance testing alongside isolated emulator
 // tests. This switch is absent from target builds and refuses other addresses.
 const char* isolated=getenv("SUPRA_TEST_ISOLATED_PORTS");
 if(isolated){if(strcmp(isolated,"1")||strcmp(address,"127.0.0.1")||(local&&strcmp(local,"127.0.0.1")))fail("test ports require loopback");port+=10000;}
#endif
 s.fd=socket(AF_INET,SOCK_STREAM,0);if(s.fd<0||fcntl(s.fd,F_SETFL,O_NONBLOCK)<0)fail("socket");
 sockaddr_in a;memset(&a,0,sizeof(a));a.sin_family=AF_INET;if(local){if(inet_pton(AF_INET,local,&a.sin_addr)!=1||bind(s.fd,(sockaddr*)&a,sizeof(a)))fail("local bind");}
 a.sin_port=htons(port);if(inet_pton(AF_INET,address,&a.sin_addr)!=1)fail("IPv4 address");
 if(connect(s.fd,(sockaddr*)&a,sizeof(a))<0){if(errno!=EINPROGRESS)fail("connect");ready(s.fd,true,deadline,0);int e=0;socklen_t n=sizeof(e);if(getsockopt(s.fd,SOL_SOCKET,SO_ERROR,&e,&n))fail("connect completion");if(e){errno=e;fail("connect completion");}}
}
static void sendBytes(int fd,const Bytes& b,uint64_t deadline,Monitor* m,unsigned* sent=0){unsigned at=0;if(sent)*sent=0;while(at<b.size()){ready(fd,true,deadline,m);if(m)m->guard();ssize_t n=send(fd,&b[at],b.size()-at,0);if(n>0){at+=n;if(sent)*sent=at;}else if(n==0||(errno!=EINTR&&errno!=EAGAIN&&errno!=EWOULDBLOCK)){if(n==0)errno=0;fail("send");}}}
static Bytes receive(int fd,unsigned count,uint64_t deadline,Monitor* m){if(count>65552)fail("read bound");Bytes b(count);unsigned at=0;while(at<count){ready(fd,false,deadline,m);ssize_t n=recv(fd,&b[at],count-at,0);if(n>0)at+=n;else if(n==0||(errno!=EINTR&&errno!=EAGAIN&&errno!=EWOULDBLOCK)){if(n==0)errno=0;fail("receive");}}return b;}
// Only a fully validated late reply raises this outcome. It is not permission
// to reconnect, resend, discard bytes, or treat an unknown mutation as complete.
struct ReadReplyRecovered:std::runtime_error {
 unsigned resource;bool present;
 ReadReplyRecovered(unsigned id,bool exists):std::runtime_error("display_transport:read reply recovered"),resource(id),present(exists){}
};
struct Ric {
 Fd connection;Monitor monitor;unsigned sequence;bool uncertain,cleaning;FILE* log;
 unsigned method,seq,txSize,txSent,rxHeader,rxBody,rxExpected,cookies;
 uint64_t callStarted,callDeadline;const char* phase;bool drain,allowDrain;
#ifdef SUPRA_V22
 BoundedRamJournal journal;
#endif
 Ric():sequence(0),uncertain(false),cleaning(false),log(0),method(0),seq(0),txSize(0),txSent(0),rxHeader(0),rxBody(0),rxExpected(0),cookies(0),callStarted(0),callDeadline(0),phase("idle"),drain(false),allowDrain(false){
#ifdef SUPRA_TEST
 const char* start=getenv("SUPRA_TEST_SEQUENCE_START");if(start)sequence=(unsigned)strtoul(start,0,10);
#endif
 }
 ~Ric(){if(log)fclose(log);}
 void note(const char* event,const char* error,int savedErrno){
  std::string fields="\"display_io\":"+jsonString(event)+",\"method\":"+boostUnsigned(method)+",\"request\":"+boostUnsigned(seq)+
   ",\"phase\":"+jsonString(phase)+",\"started_ms\":"+boostUnsigned(callStarted)+",\"deadline_ms\":"+boostUnsigned(callDeadline)+
   ",\"observed_ms\":"+boostUnsigned(now())+",\"tx_expected\":"+boostUnsigned(txSize)+",\"tx_sent\":"+boostUnsigned(txSent)+
   ",\"rx_header\":"+boostUnsigned(rxHeader)+",\"rx_body\":"+boostUnsigned(rxBody)+",\"rx_expected\":"+boostUnsigned(rxExpected)+
   ",\"cookies\":"+boostUnsigned(cookies)+",\"read_only_drain\":"+(drain?"true":"false")+",\"errno\":"+boostSigned(savedErrno)+",\"error\":"+jsonString(error);
  if(log)fprintf(log,"{%s}\n",fields.c_str());
#ifdef SUPRA_V22
  TripJournal trip;trip.critical(fields,now());
#endif
 }
 Bytes readPart(unsigned count,unsigned& at){
  if(count>65552)fail("read bound");Bytes b(count);at=0;
  while(at<count){
   try{ready(connection.fd,false,callDeadline+(drain?250:0),&monitor);}
   catch(const std::exception& e){
    // One bounded drain on the SAME stream, preserving every partial byte.
    // Only the already fully sent presence query qualifies. Never retry writes.
    if(!allowDrain||drain||strcmp(e.what(),"I/O deadline"))throw;
    note("read_query_timeout",e.what(),0);drain=true;continue;
   }
   ssize_t n=recv(connection.fd,&b[at],count-at,0);
   if(n>0)at+=n;
   else if(n==0||(errno!=EINTR&&errno!=EAGAIN&&errno!=EWOULDBLOCK)){if(n==0)errno=0;fail("receive");}
  }return b;
 }
 Bytes call(unsigned operation,const Bytes& body,unsigned timeout){
  if(uncertain)fail("transport uncertain; no reconnect");monitor.guard();if(sequence==65535)sequence=0;seq=++sequence;method=operation;
  callStarted=now();callDeadline=callStarted+timeout;txSize=txSent=rxHeader=rxBody=rxExpected=cookies=0;phase="serialize";drain=false;allowDrain=false;
#ifdef SUPRA_V22
  journal.service(log,now());
#endif
  try{Bytes tx=request(method,seq,body);txSize=tx.size();
#ifndef SUPRA_V22
  if(log && ftell(log)>1048576){if(fflush(log)||ftruncate(fileno(log),0))fail("journal rotation");rewind(log);}
#endif
  if(log){fprintf(log,"{\"request\":%u,\"method\":%u,\"bytes\":%lu,\"started_ms\":%llu}\n",seq,method,(unsigned long)tx.size(),(unsigned long long)callStarted);
#ifndef SUPRA_V22
fflush(log);
#endif
  }phase="send";sendBytes(connection.fd,tx,callDeadline,&monitor,&txSent);
#ifdef SUPRA_V22
  allowDrain=!cleaning&&timeout==DRAW_ACK_MS&&method==2&&body.size()==9&&read32(body,0)==200&&body[8]==1&&read32(body,4)>=0x01000008&&read32(body,4)<=0x01000009;
#endif
  for(unsigned i=0;i<9;++i){phase="reply_header";rxBody=rxExpected=0;Bytes h=readPart(16,rxHeader);unsigned n=read32(h,4);if(n<8||n>65544)fail("SOME/IP length");
   if(read32(h,0)==0xffff8000&&n==8&&read32(h,8)==0xdeadbeef&&h[12]==1&&h[13]==1&&(h[14]==2||h[14]==128)&&h[15]==0){++cookies;continue;}
   phase="reply_body";rxExpected=n-8;Bytes tail=readPart(rxExpected,rxBody);h.insert(h.end(),tail.begin(),tail.end());phase="validate";Bytes result=response(method,seq,h);
   if(method==2&&(result.size()!=1||result[0]>1))fail("invalid presence");
   if(log){fprintf(log,"{\"ack\":%u,\"at_ms\":%llu}\n",seq,(unsigned long long)now());
#ifndef SUPRA_V22
fflush(log);
#endif
   }
   if(drain){note("read_query_resynchronized","",0);throw ReadReplyRecovered(read32(body,4),result[0]!=0);}
   // A validated sub-deadline call can still age a rendered frame past300ms.
   // Preserve its method/sequence/byte progress; success does not prove speed.
#ifdef SUPRA_V22
   if(!cleaning&&now()-callStarted>=100)note("slow_call","",0);
#endif
   return result;
  }fail("cookie bound");
  }catch(const ReadReplyRecovered&){throw;}
  catch(const std::exception& e){int saved=errno;uncertain=true;note("failure",e.what(),saved);throw;}
  catch(...){uncertain=true;throw;}return Bytes();
 }
 void empty(unsigned m,const Bytes& b,unsigned timeout){if(!call(m,b,timeout).empty()){uncertain=true;fail("nonempty ack");}}
 bool check(unsigned id,unsigned timeout){Bytes b=call(2,checkBody(id),timeout);return b[0]!=0;}
};
static double rpmSampleRaw(const char* local,const char* gateway,uint64_t& stamp,Monitor& monitor){
 stamp=now();uint64_t deadline=stamp+200;Fd socket;connectTo(socket,gateway,6801,local,deadline);Bytes q;put32(q,4);q.push_back(0);q.push_back(1);q.push_back(0xf4);q.push_back(0x12);q.push_back(1);q.push_back(0x0c);sendBytes(socket.fd,q,deadline,&monitor);
 for(unsigned i=0;i<24;++i){Bytes h=receive(socket.fd,6,deadline,&monitor);unsigned n=read32(h,0),kind=(h[4]<<8)|h[5];if(n<2||n>8192)fail("RPM frame length");Bytes b=receive(socket.fd,n,deadline,&monitor);
  if(kind==0x12){Bytes ack;put32(ack,2);ack.push_back(0);ack.push_back(0x13);ack.push_back(0);ack.push_back(0xf4);sendBytes(socket.fd,ack,deadline,&monitor);}
  if(kind!=1||b[0]!=0x12||b[1]!=0xf4)continue;
  if(n==5&&b[2]==0x7f&&b[3]==1&&b[4]==0x78)continue;
  if(n!=6||b[2]!=0x41||b[3]!=0x0c)fail("RPM reply");return ((b[4]<<8)|b[5])/4.0;
 }fail("RPM frame limit");return 0;
}
static double rpmSample(const char* local,const char* gateway,uint64_t& stamp,Monitor& monitor){
 try{
#ifdef SUPRA_FACTORY_RPM
  (void)local;(void)gateway;static bool started=false;static uint64_t previous=0;
  uint64_t deadline=now()+(started?300:2000);
#ifdef SUPRA_V22
  if(previous)deadline=previous+300;
#endif
  if(!started){started=true;if(!startFactoryRpm())fail("rpm_transport:factory feed unavailable");}
  for(;;){monitor.guard();if(monitor.yield)fail("factory_navigation_request");if(stopped)fail("signal");
   // Inspect the current cache even when the PREVIOUS sample deadline expired.
   // Preserve its receipt time, ordering and age; never refresh stale data.
   Sample s=latestFactoryRpm();uint64_t t=now();
   if(s.valid&&
#ifdef SUPRA_V22
      s.at>=previous&&
#else
      s.at>previous&&
#endif
      t>=s.at&&t-s.at<=200){previous=s.at;stamp=s.at;return s.value;}if(t>=deadline)break;usleep(1000);
  }fail("rpm_transport:factory feed stale");return 0;
#else
  return rpmSampleRaw(local,gateway,stamp,monitor);
#endif
 }catch(const std::exception& e){
  if(!strcmp(e.what(),"I/O deadline")||!strcmp(e.what(),"send")||!strcmp(e.what(),"receive")||!strcmp(e.what(),"connect")||!strcmp(e.what(),"connect completion")||!strcmp(e.what(),"local bind")||!strcmp(e.what(),"RPM frame length")||!strcmp(e.what(),"RPM reply")||!strcmp(e.what(),"RPM frame limit")){
   int saved=errno;fprintf(stderr,"RPM transport: %s errno=%d (%s) elapsed_ms=%llu\n",e.what(),saved,strerror(saved),(unsigned long long)(now()-stamp));
   throw std::runtime_error(std::string("rpm_transport:")+e.what());
  }throw;
 }
}
#include "pressure_reader.inc"
#ifdef SUPRA_V24
#include "standard_metric_reader.inc"
#endif
#include "async_boost.inc"
#ifdef SUPRA_V22
static uint64_t nextFlashWake=0;
#ifdef SUPRA_V24
static uint64_t metricFrameId=0;
static bool metricTiming(){const char* v=getenv("SUPRA_V21_METRIC_TIMING");return v&&!strcmp(v,"1");}
static void metricSnapshot(FILE* log,const Frame& f,const V2WideOptions& o,const BoostCandidate* b){
 ++metricFrameId;if(!log||!metricTiming())return;
 fprintf(log,"{\"metric_frame\":%llu,\"render_ms\":%llu,\"sources\":[",(unsigned long long)metricFrameId,(unsigned long long)o.nowMs);
 for(unsigned i=0;i<5;++i){unsigned id=o.metricSlots[i];Sample sample;const char* origin="local_receipt";
  if(id==MetricRpm){sample.value=f.rpm;sample.at=f.sampleAt;sample.valid=true;}
  else if(id==MetricBoost){sample.value=f.boostPsi;sample.valid=f.boostVisible;if(b)sample.at=b->absolute.at<b->ambient.at?b->absolute.at:b->ambient.at;origin="oldest_pair_request";}
  else if(id==MetricPower){sample=o.horsepower;sample.valid=sample.valid&&o.performanceValidated;}
  else if(id==MetricTorque){sample=o.torqueLbFt;sample.valid=sample.valid&&o.performanceValidated;}
  else if(id==MetricGear){sample=o.gear;sample.valid=sample.valid&&o.gearValidated;origin="request_start";}
  else if(id<MetricCount){sample=o.extra.samples[id-MetricOil];origin="request_start";}
  unsigned ttl=metricFreshnessMs(id,id==MetricBoost?o.factoryDiagnostics:id==MetricGear?o.gear.factoryDiagnostics:o.extra.samples[id>=MetricOil&&id<MetricCount?id-MetricOil:0].factoryDiagnostics);
  bool valid=sample.valid&&o.nowMs>=sample.at&&o.nowMs-sample.at<=ttl;
  fprintf(log,"%s{\"slot\":%u,\"metric\":%u,\"source_ms\":%llu,\"value\":%.6f,\"valid\":%s,\"clock_origin\":\"%s\"}",i?",":"",i,id,(unsigned long long)sample.at,sample.value,valid?"true":"false",origin);
 }
 fprintf(log,"]}\n");
}
static void metricOutcome(FILE* log,const char* stage){if(log&&metricTiming())fprintf(log,"{\"metric_outcome\":%llu,\"stage\":\"%s\",\"at_ms\":%llu}\n",(unsigned long long)metricFrameId,stage,(unsigned long long)now());}
#endif
#endif
#ifdef SUPRA_DUAL_DISPLAY
static ClusterSamples dualSamples;
static void collectCluster(double rpm,uint64_t stamp,const Frame& f,const V2WideOptions& o,const BoostCandidate* b){
 dualSamples=ClusterSamples();Sample& r=dualSamples.value[MetricRpm];r.valid=true;r.value=rpm;r.at=stamp;
 Sample& pressure=dualSamples.value[MetricBoost];pressure.value=f.boostPsi;pressure.valid=f.boostVisible;
 if(b){pressure.at=b->absolute.at<b->ambient.at?b->absolute.at:b->ambient.at;pressure.factoryDiagnostics=b->factoryDiagnostics;}
 dualSamples.value[MetricPower]=o.horsepower;dualSamples.value[MetricPower].valid=o.performanceValidated&&o.horsepower.valid;
 dualSamples.value[MetricTorque]=o.torqueLbFt;dualSamples.value[MetricTorque].valid=o.performanceValidated&&o.torqueLbFt.valid;
 dualSamples.value[MetricGear]=o.gear;dualSamples.value[MetricGear].valid=o.gearValidated&&o.gear.valid;
 for(unsigned i=MetricOil;i<MetricCount;++i)dualSamples.value[i]=o.extra.samples[i-MetricOil];
}
#endif
static Bytes frame(double rpm,uint64_t stamp,bool v2=false,const BoostCandidate* boost=0,FILE* log=0,bool wide=false,bool sport=false){Config c;c.maxRpm=7000;c.shiftRpm=6500;
#ifdef SUPRA_V22
static V22FramePreferences preferences;if(wide){preferences.refresh(now());c.shiftRpm=preferences.rpm;}
#if defined(SUPRA_FACTORY_RPM) && defined(SUPRA_V24)
if(wide&&sport){bool demand=preferences.needsFactorySport();
#ifdef SUPRA_DUAL_DISPLAY
 DualDisplayConfiguration current;current.read();demand=current.valid&&((current.hud&&demand)||(clusterMetricDemand(current.cluster)&((1U<<MetricPower)|(1U<<MetricTorque))));
#endif
 setFactorySportDemand(demand);}

#endif
bool shiftEnabled=!wide||preferences.enabled;
#endif
c.thresholdsValidated=true;c.boostValidated=boost!=0;if(boost&&boost->factoryDiagnostics)c.boostStaleMs=400;Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;in.rpm.valid=true;in.rpm.value=rpm;in.rpm.at=stamp;if(boost)boost->apply(in);HudCore core(c);Update u=core.update(in,now());if(u.action!=Present)fail("invalid/stale RPM");
#ifdef SUPRA_V22
static V22ShiftTrigger trigger;if(wide)trigger.apply(u.frame,c.shiftRpm,shiftEnabled,now());
#endif
if(v2&&log){
#ifdef SUPRA_V22
fprintf(log,"{\"shift_setting\":true,\"observed_rpm\":%.0f,\"threshold_rpm\":%.0f,\"active\":%s,\"enabled\":%s,\"monotonic_ms\":%llu}\n",rpm,c.shiftRpm,u.frame.shiftLights>=5?"true":"false",shiftEnabled?"true":"false",(unsigned long long)now());
#endif
fprintf(log,"{\"v2_frame\":true,\"boost_visible\":%s,\"boost_psi\":",u.frame.boostVisible?"true":"false");if(u.frame.boostVisible)fprintf(log,"%.6f",u.frame.boostPsi);else fputs("null",log);fprintf(log,",\"monotonic_ms\":%llu,\"absolute_valid\":%s,\"ambient_valid\":%s,\"absolute_ms\":%llu,\"ambient_ms\":%llu}\n",(unsigned long long)now(),boost&&boost->absolute.valid?"true":"false",boost&&boost->ambient.valid?"true":"false",(unsigned long long)(boost?boost->absolute.at:0),(unsigned long long)(boost?boost->ambient.at:0));
#ifndef SUPRA_V22
fflush(log);
#endif
}V2WideOptions options;options.nowMs=now();const char* mode=getenv("SUPRA_V2_SHIFT_MODE");if(mode&&!strcmp(mode,"flash"))options.shiftMode=V2WideOptions::Flash;if(wide){
#ifdef SUPRA_V22
options.shiftMode=preferences.flash?V2WideOptions::Flash:V2WideOptions::Steady;
#ifdef SUPRA_V23
options.dashboardStyle=preferences.style;options.tachColor=preferences.color;options.shiftRpm=preferences.rpm;options.tachMaxRpm=(unsigned)c.maxRpm;
#ifdef SUPRA_V24
for(unsigned i=0;i<5;++i)options.metricSlots[i]=preferences.display.slots[i];
for(unsigned i=0;i<3;++i)options.warningColors[i]=preferences.display.warningColors[i];
if(boost)options.extra=boost->extra;
#endif
if(log)fprintf(log,"{\"dashboard_style\":%u,\"tach_color\":%u,\"monotonic_ms\":%llu}\n",preferences.style,preferences.color,(unsigned long long)options.nowMs);
#endif
#else
bool selected=false;if(readShiftPreference(getenv("SUPRA_V2_SHIFT_MODE_FILE"),selected))options.shiftMode=selected?V2WideOptions::Flash:V2WideOptions::Steady;
#endif
}
#ifdef SUPRA_FACTORY_RPM
if(sport){
#ifndef SUPRA_V22
const Sample rawGear=latestFactoryGear();options.gearValidated=false;options.gear=factoryGearDisplay(rawGear);if(log)fprintf(log,"{\"factory_gear\":true,\"raw\":%.0f,\"raw_valid\":%s,\"mapping_validated\":false,\"mapped\":%s,\"gear_sample_ms\":%llu}\n",rawGear.value,rawGear.valid?"true":"false",options.gear.valid?"true":"false",(unsigned long long)rawGear.at);
#endif
const FactorySportReadings r=latestFactorySport();options.performanceValidated=true;options.horsepower.valid=r.powerValid&&r.powerUnit==2;options.horsepower.value=r.power;options.horsepower.at=r.at;options.torqueLbFt.valid=r.torqueValid&&r.torqueUnit==2;options.torqueLbFt.value=r.torque;options.torqueLbFt.at=r.at;if(log){fprintf(log,"{\"factory_sport\":true,\"power_valid\":%s,\"torque_valid\":%s,\"power\":%.3f,\"torque\":%.3f}\n",options.horsepower.valid?"true":"false",options.torqueLbFt.valid?"true":"false",r.power,r.torque);
#ifndef SUPRA_V22
fflush(log);
#endif
}}
#else
(void)sport;
#endif
// Sample the presentation clock after taking asynchronous source snapshots.
// A callback arriving during collection must not look future-dated by1ms.
options.nowMs=now();
#ifdef SUPRA_V22
if(wide&&boost){options.factoryDiagnostics=boost->factoryDiagnostics;options.gearValidated=true;options.gear=verifiedManualGearDisplay(boost->gear,options.nowMs,boost->gear.factoryDiagnostics?400:300);if(log)fprintf(log,"{\"manual_gear\":true,\"raw\":%u,\"valid\":%s,\"gear\":%.0f,\"gear_sample_ms\":%llu}\n",boost->gear.raw,options.gear.valid?"true":"false",options.gear.value,(unsigned long long)boost->gear.at);}
#endif
#ifdef SUPRA_V22
options.shiftEnabled=shiftEnabled;
#endif
static V2ShiftPhase shiftPhase;if(wide)shiftPhase.apply(u.frame,options);
#ifdef SUPRA_DUAL_DISPLAY
if(wide)collectCluster(rpm,stamp,u.frame,options,boost);
#endif
#ifdef SUPRA_V22
nextFlashWake=wide&&options.shiftPhaseValid&&options.shiftMode==V2WideOptions::Flash?options.shiftOnsetMs+125*((options.nowMs-options.shiftOnsetMs)/125+1):0;
if(wide){
 #ifdef SUPRA_V24
 metricSnapshot(log,u.frame,options,boost);
#endif
 static Bytes previousPixels,previousEncoded;Bytes pixels;
#ifdef SUPRA_MINIMAL_HUD
 static MinimalSpeedAlert speedAlert;MinimalOptions minimal=minimalOptions(preferences.style,preferences.minimal);
 Sample speed=options.extra.samples[MetricSpeed-MetricOil];minimal.speedQualified=speed.factoryDiagnostics;
 pixels=minimalHudBitmap(u.frame,options,speed,minimal,speedAlert);
 if(log)fprintf(log,"{\"minimal_mode\":%u,\"speed_valid\":%s,\"speed_source_ms\":%llu,\"speed_mph\":%.3f,\"speed_limit_mph\":%u}\n",minimal.mode,minimalSpeedFresh(speed,minimal,options.nowMs)?"true":"false",(unsigned long long)speed.at,speed.value,minimal.thresholdMph);
#else
 pixels=tachBitmapV2Wide(u.frame,options);
#endif
 if(pixels!=previousPixels){previousEncoded=encodeRle(pixels,true);previousPixels.swap(pixels);}
 return previousEncoded;
}
#endif
return encodeRle(wide?tachBitmapV2Wide(u.frame,options):(v2?tachBitmapV2(u.frame):tachBitmapSport(u.frame)),true);}
static bool disabled(){const char* p=getenv("SUPRA_HUD_DISABLE_FILE");return p&&*p&&access(p,F_OK)==0;}
static void heartbeatCheck(){
 const char* path=getenv("SUPRA_HUD_HEARTBEAT");if(!path||!*path)return;
 FILE* f=fopen(path,"r");unsigned long long t=0;int n=f?fscanf(f,"%llu",&t):0;if(f)fclose(f);
 uint64_t current=now();if(n!=1||current<t||current-t>1500)fail("supervisor heartbeat lost");
}
static void acquireAdmission(Monitor& monitor){
 const char* path=getenv("SUPRA_HUD_BROKER_SOCKET");if(!path||!*path)return;
 sockaddr_un a;memset(&a,0,sizeof(a));a.sun_family=AF_UNIX;if(strlen(path)>=sizeof(a.sun_path))fail("admission path");strcpy(a.sun_path,path);
 Fd fd;fd.fd=socket(AF_UNIX,SOCK_STREAM,0);if(fd.fd<0||fcntl(fd.fd,F_SETFL,O_NONBLOCK))fail("admission unavailable");
 int connected=connect(fd.fd,(sockaddr*)&a,sizeof(a));if(connected<0&&errno!=EINPROGRESS)fail("admission unavailable");
 if(connected<0){uint64_t deadline=now()+1000;bool ready=false;while(now()<deadline){monitor.controlPump();if(monitor.yield)fail("factory_navigation_request");fd_set w;FD_ZERO(&w);FD_SET(fd.fd,&w);timeval t;t.tv_sec=0;t.tv_usec=1000;if(select(fd.fd+1,0,&w,0,&t)>0){int error=0;socklen_t len=sizeof(error);if(getsockopt(fd.fd,SOL_SOCKET,SO_ERROR,&error,&len)||error)fail("admission unavailable");ready=true;break;}}if(!ready)fail("admission unavailable");}
 unsigned char request[14]={'A','C','Q','U','I','R','E','1',0,0,0,0,0,0};for(unsigned i=0;i<4;++i)request[8+i]=(monitor.ownAddress>>(24-8*i))&255;request[12]=monitor.port>>8;request[13]=monitor.port&255;
 if(send(fd.fd,request,sizeof(request),0)!=(ssize_t)sizeof(request))fail("admission request");
 char reply[8];unsigned at=0;uint64_t end=now()+1000;
 while(now()<end&&at<sizeof(reply)){monitor.controlPump();if(monitor.yield)fail("factory_navigation_request");ssize_t n=recv(fd.fd,reply+at,sizeof(reply)-at,0);if(n>0){at+=n;if(at==3&&!memcmp(reply,"GO\n",3))return;if(at>=5)break;}else if(n==0)break;else if(errno!=EAGAIN&&errno!=EINTR)break;usleep(1000);}
 fail("admission_denied");
}
static void checkpoint(Ric& r){heartbeatCheck();r.monitor.guard();if(disabled())fail("disabled");if(r.monitor.yield)fail("factory_navigation_request");if(stopped)fail("signal");}
static void fresh(uint64_t stamp){if(now()<stamp||now()-stamp>300)fail("RPM stale");}
#ifdef SUPRA_FACTORY_DIAGNOSTICS
#include "factory_diagnostic_probe.inc"
#endif
static int workerMain(int argc,char** argv){
#if defined(SUPRA_FACTORY_RPM) && defined(__QNXNTO__)
 // QNX dlopen dependencies require the loader path at process startup.
 // Re-exec only this worker, before sockets, threads, admission or drawing.
 const char* libraryPath="/opt/sys/lib:/boot/lib:/lib";
 const char* currentPath=getenv("LD_LIBRARY_PATH");
 if(!currentPath||strcmp(currentPath,libraryPath)){
  if(setenv("LD_LIBRARY_PATH",libraryPath,1))return 2;
  execv(argv[0],argv);return 2;
 }
#endif
 if(argc==2 && !strcmp(argv[1],"--self-check-boost-diagnostics")){
  PressureTrace trace;trace.did=0x4205;trace.requested=4294967296ULL;trace.error=-5;trace.stage="offline_self_check";trace.reason="no vehicle I/O";
  std::string body="{\"unsigned_max\":"+boostUnsigned(~uint64_t(0))+",\"signed_min\":"+boostSigned(-int64_t(9223372036854775807LL)-1)+","+trace.fields(4294967303ULL)+"}";
  puts(body.c_str());return body.find("\"did\":16901,")==std::string::npos?2:0;
 }
 if(argc==2 && !strcmp(argv[1],"--self-check")){
  try{Bytes raw(21600,0);for(unsigned i=3;i<raw.size();i+=4)raw[i]=255;Bytes image=encodeRle(raw,true);if(image.empty())return 2;puts("{\"self_check\":true,\"vehicle_io\":false}");return 0;}catch(...){return 2;}
 }
#ifdef SUPRA_FACTORY_RPM
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 if(argc==2&&!strcmp(argv[1],"--probe-factory-diagnostic-identity"))return factoryDiagnosticProbe(0);
 if(argc==3&&!strcmp(argv[1],"--probe-factory-diagnostic-metrics"))return factoryDiagnosticProbe(argv[2]);
#endif
 if(argc==2 && !strcmp(argv[1],"--probe-factory-rpm")){
  signal(SIGPIPE,SIG_IGN);Monitor monitor;
  try{for(unsigned i=0;i<100;++i){uint64_t stamp;double rpm=rpmSample(0,0,stamp,monitor);fresh(stamp);printf("{\"factory_rpm\":%.2f,\"sample_ms\":%llu}\n",rpm,(unsigned long long)stamp);fflush(stdout);usleep(100000);}return 0;}catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 2;}
 }
#endif
 if(argc==4 && !strcmp(argv[1],"--probe-rpm")){
  signal(SIGPIPE,SIG_IGN);Monitor monitor;unsigned valid=0;
  try{for(unsigned i=0;i<40;++i){uint64_t stamp;double rpm=rpmSampleRaw(argv[2],argv[3],stamp,monitor);fresh(stamp);if(!(rpm>=0&&rpm<=7700))fail("RPM outside display bounds");++valid;printf("{\"rpm\":%.2f,\"sample_ms\":%llu,\"latency_ms\":%llu}\n",rpm,(unsigned long long)stamp,(unsigned long long)(now()-stamp));fflush(stdout);while(now()<stamp+250)usleep(5000);}printf("{\"rpm_probe_passed\":true,\"valid\":%u,\"hud_writes\":0}\n",valid);return 0;}catch(const std::exception& e){fprintf(stderr,"RPM probe failed: %s\n",e.what());return 2;}
 }

 if(argc==4&&!strcmp(argv[1],"--probe-boost-candidate")){
  signal(SIGPIPE,SIG_IGN);Monitor monitor;BoostReader reader;unsigned valid=0;
  for(unsigned i=0;i<40;++i){uint64_t stamp=now();BoostCandidate b=reader.sample(argv[2],argv[3],monitor,stdout);if(b.valid())++valid;if(reader.failures>=3)break;while(now()<stamp+250)usleep(5000);}
  printf("{\"boost_probe_completed\":true,\"valid_pairs\":%u,\"hud_writes\":0,\"conversion_validated\":false}\n",valid);return valid==40?0:2;
 }

 bool v2Continuous=argc==9&&!strcmp(argv[1],"--continuous-v2-wide-combined");
 if(v2Continuous&&(!getenv("SUPRA_HUD_BROKER_SOCKET")||!getenv("SUPRA_HUD_HEARTBEAT")))return 64;
 bool combined=v2Continuous||(argc==9&&!strcmp(argv[1],"--parked-v2-wide-combined-candidate"));
 bool sport=combined||(argc==9&&!strcmp(argv[1],"--parked-v2-wide-sport-candidate"));
#ifndef SUPRA_FACTORY_RPM
 if(sport)return 64;
#endif
 bool wide=sport||(argc==9&&!strcmp(argv[1],"--parked-v2-wide-guidance-stopped"));
 bool v2=wide||(argc==9&&(!strcmp(argv[1],"--parked-v2-guidance-stopped")||!strcmp(argv[1],"--parked-v2-boost-candidate")));
 const char* shiftMode=getenv("SUPRA_V2_SHIFT_MODE");if(wide&&shiftMode&&strcmp(shiftMode,"steady")&&strcmp(shiftMode,"flash"))return 64;
 bool boostMode=v2&&!strcmp(argv[1],"--parked-v2-boost-candidate");
 bool continuous=v2Continuous||(argc==9&&!strcmp(argv[1],"--continuous-parked-guidance-stopped"));
 if(argc!=9 || (!continuous && !v2 && strcmp(argv[1],"--parked-guidance-stopped"))){fprintf(stderr,"No connections made. Parked candidate only:\n%s --parked-guidance-stopped PROFILE LOCAL_IP GATEWAY_IP CLUSTER_IP MONITOR_INTERFACE SECONDS NEW_JOURNAL\nV2 layout: 1..120 seconds; explicit boost candidate: 1..30 seconds.\nNo autostart; navigation activity stops writes without canceling factory state.\n",argv[0]);return 64;}
 char* end=0;long seconds=strtol(argv[7],&end,10);if(!end||*end||(continuous?seconds!=0:(seconds<1||seconds>((v2&&!boostMode&&!sport)?120:30))))return 64;
 signal(SIGINT,stop);signal(SIGTERM,stop);signal(SIGPIPE,SIG_IGN);Ric ric;AsyncBoost asyncBoost;Profile profile;bool graph=false,owned[2]={false,false},clean=true;unsigned visible=0x01000009,frames=0,removalPending=0;std::string reason="duration_complete";uint64_t stamp=0;const char* rpmStage="initialization";
#ifdef SUPRA_DUAL_DISPLAY
 ClusterProcess cluster;DualDisplayConfiguration dual;bool clusterOwned=false;bool hudEnabled=true;uint64_t configAt=0;
#endif
 try{
#ifdef SUPRA_DUAL_DISPLAY
  if(!dualTrialEvent("worker","begin"))fail("trial evidence unavailable");
#endif
  if(disabled())fail("disabled");profile=readProfile(argv[2]);int logfd=::open(argv[8],O_WRONLY|O_CREAT|O_EXCL,0600);if(logfd<0)fail("new journal required");ric.log=fdopen(logfd,"w");if(!ric.log){close(logfd);fail("journal");}
  #ifdef SUPRA_TEST
  const char* beforeControl=getenv("SUPRA_TEST_BEFORE_CONTROL_US");if(beforeControl)usleep((unsigned)strtoul(beforeControl,0,10));
#endif
  ric.monitor.listenControl(argv[8]);
  connectTo(ric.connection,argv[5],30502,0,now()+2000);if(wide){int one=1;if(setsockopt(ric.connection.fd,IPPROTO_TCP,TCP_NODELAY,&one,sizeof(one)))fail("TCP_NODELAY unavailable");}sockaddr_in address;socklen_t len=sizeof(address);if(getsockname(ric.connection.fd,(sockaddr*)&address,&len))fail("local port");ric.monitor.open(argv[6],argv[5],ntohs(address.sin_port),ntohl(address.sin_addr.s_addr));
  acquireAdmission(ric.monitor);heartbeatCheck();
#ifdef SUPRA_DUAL_DISPLAY
  dual.read();if(!dual.active())fail("cluster_configuration_changed");hudEnabled=dual.hud;
  if(dual.independent()){
   if(!wide||!combined)fail("dual display requires combined worker");
   if(ric.call(2,clusterPresence(),2000)[0])fail("cluster resource in use");
   clusterOwned=true;ric.empty(3,clusterDescriptor(),DRAW_ACK_MS);
   if(!ric.call(2,clusterPresence(),DRAW_ACK_MS)[0])fail("cluster resource absent");
   const char* helper=getenv("SUPRA_CLUSTER_PRODUCER");
   if(!cluster.start(helper,argv[3],argv[5]))fail("cluster producer start");
   if(ric.log)fprintf(ric.log,"{\"cluster_process\":%ld}\n",(long)cluster.pid());
   uint64_t readyBy=now()+3500;
   while(now()<readyBy&&!cluster.ready()){checkpoint(ric);if(!cluster.observe())fail("cluster producer initialization");usleep(1000);}
   if(!cluster.ready())fail("cluster producer readiness timeout");
   profile=clusterProfile(profile,hudEnabled);
  }
#endif
  // Only the two resources this worker may create/remove must be free.
  // Factory images in slots 0..7 do not grant or revoke model ownership.
  for(unsigned id=0x01000008;id<=0x01000009;++id)if(ric.check(id,2000)){fprintf(stderr,"occupied tach bitmap: 0x%08x; no images created\n",id);fail("bitmap pool in use");}
#ifdef SUPRA_FACTORY_RPM
  bool sportDemand=true;
#ifdef SUPRA_V24
  if(wide){V22FramePreferences selected;selected.refresh(now());sportDemand=selected.needsFactorySport();
#ifdef SUPRA_DUAL_DISPLAY
 sportDemand=(dual.hud&&sportDemand)||(clusterMetricDemand(dual.cluster)&((1U<<MetricPower)|(1U<<MetricTorque)));
#endif
 }
#endif
  if(sport&&!startFactorySport(sportDemand))fail("sport_transport:factory feed unavailable");
#endif
  BoostReader boostReader;BoostCandidate boost;if(combined)asyncBoost.start(argv[3],argv[4],argv[8]);if(boostMode)boost=boostReader.sample(argv[3],argv[4],ric.monitor,ric.log);
  rpmStage="initial_source_read";double rpm=rpmSample(argv[3],argv[4],stamp,ric.monitor);rpmStage="initial_render";if(combined)boost=asyncBoost.snapshot();Bytes image=frame(rpm,stamp,v2,(boostMode||combined)?&boost:0,ric.log,wide,sport);rpmStage="initial_upload";checkpoint(ric);
#ifdef SUPRA_DUAL_DISPLAY
  if(dual.independent()&&!cluster.publish(dual.cluster,dualSamples,now()))fail("cluster snapshot publication");
  if(hudEnabled){
#endif
  owned[1]=true;ric.empty(3,bitmapBody(visible,image,wide?230:150),DRAW_ACK_MS);if(!ric.check(visible,DRAW_ACK_MS))fail("upload absent");
#ifdef SUPRA_DUAL_DISPLAY
  }
#endif
  fresh(stamp);
  for(unsigned i=0;i<profile.setup.size();++i){rpmStage="setup_sample_check";fresh(stamp);checkpoint(ric);graph=true;ric.empty(profile.setup[i].method,profile.setup[i].body,DRAW_ACK_MS);}++frames;
  #ifdef SUPRA_V24
  metricOutcome(ric.log,"setup_ack");
#endif
  Bytes lastImage=image;uint64_t lastUpload=now();
  uint64_t deadline=continuous?~uint64_t(0):now()+seconds*1000;
  while(!stopped&&!disabled()&&!ric.monitor.yield&&now()<deadline){
#ifdef SUPRA_DUAL_DISPLAY
   if(!configAt||now()-configAt>=100){DualDisplayConfiguration latest;latest.read();configAt=now();if(!dual.sameOwnership(latest))fail("cluster_configuration_changed");dual=latest;}
   if(dual.independent()&&!cluster.observe())fail("cluster producer ended");
#endif
#ifdef SUPRA_FACTORY_DIAGNOSTICS
   if(combined&&asyncBoost.recoveryNeeded()){
    // Honor a concurrent factory/STOP request before initiating self-recovery.
    checkpoint(ric);if(ric.monitor.yield||stopped||disabled())break;
    if(asyncBoost.recoveryNeeded())fail("diagnostic_transport:reply stuck");
   }
#endif
   uint64_t cycleStart=now();unsigned next=visible==0x01000009?0x01000008:0x01000009;if(boostMode)boost=boostReader.sample(argv[3],argv[4],ric.monitor,ric.log);rpmStage="source_read";rpm=rpmSample(argv[3],argv[4],stamp,ric.monitor);rpmStage="render";if(combined)boost=asyncBoost.snapshot();image=frame(rpm,stamp,v2,(boostMode||combined)?&boost:0,ric.log,wide,sport);fresh(stamp);checkpoint(ric);
   // Wide V2 checks fresh inputs every cycle. Suppress identical uploads only;
   // changed pixels (including expiry/flash) bypass the500ms refresh limit.
   // V1 and narrow V2 retain their original upload behavior.
   const bool upload=(!wide||image!=lastImage||cycleStart-lastUpload>=500)
#ifdef SUPRA_DUAL_DISPLAY
    &&hudEnabled
#endif
    ;
#ifdef SUPRA_DUAL_DISPLAY
   if(dual.independent()&&!cluster.publish(dual.cluster,dualSamples,now()))fail("cluster snapshot publication");
#endif
   if(upload){rpmStage="inactive_presence";if(ric.check(next,DRAW_ACK_MS))fail("next bitmap in use");checkpoint(ric);
#if defined(SUPRA_V22) && defined(SUPRA_FACTORY_RPM)
   // The presence query is read-only and has completed with an exact reply.
   // If it aged an UNSENT frame, rebuild from an actual newer source receipt.
   // Never relabel old pixels with a new timestamp, extend freshness, or retry
   // an uncertain upload. All post-upload/selection freshness gates remain.
   if(wide&&now()>=stamp&&now()-stamp>100){
    Sample latest=latestFactoryRpm();uint64_t at=now();
    if(latest.valid&&latest.at>stamp&&at>=latest.at&&at-latest.at<=300){
     uint64_t oldStamp=stamp;stamp=latest.at;rpm=latest.value;
     rpmStage="refresh_before_upload";if(combined)boost=asyncBoost.snapshot();
     image=frame(rpm,stamp,v2,(boostMode||combined)?&boost:0,ric.log,wide,sport);fresh(stamp);checkpoint(ric);
     if(ric.log)fprintf(ric.log,"{\"frame_refresh_after_precheck\":true,\"old_sample_ms\":%llu,\"new_sample_ms\":%llu,\"at_ms\":%llu}\n",(unsigned long long)oldStamp,(unsigned long long)stamp,(unsigned long long)now());
    }
   }
#endif
   if(wide)fresh(stamp);rpmStage="inactive_upload";owned[next-0x01000008]=true;ric.empty(3,bitmapBody(next,image,wide?230:150),DRAW_ACK_MS);rpmStage="uploaded_presence";if(!ric.check(next,DRAW_ACK_MS))fail("upload absent");fresh(stamp);checkpoint(ric);
   rpmStage="selection_ack";Bytes road=profile.setup[4].body;set32(road,32,next);ric.empty(14,road,DRAW_ACK_MS);
#ifdef SUPRA_V24
   metricOutcome(ric.log,"selection_ack");
#endif
#ifdef SUPRA_V22
   if(ric.log){const uint64_t ackAt=now();fprintf(ric.log,"{\"frame_selected\":true,\"sample_ms\":%llu,\"ack_ms\":%llu,\"source_to_ack_ms\":%llu}\n",(unsigned long long)stamp,(unsigned long long)ackAt,(unsigned long long)(ackAt-stamp));}
#endif
   fresh(stamp);rpmStage="old_resource_removal";ric.empty(8,removeBody(visible),DRAW_ACK_MS);removalPending=visible;if(ric.check(visible,DRAW_ACK_MS))fail("old image retained");owned[visible-0x01000008]=false;removalPending=0;visible=next;++frames;lastImage=image;lastUpload=now();}
   #ifdef SUPRA_V24
   if(!upload)metricOutcome(ric.log,"unchanged_not_uploaded");
#endif
   if(wide&&ric.log)fprintf(ric.log,"{\"v2_upload\":%s}\n",upload?"true":"false");
   if(ric.log){fprintf(ric.log,"{\"rpm\":%.2f,\"sample_ms\":%llu,\"frame\":%u}\n",rpm,(unsigned long long)stamp,frames);
#ifndef SUPRA_V22
fflush(ric.log);
#endif
}
#ifdef SUPRA_V22
   ric.journal.service(ric.log,now());
#endif
   rpmStage="source_wait";while(!stopped&&!disabled()&&!ric.monitor.yield&&now()<deadline&&now()<(wide?cycleStart:(boostMode?cycleStart:stamp))+(wide?100:250)){ric.monitor.guard();
#if defined(SUPRA_V22) && defined(SUPRA_FACTORY_RPM)
    if(wide&&(latestFactoryRpm().at>stamp||(nextFlashWake&&now()>=nextFlashWake)))break;
#endif
#if defined(SUPRA_FACTORY_RPM_FAST) && defined(SUPRA_FACTORY_RPM)
    if(wide){if(waitFactoryRpm(stamp,5))break;}else usleep(5000);
#else
    usleep(5000);
#endif
   }
  }
  if(disabled())reason="disabled";else if(stopped)reason="signal";else if(ric.monitor.yield)reason="factory_navigation_request";
 }catch(const ReadReplyRecovered& e){
  // A successful removal ACK followed by an exactly validated ABSENT reply
  // completes ownership release even when that read crossed its deadline.
  // Do not issue a second removal, and never infer this from an uncertain write.
  if(removalPending>=0x01000008&&removalPending<=0x01000009&&e.resource==removalPending&&!e.present){owned[removalPending-0x01000008]=false;ric.note("resource_removal_confirmed_late","",0);}
  reason=disabled()?"disabled":stopped?"signal":ric.monitor.yield?"factory_navigation_request":e.what();}
 catch(const std::exception& e){reason=e.what();}
#if defined(SUPRA_V22) && defined(SUPRA_FACTORY_RPM)
 // Snapshot before flushing journals or joining telemetry: neither may move
 // the observation away from the actual failing stage.
 FactoryRpmStatus exitRpm=factoryRpmStatus();
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 FactoryDiagnosticStatus exitDiagnostic=factoryDiagnosticStatus();
#endif
#else
 (void)rpmStage;
#endif
#ifdef SUPRA_V22
 ric.journal.service(ric.log,now(),true);
#endif
#ifdef SUPRA_DUAL_DISPLAY
 bool producerClean=cluster.stop();
 if(ric.log)fprintf(ric.log,"{\"cluster_producer_cleanup\":%s,\"cluster_snapshots\":%u,\"cluster_dropped_snapshots\":%u}\n",producerClean?"true":"false",cluster.sent,cluster.dropped);
#endif
 asyncBoost.shutdown();
 // Passive detection is revocation, not permission to cancel shared factory models.
 // Never send state5/state0 after foreign activity, capture loss or uncertain I/O.
 try{ric.monitor.pump();}catch(...){ric.monitor.unhealthy=true;}
 if(ric.uncertain||ric.monitor.foreign||ric.monitor.unhealthy){clean=!graph&&!owned[0]&&!owned[1];}
 else{
  ric.cleaning=true;
  if(graph){for(unsigned i=0;i<profile.cleanup.size();++i){try{ric.empty(profile.cleanup[i].method,profile.cleanup[i].body,2000);}catch(...){clean=false;break;}}}
  if(clean)for(unsigned i=0;i<2;++i)if(owned[i]){try{unsigned id=0x01000008+i;ric.empty(8,removeBody(id),2000);if(ric.check(id,2000))fail("cleanup image retained");owned[i]=false;}catch(...){clean=false;break;}}
 }
 if(owned[0]||owned[1])clean=false;
#ifdef SUPRA_DUAL_DISPLAY
 if(clusterOwned){
  if(producerClean&&clean&&!ric.uncertain&&!ric.monitor.foreign&&!ric.monitor.unhealthy){try{ric.empty(8,clusterRemoval(),2000);if(ric.call(2,clusterPresence(),2000)[0])fail("cluster retained");clusterOwned=false;}catch(...){clean=false;}}
  else clean=false;
 }
 if(clusterOwned||!producerClean)clean=false;
#endif
#ifdef SUPRA_DUAL_DISPLAY
 if(!dualTrialEvent("worker","cleanup",cluster.pid(),clean?1:0))clean=false;
#endif
 ric.monitor.finishControl(clean);
#ifdef SUPRA_TEST
 const char* exitDelay=getenv("SUPRA_TEST_EXIT_DELAY_US");if(exitDelay&&clean){unlink(ric.monitor.controlPath.c_str());usleep((unsigned)strtoul(exitDelay,0,10));}
#endif
 #if defined(SUPRA_V22) && defined(SUPRA_FACTORY_RPM)
 std::string rpmFields="\"rpm_exit_state\":true,\"reason\":"+jsonString(reason)+",\"snapshot_ms\":"+boostUnsigned(exitRpm.observedMs)+
  ",\"stage\":"+jsonString(rpmStage)+",\"frame_sample_ms\":"+boostUnsigned(stamp)+",\"latest_sample_ms\":"+boostUnsigned(exitRpm.sampleMs)+",\"latest_sample_valid\":"+(exitRpm.sampleValid?"true":"false")+
  ",\"poll_send_function\":"+boostUnsigned(exitRpm.pollSendFunction)+",\"poll_send_fblock\":"+boostUnsigned(exitRpm.pollSendFblock)+",\"poll_send_wait_ms\":"+boostUnsigned(exitRpm.pollSendWaitMs)+
  ",\"poll_send_start_ms\":"+boostUnsigned(exitRpm.pollSendStartMs)+",\"poll_send_end_ms\":"+boostUnsigned(exitRpm.pollSendEndMs)+",\"poll_send_waiting\":"+(exitRpm.pollSendWaiting?"true":"false")+
  ",\"poll_send_in_flight\":"+(exitRpm.pollSendInFlight?"true":"false")+",\"poll_send_ok\":"+(exitRpm.pollSendOK?"true":"false")+",\"poll_send_errors\":"+boostUnsigned(exitRpm.pollSendErrors)+
  ",\"last_request_ms\":"+boostUnsigned(exitRpm.lastRequestMs)+",\"last_any_callback_ms\":"+boostUnsigned(exitRpm.lastCallbackMs)+",\"last_valid_ms\":"+boostUnsigned(exitRpm.lastValidMs)+
  ",\"poll_ms\":"+boostUnsigned(exitRpm.pollMs)+",\"send_start_ms\":"+boostUnsigned(exitRpm.sendStartMs)+",\"send_end_ms\":"+boostUnsigned(exitRpm.sendEndMs)+
  ",\"registered\":"+(exitRpm.registered?"true":"false")+",\"registry\":"+(exitRpm.registry?"true":"false")+",\"subscribed\":"+(exitRpm.subscribed?"true":"false")+
  ",\"pending\":"+(exitRpm.pending?"true":"false")+",\"send_in_flight\":"+(exitRpm.sendInFlight?"true":"false")+
  ",\"requests\":"+boostUnsigned(exitRpm.requests)+",\"replies\":"+boostUnsigned(exitRpm.replies)+",\"rejected\":"+boostUnsigned(exitRpm.rejected)+",\"send_errors\":"+boostUnsigned(exitRpm.sendErrors)+",\"resets\":"+boostUnsigned(exitRpm.resets);
 TripJournal exitTrip;exitTrip.critical(rpmFields,now());if(ric.log)fprintf(ric.log,"{%s}\n",rpmFields.c_str());
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 std::string diagnosticFields="\"diagnostic_exit_state\":true,\"reason\":"+jsonString(reason)+",\"snapshot_ms\":"+boostUnsigned(exitRpm.observedMs)+
  ",\"generation\":"+boostUnsigned(exitDiagnostic.generation)+",\"dispatch_ms\":"+boostUnsigned(exitDiagnostic.dispatchMs)+
  ",\"state\":"+boostUnsigned(exitDiagnostic.state)+",\"abandoned\":"+(exitDiagnostic.abandoned?"true":"false")+
  ",\"poisoned\":"+(exitDiagnostic.poisoned?"true":"false");
 exitTrip.critical(diagnosticFields,now());if(ric.log)fprintf(ric.log,"{%s}\n",diagnosticFields.c_str());
#endif
#endif
 fprintf(stdout,"{\"reason\":\"%s\",\"frames\":%u,\"cleanup_verified\":%s,\"factory_activity\":%s,\"monitor_unknown\":%s,\"automatic_resume\":false,\"shared_instance_preserved\":true}\n",reason.c_str(),frames,clean?"true":"false",ric.monitor.foreign?"true":"false",ric.monitor.unhealthy?"true":"false");
 return clean&&(reason=="duration_complete"||reason=="signal"||reason=="factory_navigation_request"||reason=="disabled"
#ifdef SUPRA_DUAL_DISPLAY
 ||reason=="cluster_configuration_changed"
#endif
 )?0:2;
}

int main(int argc,char** argv){
 int result=workerMain(argc,argv);
#if defined(SUPRA_FACTORY_RPM) && defined(__QNXNTO__)
 // workerMain has completed HUD cleanup and destroyed its local sockets.
 // The factory DSI library owns live background threads without a join API;
 // do not run process-wide C++ destructors concurrently with those threads.
 fflush(stdout);fflush(stderr);_exit(result);
#endif
 return result;
}
