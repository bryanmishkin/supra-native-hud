// Offline process rehearsal only. The binary refuses a target/native build.
// Reuses actual Resident, worker, cleanup, recovery and factory admission.
// LIFETST1 is an explicitly synthetic test channel, NOT a receiver protocol.
#ifndef SUPRA_TEST
#error Lifecycle input transport is not target qualified
#endif
#define SUPRA_RESIDENT_NO_MAIN
#include "../tools/supra_resident.cpp"
#include "lifecycle_gate.hpp"
int main(int argc,char**argv){
 if(argc!=4||strcmp(argv[3],"test-only"))return 64;
 signal(SIGPIPE,SIG_IGN);signal(SIGINT,stop);signal(SIGTERM,stop);umask(077);
 try{
  std::string root=argv[1],state=argv[2];
  if(!privateDir(root)||mkdir(state.c_str(),0700))fail("new private state required");
  Resident r(root.c_str(),state.c_str());r.beginTrip();r.bindServer();r.capture("test-only");
  std::string channel=state+"/lifecycle.sock";sockaddr_un a;memset(&a,0,sizeof(a));a.sun_family=AF_UNIX;
  if(channel.size()>=sizeof(a.sun_path))fail("test path length");strcpy(a.sun_path,channel.c_str());
  int fd=socket(AF_UNIX,SOCK_STREAM,0);
  if(fd<0||bind(fd,(sockaddr*)&a,sizeof(a))||chmod(channel.c_str(),0600)||listen(fd,8)||fcntl(fd,F_SETFL,O_NONBLOCK)||fcntl(fd,F_SETFD,FD_CLOEXEC))fail("test channel");
  LifecycleGate gate;bool quiescing=true,wasAllowed=false;unsigned idle[2]={0,0};uint64_t stopAt=0;std::string lastState;
  saveText(state+"/ready","test-only\n");
  while(!stopped&&!r.lease.failed()){
   int c=accept(fd,0,0);
   if(c>=0){unsigned char b[36];bool ok=readAll(c,b,sizeof(b),50)&&!memcmp(b,"LIFETST1",8);bool accepted=false;
    if(ok){uint32_t v[7];for(unsigned i=0;i<7;++i)v[i]=uint32_t(b[8+i*4])|(uint32_t(b[9+i*4])<<8)|(uint32_t(b[10+i*4])<<16)|(uint32_t(b[11+i*4])<<24);
     if(v[0]==1)accepted=gate.attach(v[1]);else if(v[0]==2)accepted=gate.detach(v[1]);else if(v[0]==3)accepted=gate.notification(v[1],v[2],v[3],v[4],b+32,v[5]);
    }
    replyText(c,accepted?"OK\n":"REJECT\n");close(c);
   }
   if(gate.permitsApplication()&&!wasAllowed)for(unsigned i=0;i<2;++i)idle[i]=r.lease.idleCommits[i];
   wasAllowed=gate.permitsApplication();
   if(!gate.permitsApplication()&&!quiescing){quiescing=true;r.quit=true;stopAt=now();for(unsigned i=0;i<2;++i)idle[i]=r.lease.idleCommits[i];}
   r.quit=quiescing;if(r.child||gate.permitsApplication()){r.heartbeat();r.status();}r.pump();r.acceptOne();r.reap();
   if(quiescing){
    // Deny acquisition while quiescing, including a child still starting.
    // Do not SIGTERM before the child installs its handlers; require its result.
    // A CLEAN handoff ACK alone is not process completion.
    r.stop();
    r.reap();
    if(r.child&&stopAt&&now()-stopAt>3500){r.lease.fault("lifecycle child exit deadline");break;}
    if(gate.permitsApplication()&&!r.child&&r.cleanupProven&&r.lease.idleCommits[0]>idle[0]&&r.lease.idleCommits[1]>idle[1]){quiescing=false;r.quit=false;stopAt=0;r.lastFactory=now();}
   }
   else{r.refreshDashboard();if(r.dashboardState!=1)r.stop();else r.spawn();}
   std::string current=std::string("{\"allowed\":")+(gate.permitsApplication()?"true":"false")+",\"quiescing\":"+(quiescing?"true":"false")+",\"child\":"+boostUnsigned(r.child)+",\"cleanup\":"+(r.cleanupProven?"true":"false")+",\"starts\":"+boostUnsigned(r.starts)+",\"generation\":"+boostUnsigned(gate.generation())+",\"mode\":"+boostUnsigned(gate.mode())+"}\n";
   if(current!=lastState){saveText(state+"/lifecycle.json",current);lastState=current;}
   if(!r.child&&!gate.permitsApplication()){
    fd_set reads;FD_ZERO(&reads);FD_SET(fd,&reads);FD_SET(r.server,&reads);timeval delay={0,250000};select((fd>r.server?fd:r.server)+1,&reads,0,0,&delay);
   }else usleep(5000);
  }
  r.quit=true;r.stop();uint64_t deadline=now()+3500;while(r.child&&now()<deadline){r.reap();usleep(1000);}
  if(r.child)r.lease.fault("lifecycle shutdown incomplete");
  saveText(state+"/test-outcome.json",std::string("{\"cleanup\":")+(r.cleanupProven&&!r.child?"true":"false")+",\"fault\":"+jsonString(r.lease.reason())+"}\n");
  close(fd);unlink(channel.c_str());return r.lease.failed()?2:0;
 }catch(const std::exception&e){fprintf(stderr,"%s\n",e.what());return 2;}
}
