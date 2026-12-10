#ifndef SUPRA_MINIMAL_PREFERENCES_HPP
#define SUPRA_MINIMAL_PREFERENCES_HPP
#include "dashboard_style_preference.hpp"
#include <cstdlib>
namespace supra {
struct MinimalPreferences {
 unsigned brightness,cueColor,speedColor,alertColor,limitMph,halfMs,pulses;
 MinimalPreferences():brightness(100),cueColor(7),speedColor(1),alertColor(4),limitMph(70),halfMs(500),pulses(2){}
 bool valid()const{return brightness>=25&&brightness<=100&&brightness%5==0&&cueColor<13&&speedColor<13&&alertColor<13&&limitMph>=20&&limitMph<=150&&(halfMs==500||halfMs==1000)&&pulses>=1&&pulses<=3;}
};
inline std::string encodeMinimalPreferences(const MinimalPreferences& p){char b[192];snprintf(b,sizeof(b),"SUPRA-MINIMAL-1\nbrightness=%u\ncolors=%u,%u,%u\nlimit_mph=%u\nhalf_ms=%u\npulses=%u\n",p.brightness,p.cueColor,p.speedColor,p.alertColor,p.limitMph,p.halfMs,p.pulses);return b;}
inline bool readMinimalPreferences(const char* path,MinimalPreferences& result){
 if(!path||!*path)return false;struct stat s,o;
 if(lstat(path,&s)||!S_ISREG(s.st_mode)||s.st_nlink!=1||s.st_uid!=geteuid()||(s.st_mode&0022)||s.st_size<=0||s.st_size>=192)return false;
 int fd=open(path,O_RDONLY|O_NONBLOCK);if(fd<0)return false;
 bool same=!fstat(fd,&o)&&S_ISREG(o.st_mode)&&o.st_ino==s.st_ino&&o.st_dev==s.st_dev;
 char b[192]={0};ssize_t n=same?read(fd,b,191):-1;close(fd);if(n!=s.st_size)return false;
 MinimalPreferences p;int end=0;
 if(sscanf(b,"SUPRA-MINIMAL-1\nbrightness=%u\ncolors=%u,%u,%u\nlimit_mph=%u\nhalf_ms=%u\npulses=%u\n%n",&p.brightness,&p.cueColor,&p.speedColor,&p.alertColor,&p.limitMph,&p.halfMs,&p.pulses,&end)!=7||end!=n||!p.valid()||encodeMinimalPreferences(p)!=std::string(b,n))return false;
 result=p;return true;
}
inline bool writeMinimalPreferences(const char* path,const MinimalPreferences& p){
 if(!path||!*path||!p.valid())return false;struct stat s;MinimalPreferences old;
 if(!lstat(path,&s)){if(!readMinimalPreferences(path,old))return false;if(encodeMinimalPreferences(old)==encodeMinimalPreferences(p))return true;}else if(errno!=ENOENT)return false;
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string tmp=std::string(path)+suffix,bytes=encodeMinimalPreferences(p);
 int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
 bool ok=write(fd,bytes.data(),bytes.size())==(ssize_t)bytes.size();if(ok)ok=!fsync(fd);if(close(fd))ok=false;if(ok)ok=!rename(tmp.c_str(),path);if(!ok)unlink(tmp.c_str());return ok;
}
inline const char* minimalPreferencePath(){const char* p=getenv("SUPRA_MINIMAL_FILE");return p?p:"/var/opt/supra-hud/v1/minimal-display";}
}
#endif
