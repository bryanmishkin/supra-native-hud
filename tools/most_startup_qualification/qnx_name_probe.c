/* Standalone QNX namespace experiment. No network, target service or vehicle access.
 * SDK x86 execution does not establish the head unit's ARM kernel identity. */
#include <sys/dispatch.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <sys/utsname.h>
#include <unistd.h>
#include <signal.h>
#include <stdio.h>
#include <errno.h>
#include <stdlib.h>
#include <time.h>
static const char *name="supra-v3-capture-ready";
static const char *path="/proc/mount/dev/name/local/supra-v3-capture-ready";
static int present(void){struct stat64 st;int r=stat64(path,&st);printf("STAT result=%d errno=%d\n",r,r<0?errno:0);fflush(stdout);return r==0;}
int main(void){int mode,fd[2],s;pid_t child;char c;name_attach_t *a;struct utsname identity;alarm(12);setvbuf(stdout,NULL,_IONBF,0);
 if(uname(&identity))return 9;
 printf("RUNTIME sys=%s release=%s version=%s machine=%s\n",identity.sysname,identity.release,identity.version,identity.machine);
 printf("QNX_NAME_PROBE_BEGIN\n");if(present())return 10;
 for(mode=0;mode<2;mode++){
  if(pipe(fd))return 11;
  child=fork();if(child<0)return 12;
  if(!child){close(fd[0]);a=name_attach(NULL,name,0);if(!a)_exit(13);if(write(fd[1],"R",1)!=1)_exit(14);close(fd[1]);if(mode)for(;;)pause();sleep(1);if(name_detach(a,0))_exit(15);_exit(0);}
  close(fd[1]);if(read(fd[0],&c,1)!=1||c!='R')return 16;close(fd[0]);
  if(!present())return 17;
  a=name_attach(NULL,name,0);if(a){name_detach(a,0);return 18;}printf("DUPLICATE errno=%d\n",errno);
  if(mode&&kill(child,SIGKILL))return 19;
  if(waitpid(child,&s,0)!=child)return 20;
  if((!mode&&s!=0)||(mode&&(!WIFSIGNALED(s)||WTERMSIG(s)!=SIGKILL)))return 21;
  if(present())return 22;
  printf("CASE_%s_PASS status=%d\n",mode?"CRASH":"DETACH",s);
 }
 printf("QNX_NAME_PROBE_PASS\n");return 0;
}
