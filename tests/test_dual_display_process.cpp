#include "dual_display_process.hpp"
#include <cassert>
#include <stdio.h>
#include <sys/resource.h>
int main(int argc,char**argv){
 assert(argc==2);
 int leaked=open("/dev/null",O_RDONLY);assert(leaked>=0);assert(dup2(leaked,55)==55);close(leaked);
 const char* modes[]={"normal","slow","unclean","noack","hang"};
 unsigned drops=0;uint64_t worst=0;
 for(unsigned i=0;i<5;++i){
  assert(!setenv("DUAL_CHILD_CASE",modes[i],1));supra::ClusterProcess p;assert(p.start(argv[1],"127.0.0.1","127.0.0.1"));
  uint64_t until=supra::dualNow()+2500;
  while(p.observe()&&!p.ready()&&supra::dualNow()<until)usleep(1000);
  if(i<3||i==4){assert(p.ready());supra::ClusterDashboard c;c.mode=c.Independent;supra::ClusterSamples s;
   uint64_t t=supra::dualNow();s.value[0].at=t;s.value[0].valid=true;s.value[0].value=4200;
   for(unsigned j=0;j<1000;++j){uint64_t start=supra::dualNow();bool published=p.publish(c,s,t+j*50);if(!published)fprintf(stderr,"publish failed case=%s index=%u errno=%d sent=%u dropped=%u ready=%u\n",modes[i],j,errno,p.sent,p.dropped,unsigned(p.ready()));assert(published);uint64_t duration=supra::dualNow()-start;if(duration>worst)worst=duration;}
   if(i==1){assert(p.dropped>0);drops=p.dropped;}
  }else assert(!p.ready());
  bool clean=p.stop(1000);if(clean!=(i<2))fprintf(stderr,"stop failed case=%s clean=%u errno=%d\n",modes[i],unsigned(clean),errno);assert(clean==(i<2));
  if(i==4){assert(kill(p.pid(),0)==0);assert(kill(p.pid(),SIGKILL)==0);int status=0;assert(waitpid(p.pid(),&status,0)==p.pid());assert(WIFSIGNALED(status));}
 }
 // Failed exec cannot masquerade as clean cleanup or readiness.
 supra::ClusterProcess missing;assert(missing.start("/does-not-exist/dual-helper","127.0.0.1","127.0.0.1"));assert(!missing.stop(1000));
 supra::ClusterMessage m;m.sequence=1;m.sentAt=100;m.settings.mode=m.settings.Independent;assert(m.valid(100));assert(!m.valid(99));assert(!m.valid(601));m.reserved=1;assert(!m.valid(100));
 close(55);printf("PASS child isolation, bounded nonblocking publication, queue drops=%u max_publish_ms=%llu, exact stop, unclean/noack/exec failure, fd isolation, message bounds\n",drops,(unsigned long long)worst);
 assert(worst<25);
}
