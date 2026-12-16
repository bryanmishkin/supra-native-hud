#ifndef SUPRA_DUAL_TRIAL_EVIDENCE_HPP
#define SUPRA_DUAL_TRIAL_EVIDENCE_HPP
// Opt-in transition evidence only. No per-frame writes or production startup change.
#include <sys/stat.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <string>
namespace supra {
inline bool dualTrialEvent(const char* role,const char* event,long object=0,int detail=0){
 const char* root=getenv("SUPRA_DUAL_EVIDENCE_DIR");if(!root||!*root)return true;
 if(strcmp(role,"resident")&&strcmp(role,"worker")&&strcmp(role,"producer"))return false;
 struct stat d,b,a;if(lstat(root,&d)||!S_ISDIR(d.st_mode)||d.st_uid!=geteuid()||(d.st_mode&0077))return false;
 std::string path=std::string(root)+"/"+role+".jsonl";
 bool exists=!lstat(path.c_str(),&b);if(!exists&&errno!=ENOENT)return false;
 if(exists&&(!S_ISREG(b.st_mode)||b.st_uid!=geteuid()||(b.st_mode&0077)))return false;
 int fd=open(path.c_str(),O_WRONLY|O_APPEND|O_NONBLOCK|(exists?0:(O_CREAT|O_EXCL)),0600);if(fd<0)return false;
 bool ok=!fstat(fd,&a)&&S_ISREG(a.st_mode)&&a.st_uid==geteuid()&&!(a.st_mode&0077)&&a.st_size>=0&&a.st_size<65536&&(!exists||(a.st_ino==b.st_ino&&a.st_dev==b.st_dev));
 struct flock lock;memset(&lock,0,sizeof(lock));lock.l_type=F_WRLCK;lock.l_whence=SEEK_SET;
 if(ok)ok=!fcntl(fd,F_SETLK,&lock);
 if(ok)ok=!fstat(fd,&a)&&a.st_size>=0&&a.st_size<65536;
 timespec t;char buf[384];int n=-1;if(ok&&!clock_gettime(CLOCK_MONOTONIC,&t))n=snprintf(buf,sizeof(buf),"{\"event\":\"%s\",\"monotonic_ms\":%llu,\"wall_epoch\":%lld,\"pid\":%ld,\"parent_pid\":%ld,\"object\":%ld,\"detail\":%d}\n",event,(unsigned long long)t.tv_sec*1000+t.tv_nsec/1000000,(long long)time(0),(long)getpid(),(long)getppid(),object,detail);
 ok=ok&&n>0&&n<(int)sizeof(buf)&&a.st_size+n<=65536;unsigned at=0,retries=0;
 while(ok&&at<(unsigned)n){ssize_t z=write(fd,buf+at,n-at);if(z>0)at+=z;else if(z<0&&errno==EINTR&&++retries<=8)continue;else ok=false;}
 if(ok)ok=!fsync(fd);close(fd);return ok;
}
}
#endif
