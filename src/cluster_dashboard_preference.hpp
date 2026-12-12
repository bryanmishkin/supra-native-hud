#ifndef SUPRA_CLUSTER_DASHBOARD_PREFERENCE_HPP
#define SUPRA_CLUSTER_DASHBOARD_PREFERENCE_HPP
#include "cluster_dashboard.hpp"
#include "dashboard_preference.hpp"
namespace supra {
inline std::string encodeClusterDashboard(const ClusterDashboard& p){
 char b[128];snprintf(b,sizeof(b),"SUPRA-CLUSTER-1\nmode=%u\nlayout=%u\nslots=%u,%u,%u,%u\n",p.mode,p.layout,p.slots[0],p.slots[1],p.slots[2],p.slots[3]);return b;
}
// Missing -> Mirror; malformed/untrusted -> false without changing caller state.
inline bool readClusterDashboard(const char* path,ClusterDashboard& result){
 if(!path||!*path)return false;struct stat s,o;
 if(lstat(path,&s)){if(errno!=ENOENT)return false;result=ClusterDashboard();return true;}
 if(!S_ISREG(s.st_mode)||s.st_nlink!=1||s.st_uid!=geteuid()||(s.st_mode&0022)||s.st_size<=0||s.st_size>=128)return false;
 int fd=open(path,O_RDONLY|O_NONBLOCK);if(fd<0)return false;
 bool same=!fstat(fd,&o)&&S_ISREG(o.st_mode)&&o.st_ino==s.st_ino&&o.st_dev==s.st_dev;
 char b[128]={0};ssize_t n=same?read(fd,b,127):-1;close(fd);if(n!=s.st_size)return false;
 ClusterDashboard p;int end=0;
 if(sscanf(b,"SUPRA-CLUSTER-1\nmode=%u\nlayout=%u\nslots=%u,%u,%u,%u\n%n",&p.mode,&p.layout,&p.slots[0],&p.slots[1],&p.slots[2],&p.slots[3],&end)!=6||end!=n||!p.valid()||encodeClusterDashboard(p)!=std::string(b,n))return false;
 result=p;return true;
}
inline bool writeClusterDashboard(const char* path,const ClusterDashboard& p){
 if(!path||!*path||!p.valid())return false;ClusterDashboard old;if(!readClusterDashboard(path,old))return false;
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string tmp=std::string(path)+suffix,bytes=encodeClusterDashboard(p);
 int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
 bool ok=write(fd,bytes.data(),bytes.size())==(ssize_t)bytes.size();if(ok)ok=!fsync(fd);if(close(fd))ok=false;if(ok)ok=!rename(tmp.c_str(),path);if(!ok)unlink(tmp.c_str());return ok;
}
}
#endif
