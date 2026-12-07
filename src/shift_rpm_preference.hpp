#ifndef SUPRA_SHIFT_RPM_PREFERENCE_HPP
#define SUPRA_SHIFT_RPM_PREFERENCE_HPP
#include "dashboard_preference.hpp"
namespace supra {
enum { ShiftRpmDefault=6500, ShiftRpmMin=1000, ShiftRpmMax=7000, ShiftRpmStep=100 };
inline bool validShiftRpm(unsigned value){return value>=ShiftRpmMin&&value<=ShiftRpmMax&&value%ShiftRpmStep==0;}
inline bool readShiftRpmPreference(const char* path,unsigned& value){
 if(!path||!*path)return false;
 struct stat s;if(lstat(path,&s)||!S_ISREG(s.st_mode)||s.st_nlink!=1||s.st_uid!=geteuid()||(s.st_mode&0022)||s.st_size!=5)return false;
 int fd=open(path,O_RDONLY|O_NONBLOCK);if(fd<0)return false;struct stat o;
 bool same=!fstat(fd,&o)&&S_ISREG(o.st_mode)&&o.st_ino==s.st_ino&&o.st_dev==s.st_dev;
 char b[6];ssize_t n=same?read(fd,b,sizeof(b)):-1;close(fd);
 if(n!=5||b[4]!='\n')return false;unsigned v=0;
 for(unsigned i=0;i<4;++i){if(b[i]<'0'||b[i]>'9')return false;v=10*v+(unsigned)(b[i]-'0');}
 if(!validShiftRpm(v))return false;value=v;return true;
}
inline bool writeShiftRpmPreference(const char* path,unsigned value){
 if(!path||!*path||!validShiftRpm(value))return false;
 struct stat s;unsigned old=0;
 if(!lstat(path,&s)){if(!readShiftRpmPreference(path,old))return false;}else if(errno!=ENOENT)return false;
 char suffix[40],b[6];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());snprintf(b,sizeof(b),"%u\n",value);
 std::string tmp=std::string(path)+suffix;int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
 bool ok=write(fd,b,5)==5;if(ok)ok=!fsync(fd);if(close(fd))ok=false;if(ok)ok=!rename(tmp.c_str(),path);if(!ok)unlink(tmp.c_str());return ok;
}
// Invalid/interrupted changes retain the last accepted threshold. A fresh
// worker without a valid saved value uses the established 6500 RPM default.
class ShiftRpmPreference {
 unsigned value_;
public:
 ShiftRpmPreference():value_(ShiftRpmDefault){}
 unsigned refresh(const char* path){unsigned next;if(readShiftRpmPreference(path,next))value_=next;return value_;}
};
}
#endif
