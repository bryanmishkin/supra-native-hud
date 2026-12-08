#ifndef SUPRA_APPEARANCE_PREFERENCE_HPP
#define SUPRA_APPEARANCE_PREFERENCE_HPP
#include "hud_appearance.hpp"
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <string>
#include <errno.h>

namespace supra {
namespace appearance_preference_detail {
// The two appearance settings use a single ASCII enum digit plus newline.
// No malformed or partial value is interpreted as a new choice.
inline bool read(const char* path,unsigned maximum,unsigned& value) {
    if(!path||!*path)return false;
    struct stat before;
    if(lstat(path,&before)||!S_ISREG(before.st_mode)||before.st_nlink!=1||
       before.st_uid!=geteuid()||(before.st_mode&0022)||before.st_size!=2)return false;
    int fd=open(path,O_RDONLY|O_NONBLOCK);
    if(fd<0)return false;
    struct stat opened;
    bool same=!fstat(fd,&opened)&&S_ISREG(opened.st_mode)&&opened.st_nlink==1&&
        opened.st_uid==geteuid()&&!(opened.st_mode&0022)&&opened.st_size==2&&
        opened.st_dev==before.st_dev&&opened.st_ino==before.st_ino;
    char bytes[3];ssize_t count=same?::read(fd,bytes,sizeof(bytes)):-1;
    close(fd);
    if(count!=2||bytes[0]<'0'||bytes[0]>'9'||bytes[1]!='\n')return false;
    unsigned next=(unsigned)(bytes[0]-'0');
    if(next>maximum)return false;
    value=next;return true;
}
inline bool write(const char* path,unsigned maximum,unsigned value) {
    if(!path||!*path||value>maximum||value>9)return false;
    struct stat old;unsigned previous=0;
    if(!lstat(path,&old)) {
        if(!read(path,maximum,previous))return false;
    } else if(errno!=ENOENT)return false;
    char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());
    const std::string temporary=std::string(path)+suffix;
    int fd=open(temporary.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);
    if(fd<0)return false;
    const char bytes[]={(char)('0'+value),'\n'};
    bool ok=::write(fd,bytes,sizeof(bytes))==(ssize_t)sizeof(bytes);
    if(ok)ok=fsync(fd)==0;
    if(close(fd))ok=false;
    if(ok)ok=rename(temporary.c_str(),path)==0;
    if(!ok)unlink(temporary.c_str());
    return ok;
}
}

inline bool readDashboardStylePreference(const char* path,unsigned& value) {
    return appearance_preference_detail::read(path,V2StyleConverge,value);
}
inline bool writeDashboardStylePreference(const char* path,unsigned value) {
    return appearance_preference_detail::write(path,V2StyleConverge,value);
}
inline bool readTachColorPreference(const char* path,unsigned& value) {
    return appearance_preference_detail::read(path,V2ColorPurple,value);
}
inline bool writeTachColorPreference(const char* path,unsigned value) {
    return appearance_preference_detail::write(path,V2ColorPurple,value);
}
class DashboardStylePreference {
    unsigned value_;
public:
    DashboardStylePreference():value_(V2StyleBasic){}
    unsigned refresh(const char* path) {
        unsigned next;
        if(readDashboardStylePreference(path,next))value_=next;
        return value_;
    }
};
class TachColorPreference {
    unsigned value_;
public:
    TachColorPreference():value_(V2ColorCyan){}
    unsigned refresh(const char* path) {
        unsigned next;
        if(readTachColorPreference(path,next))value_=next;
        return value_;
    }
};
}
#endif
