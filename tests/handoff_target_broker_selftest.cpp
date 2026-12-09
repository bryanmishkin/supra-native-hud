// Isolated QNX handoff qualification. Only private AF_UNIX sockets and a fake
// factory library; no connection to a factory process or receiver.
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <netinet/in.h>
#include <unistd.h>
#include <signal.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <time.h>
#include <errno.h>
struct Message {unsigned size;unsigned char data[32];sockaddr_in destination;bool nullDestination;};
#ifdef TEST_HMI
extern "C" int sendMessage(void*,const void*,void*) __asm__("_ZN6SomeIP22CSomeIPProtocolAdapter13doSendMessageERKSt8weak_ptrI21CSocketSenderReceiverI11CDispatcherS0_EERNS_14CSomeIPMessageE");
static const char* role="hmi";
#else
extern "C" int sendMessage(void*,const void*,void*) __asm__("_ZN6SomeIP22CSomeIPProtocolAdapter13doSendMessageERK8TWeakPtrI21CSocketSenderReceiverI11CDispatcherS0_EERNS_14CSomeIPMessageE");
static const char* role="nav";
#endif
static long long now(){timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))return -1;return (long long)t.tv_sec*1000+t.tv_nsec/1000000;}
static bool exact(int fd,unsigned char* b,unsigned count){unsigned at=0;while(at<count){ssize_t n=read(fd,b+at,count-at);if(n>0)at+=n;else if(n<0&&errno==EINTR)continue;else return false;}return true;}
int main(int argc,char** argv){
 if(argc!=4)return 64;
 const char* mode=argv[2];
 if(strcmp(mode,"clean")&&strcmp(mode,"fragmented")&&strcmp(mode,"lost")&&strcmp(mode,"timeout")&&strcmp(mode,"missing"))return 64;
 alarm(8);
 char broker[100],legacy[100];
 if(snprintf(broker,sizeof(broker),"%s/b",argv[1])>=(int)sizeof(broker)||snprintf(legacy,sizeof(legacy),"%s/l",argv[1])>=(int)sizeof(legacy))return 64;
 bool missing=!strcmp(mode,"missing");
 sockaddr_un address;memset(&address,0,sizeof(address));address.sun_family=AF_UNIX;
 const char* path=missing?legacy:broker;
 if(strlen(path)>=sizeof(address.sun_path))return 64;
 strcpy(address.sun_path,path);
 int server=socket(AF_UNIX,SOCK_STREAM,0);if(server<0)return 2;
 if(bind(server,(sockaddr*)&address,sizeof(address))||listen(server,1)){close(server);return 2;}
 Message m;memset(&m,0,sizeof(m));m.size=32;m.data[0]=0xb0;m.data[1]=6;m.data[3]=3;m.data[19]=200;m.nullDestination=true;
 pid_t child=fork();if(child<0){close(server);unlink(path);return 2;}
 if(child==0){
  alarm(6);signal(SIGPIPE,SIG_IGN);
  int peer=accept(server,0,0);if(peer<0)_exit(2);
  unsigned char h[12],bytes[32];
  if(missing){if(!exact(peer,h,7)||memcmp(h,"YIELD1\n",7))_exit(3);}
  else {if(!exact(peer,h,12)||memcmp(h,"PRE1",4)||h[4]!=(unsigned char)(!strcmp(role,"hmi"))||h[5]||h[6]||h[7]||h[8]||h[9]||h[10]||h[11]!=32||!exact(peer,bytes,32)||memcmp(bytes,m.data,32))_exit(3);}
  if(!strcmp(mode,"timeout"))usleep(3200000);
  else if(strcmp(mode,"lost")){
   if(!strcmp(mode,"fragmented")){if(write(peer,"CL",2)!=2)_exit(4);usleep(20000);if(write(peer,"EAN\n",4)!=4)_exit(4);}
   else if(write(peer,"CLEAN\n",6)!=6)_exit(4);
  }
  close(peer);close(server);_exit(0);
 }
 close(server);
 unsetenv("SUPRA_HUD_DISABLE_FILE");setenv("SUPRA_HUD_HANDOFF",legacy,1);setenv("SUPRA_HUD_BROKER_SOCKET",broker,1);setenv("SUPRA_HUD_FACTORY_ROLE",role,1);setenv("SUPRA_HUD_TRACE_FILE",argv[3],1);
 long long start=now();int result=sendMessage(0,0,&m);long long elapsed=now()-start;
 int status=0;pid_t reaped;do{reaped=waitpid(child,&status,0);}while(reaped<0&&errno==EINTR);
 unlink(path);
 if(result!=37||reaped!=child||!WIFEXITED(status)||WEXITSTATUS(status)!=0)return 5;
 if((!strcmp(mode,"timeout")&&(elapsed<2800||elapsed>3400))||elapsed<0||elapsed>3400)return 6;
 printf("PASS role=%s mode=%s elapsed_ms=%lld exact_request=true fake_send_result=%d\n",role,mode,elapsed,result);
 return 0;
}
