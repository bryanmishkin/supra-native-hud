#include "dual_trial_evidence.hpp"
#include <cassert>
#include <sys/wait.h>
int main(){
 unsetenv("SUPRA_DUAL_EVIDENCE_DIR");assert(supra::dualTrialEvent("resident","no_io"));
 char t[]="/tmp/supra-evidence-XXXXXX";assert(mkdtemp(t));setenv("SUPRA_DUAL_EVIDENCE_DIR",t,1);std::string root=t;
 assert(supra::dualTrialEvent("resident","begin",123));
 assert(!supra::dualTrialEvent("../other","bad"));
 assert(!chmod(t,0777));assert(!supra::dualTrialEvent("worker","bad_root"));assert(!chmod(t,0700));
 assert(!symlink("resident.jsonl",(root+"/worker.jsonl").c_str()));assert(!supra::dualTrialEvent("worker","symlink"));assert(!unlink((root+"/worker.jsonl").c_str()));
 pid_t p=fork();assert(p>=0);if(!p){assert(supra::dualTrialEvent("worker","before_abrupt_exit",777));_exit(9);}int status=0;assert(waitpid(p,&status,0)==p&&WEXITSTATUS(status)==9);
 int f=open((root+"/worker.jsonl").c_str(),O_RDONLY);assert(f>=0);char b[1024];ssize_t n=read(f,b,sizeof(b)-1);assert(n>0);b[n]=0;assert(strstr(b,"before_abrupt_exit")&&strstr(b,"777"));close(f);
 f=open((root+"/producer.jsonl").c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);assert(f>=0);assert(!ftruncate(f,65536));close(f);assert(!supra::dualTrialEvent("producer","overflow"));struct stat s;assert(!stat((root+"/producer.jsonl").c_str(),&s)&&s.st_size==65536);
 f=open((root+"/resident.jsonl").c_str(),O_WRONLY);assert(f>=0);struct flock lock;memset(&lock,0,sizeof(lock));lock.l_type=F_WRLCK;lock.l_whence=SEEK_SET;assert(!fcntl(f,F_SETLK,&lock));p=fork();assert(p>=0);if(!p)_exit(supra::dualTrialEvent("resident","locked")?1:0);assert(waitpid(p,&status,0)==p&&WEXITSTATUS(status)==0);close(f);assert(supra::dualTrialEvent("resident","unlocked"));
 for(unsigned i=0;i<3;++i)assert(!unlink((root+"/"+(i==0?"resident":i==1?"worker":"producer")+".jsonl").c_str()));assert(!rmdir(t));
 puts("PASS persistent prefix after abrupt exit, role/path/mode rejection, lock contention, size bound, opt-in only");
}
