#ifndef SUPRA_DUAL_DISPLAY_PROCESS_HPP
#define SUPRA_DUAL_DISPLAY_PROCESS_HPP
#include "dual_display_contract.hpp"
#include <sys/socket.h>
#include <sys/wait.h>
#include <signal.h>
#include <fcntl.h>
#include <time.h>
namespace supra {
inline uint64_t dualNow(){timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))return 0;return uint64_t(t.tv_sec)*1000+t.tv_nsec/1000000;}
// Rendering, Screen IPC and B009 I/O never execute in the RPM thread. This
// object publishes one bounded nonblocking datagram; full queues drop snapshots.
// A failed/unknown child cannot produce a CLEAN handoff acknowledgement.
class ClusterProcess {
 int fd_;pid_t pid_;bool ready_,terminal_,clean_,exited_;int status_;uint32_t sequence_;uint64_t lastSend_;
 ClusterProcess(const ClusterProcess&);ClusterProcess& operator=(const ClusterProcess&);
public:
 unsigned dropped,sent;
 ClusterProcess():fd_(-1),pid_(0),ready_(false),terminal_(false),clean_(false),exited_(false),status_(0),sequence_(0),lastSend_(0),dropped(0),sent(0){}
 ~ClusterProcess(){if(fd_>=0)::close(fd_);}
 bool start(const char* executable,const char* local,const char* receiver){
  if(pid_||fd_>=0||!executable||!*executable)return false;
  int pair[2];if(socketpair(AF_UNIX,SOCK_DGRAM,0,pair))return false;
  for(unsigned i=0;i<2;++i)if(fcntl(pair[i],F_SETFL,O_NONBLOCK)||fcntl(pair[i],F_SETFD,FD_CLOEXEC)){::close(pair[0]);::close(pair[1]);return false;}
  // Called before factory feed/diagnostic threads start. Child does only
  // async-signal-safe descriptor operations and exec before native libraries.
  long limit=sysconf(_SC_OPEN_MAX);if(limit<4||limit>1048576){::close(pair[0]);::close(pair[1]);return false;}
  pid_t child=fork();
  if(child<0){::close(pair[0]);::close(pair[1]);return false;}
  if(!child){
   // stdout belongs exclusively to the worker's strict terminal-result record.
   // Native Screen/helper diagnostics belong on stderr, including exec errors.
   // Do not weaken workerOutcome parsing to accept unrelated helper output.
   if(dup2(STDERR_FILENO,STDOUT_FILENO)!=STDOUT_FILENO)_exit(126);
   ::close(pair[0]);if(pair[1]!=3){if(dup2(pair[1],3)!=3)_exit(126);::close(pair[1]);}
   if(fcntl(3,F_SETFD,0))_exit(126);
   for(int i=4;i<limit;++i)::close(i);
   execl(executable,executable,"--owned-channel","3",local,receiver,(char*)0);_exit(127);
  }
  ::close(pair[1]);fd_=pair[0];pid_=child;return true;
 }
 pid_t pid()const{return pid_;}
 bool ready()const{return ready_&&!terminal_&&!exited_;}
 bool observe(){
  if(fd_<0||!pid_)return false;
  for(unsigned i=0;i<4&&!terminal_;++i){unsigned char raw[sizeof(ClusterReply)+1];ssize_t n=recv(fd_,raw,sizeof(raw),0);
   if(n<0&&(errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR))break;
   if(n!=sizeof(ClusterReply)){terminal_=true;clean_=false;break;}
   ClusterReply r;memcpy(&r,raw,sizeof(r));
   if(r.version!=ClusterReply::Version||r.clean>1||r.state<r.Ready||r.state>r.Failed||terminal_){terminal_=true;clean_=false;break;}
   if(r.state==r.Ready){if(r.clean||ready_){terminal_=true;clean_=false;break;}ready_=true;}
   else{terminal_=true;clean_=r.clean!=0;ready_=false;}
  }
  if(!exited_){pid_t got=waitpid(pid_,&status_,WNOHANG);if(got==pid_)exited_=true;else if(got<0&&errno!=EINTR){exited_=true;clean_=false;}}
  return !terminal_&&!exited_;
 }
 bool publish(const ClusterDashboard& settings,const ClusterSamples& samples,uint64_t t){
  if(!ready())return false;if(lastSend_&&t>=lastSend_&&t-lastSend_<50)return true;
  ClusterMessage m;m.sequence=++sequence_;if(!m.sequence)m.sequence=++sequence_;m.sentAt=t;m.settings=settings;m.samples=samples;
  if(!m.valid(t))return false;
  ssize_t n=send(fd_,&m,sizeof(m),0);lastSend_=t;
  if(n==sizeof(m)){++sent;return true;}
  if(n<0&&(errno==EAGAIN||errno==EWOULDBLOCK||errno==EINTR||errno==ENOBUFS)){++dropped;return true;}
  return false;
 }
 bool stop(unsigned timeoutMs=800){
  if(!pid_)return true;uint64_t end=dualNow()+timeoutMs;
  ClusterMessage m;m.kind=m.Stop;m.sequence=1;bool requested=terminal_;
  while(dualNow()<end){
   observe();if(terminal_&&exited_)break;
   if(!requested&&fd_>=0){ssize_t n=send(fd_,&m,sizeof(m),0);if(n==sizeof(m))requested=true;}
   usleep(1000);
  }
  observe();bool ok=terminal_&&clean_&&exited_&&WIFEXITED(status_)&&(WEXITSTATUS(status_)==0||WEXITSTATUS(status_)==2);
  if(fd_>=0){::close(fd_);fd_=-1;}return ok;
 }
};
}
#endif
