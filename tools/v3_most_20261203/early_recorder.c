/* Independent experiment service. NEVER launches, replaces or signals MOST.
 * Factory startup decisions belong to the original native starter.
 * No vehicle use is authorized by this source or its offline test kit. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <signal.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <time.h>
#ifdef __QNXNTO__
#include <sys/dispatch.h>
#endif
static volatile sig_atomic_t interrupted;
static void stop(int sig){(void)sig;interrupted=1;}
static double mono(void){struct timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))return -1;return t.tv_sec+t.tv_nsec/1e9;}
static void owned_stop(pid_t child){int s;pid_t r=waitpid(child,&s,WNOHANG);if(r==0){kill(child,SIGKILL);waitpid(child,&s,0);}}
int main(int argc,char **argv){
 int input,claim,p[2],status=0,ready=0;char nonce[33],claimpath[4096],buf[160],fdarg[24];
 size_t used=0;pid_t child,r;double start=mono();struct stat st,before;struct rlimit limits;long maxfd;int i;
#ifdef __QNXNTO__
 name_attach_t *published=NULL;
#endif
 /* token is a separately prepared, private, 32-hex one-shot file. */
 if(argc!=6||start<0||argv[1][0]!='/'||argv[5][0]!='/'||
    (strcmp(argv[2],"--offline")&&strcmp(argv[2],"--capture")))return 2;
 signal(SIGALRM,SIG_DFL);alarm(245);
 signal(SIGPIPE,SIG_IGN);signal(SIGINT,stop);signal(SIGTERM,stop);
 if(lstat(argv[5],&before)||!S_ISREG(before.st_mode))return 0;
 input=open(argv[5],O_RDONLY);if(input<0){fprintf(stderr,"early recorder: unarmed\n");return 0;}
 if(fstat(input,&st)||st.st_ino!=before.st_ino||st.st_dev!=before.st_dev||!S_ISREG(st.st_mode)||(st.st_mode&077)!=0||st.st_uid!=geteuid()||st.st_size!=32||read(input,nonce,32)!=32){close(input);return 2;}
 close(input);nonce[32]=0;if(strspn(nonce,"0123456789abcdef")!=32)return 2;
 if(snprintf(claimpath,sizeof(claimpath),"%s.consumed",argv[5])>=(int)sizeof(claimpath))return 2;
 claim=open(claimpath,O_CREAT|O_EXCL|O_WRONLY,0600);
 if(claim<0){fprintf(stderr,"early recorder: already consumed or claim unavailable\n");return 0;}
 if(write(claim,nonce,32)!=32||fsync(claim)){close(claim);return 2;}close(claim);
 if(pipe(p))return 2;
 if(fcntl(p[0],F_SETFD,FD_CLOEXEC)||fcntl(p[0],F_SETFL,O_NONBLOCK)){close(p[0]);close(p[1]);return 2;}
 maxfd=getrlimit(RLIMIT_NOFILE,&limits)?-1:(long)limits.rlim_cur;if(maxfd<0||maxfd>1048576){close(p[0]);close(p[1]);return 2;}
 child=fork();if(child<0){close(p[0]);close(p[1]);return 2;}
 if(child==0){
  for(i=3;i<maxfd;i++)if(i!=p[1])close(i);
  snprintf(fdarg,sizeof(fdarg),"%d",p[1]);
  execl(argv[1],argv[1],argv[2],argv[3],argv[4],"--ready-fd",fdarg,"--nonce",nonce,(char*)NULL);
  _exit(127);
 }
 close(p[1]);
 while(mono()-start<2.0&&!interrupted){
  ssize_t n=read(p[0],buf+used,sizeof(buf)-1-used);
  if(n>0){used+=(size_t)n;buf[used]=0;if(strchr(buf,'\n'))break;if(used==sizeof(buf)-1)break;}
  else if(n==0)break;else if(errno!=EAGAIN&&errno!=EINTR)break;
  usleep(10000);
 }
 close(p[0]);
 {char got[33],extra;long pid;double when;int consumed=0;
  buf[used]=0;
  if(sscanf(buf,"READY %32[0123456789abcdef] %ld %lf%n",got,&pid,&when,&consumed)==3&&
     !strcmp(got,nonce)&&pid==child&&when>=start&&when<=mono()&&
     sscanf(buf+consumed," %c",&extra)==EOF&&waitpid(child,&status,WNOHANG)==0)ready=1;
 }
 if(!ready){fprintf(stderr,"early recorder: no verified readiness; factory timed dependency remains unresolved\n");owned_stop(child);return 3;}
#ifdef __QNXNTO__
 /* Native starter queries the /proc/mount metadata path, not this service's
  * message channel. Exact target namespace visibility is a pending runtime check. */
 published=name_attach(NULL,"supra-v3-capture-ready",0);
 if(!published){fprintf(stderr,"early recorder: name publication failed\n");owned_stop(child);return 3;}
#endif
 printf("VERIFIED_READY %s %ld %.9f\n",nonce,(long)child,mono());fflush(stdout);
 do{
  r=waitpid(child,&status,WNOHANG);if(r==child||r<0)break;
  if(interrupted||mono()-start>=242.0){owned_stop(child);status=-1;break;}
  usleep(10000);
 }while(1);
#ifdef __QNXNTO__
 if(name_detach(published,0))fprintf(stderr,"early recorder: name detach failed\n");
#endif
 fprintf(stderr,"early recorder: experiment ended status=%d; factory process untouched\n",status);
 return status==0?0:3;
}
