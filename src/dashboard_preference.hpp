#ifndef SUPRA_DASHBOARD_PREFERENCE_HPP
#define SUPRA_DASHBOARD_PREFERENCE_HPP
#include "v2_shift_preference.hpp"
#include <errno.h>
namespace supra {
// Missing preserves existing ON default. Invalid/unreadable means OFF, not
// permission to draw. This preference never clears a fault or changes startup.
inline int dashboardPreference(const char* path){
 struct stat s;if(!path||!*path)return -1;
 if(lstat(path,&s))return errno==ENOENT?1:-1;
 if(!S_ISREG(s.st_mode)||s.st_nlink!=1||s.st_uid!=geteuid()||(s.st_mode&0022)||s.st_size>4)return -1;
 int fd=open(path,O_RDONLY|O_NONBLOCK);if(fd<0)return -1;struct stat opened;
 bool same=!fstat(fd,&opened)&&opened.st_dev==s.st_dev&&opened.st_ino==s.st_ino&&S_ISREG(opened.st_mode);
 char b[5];ssize_t n=same?read(fd,b,sizeof(b)):-1;close(fd);
 return n==3&&!memcmp(b,"on\n",3)?1:n==4&&!memcmp(b,"off\n",4)?0:-1;
}
inline bool writeDashboardPreference(const char* path,bool enabled){
 if(dashboardPreference(path)<0)return false;
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string tmp=std::string(path)+suffix;
 int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
 const char* b=enabled?"on\n":"off\n";size_t n=strlen(b);bool ok=write(fd,b,n)==(ssize_t)n;
 if(ok)ok=!fsync(fd);if(close(fd))ok=false;if(ok)ok=!rename(tmp.c_str(),path);if(!ok)unlink(tmp.c_str());return ok;
}
}
#endif
