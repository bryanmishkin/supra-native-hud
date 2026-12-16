// Process-boundary fixture only. No Screen/network/telemetry implementation.
#include "dual_display_process.hpp"
#include <stdio.h>
int main(int argc,char**argv){
 if(argc!=5||strcmp(argv[1],"--owned-channel")||strcmp(argv[2],"3"))return 64;
 const char* mode=getenv("DUAL_CHILD_CASE");if(!mode)return 64;
 // File descriptor55 is deliberately open in the parent. It must not leak.
 if(fcntl(55,F_GETFD)>=0)return 66;
 // This deliberately uses stdout: ClusterProcess must redirect it away from
 // the parent's strict worker-result stream while retaining the diagnostic.
 puts("CHILD_DIAGNOSTIC_STDOUT");fflush(stdout);
 if(!strcmp(mode,"noack"))return 0;
 supra::ClusterReply r={1,1,0,0};if(send(3,&r,sizeof(r),0)!=sizeof(r))return 65;
 if(!strcmp(mode,"slow"))usleep(400000);
 uint64_t end=supra::dualNow()+3000;
 while(supra::dualNow()<end){supra::ClusterMessage m;ssize_t n=recv(3,&m,sizeof(m),0);
  if(n==sizeof(m)&&m.kind==m.Stop){if(!strcmp(mode,"hang")){signal(SIGTERM,SIG_IGN);for(;;)usleep(10000);}
   r.state=r.Stopped;r.clean=strcmp(mode,"unclean")!=0;send(3,&r,sizeof(r),0);return 0;}
  if(n==sizeof(m)){++r.posts;if(!m.valid(m.sentAt))return 67;}
  else if(n<0&&(errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR))usleep(1000);
  else return 68;
 }
 return 69;
}
