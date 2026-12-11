#ifndef SUPRA_DASHBOARD_STYLE_PREFERENCE_HPP
#define SUPRA_DASHBOARD_STYLE_PREFERENCE_HPP
#include "dashboard_preference.hpp"
namespace supra {
enum DashboardStyle { Wave=1, Converge=2, Orbit=3, Ramp=4, MinimalShift=5, MinimalRamp=6, MinimalSpeed=7, MinimalSpeedFlash=8, MinimalBar=9 };
enum TachColor { Cyan=0, White=1, Blue=2, Green=3, Amber=4, Violet=5 };
// Small enumerated preferences, with the same ownership and atomic-replace
// contract as the existing settings. Unknown input never becomes a file path.
inline bool readDashboardChoice(const char* path,unsigned low,unsigned high,unsigned& value){
 if(!path||!*path)return false;
 struct stat s;if(lstat(path,&s)||!S_ISREG(s.st_mode)||s.st_nlink!=1||s.st_uid!=geteuid()||(s.st_mode&0022)||s.st_size!=2)return false;
 int fd=open(path,O_RDONLY|O_NONBLOCK);if(fd<0)return false;struct stat o;
 bool same=!fstat(fd,&o)&&S_ISREG(o.st_mode)&&o.st_ino==s.st_ino&&o.st_dev==s.st_dev;
 char b[3];ssize_t n=same?read(fd,b,sizeof(b)):-1;close(fd);
 if(n!=2||b[1]!='\n'||b[0]<'0'||b[0]>'9')return false;
 unsigned v=(unsigned)(b[0]-'0');if(v<low||v>high)return false;value=v;return true;
}
inline bool writeDashboardChoice(const char* path,unsigned low,unsigned high,unsigned value){
 if(!path||!*path||value<low||value>high||high>9)return false;
 struct stat s;unsigned old=0;
 if(!lstat(path,&s)){if(!readDashboardChoice(path,low,high,old))return false;if(old==value)return true;}else if(errno!=ENOENT)return false;
 char suffix[40],b[2]={(char)('0'+value),'\n'};snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());
 std::string tmp=std::string(path)+suffix;int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
 bool ok=write(fd,b,2)==2;if(ok)ok=!fsync(fd);if(close(fd))ok=false;if(ok)ok=!rename(tmp.c_str(),path);if(!ok)unlink(tmp.c_str());return ok;
}
}
#endif
