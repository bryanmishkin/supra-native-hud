#ifndef SUPRA_DISPLAY_PROFILE_HPP
#define SUPRA_DISPLAY_PROFILE_HPP
#include "dashboard_style_preference.hpp"
#include "display_metrics.hpp"
#include <cstdlib>
namespace supra {
enum { DisplayColors=13 };
inline const char* displayColorName(unsigned n){
 static const char* names[]={"Cyan","White","Blue","Green","Amber","Violet","Red","Orange","Yellow","Pink","Magenta","Teal","Ice Blue"};
 return names[n<DisplayColors?n:0];
}
struct DisplayProfile {
 unsigned color,slots[5],warningColors[3];
 DisplayProfile():color(0){for(unsigned i=0;i<5;++i)slots[i]=i;warningColors[0]=4;warningColors[1]=7;warningColors[2]=6;}
 bool valid()const{if(color>=DisplayColors)return false;for(unsigned i=0;i<5;++i)if(slots[i]>=MetricCount)return false;for(unsigned i=0;i<3;++i)if(warningColors[i]>=DisplayColors)return false;return true;}
 bool operator==(const DisplayProfile& b)const{if(color!=b.color)return false;for(unsigned i=0;i<5;++i)if(slots[i]!=b.slots[i])return false;for(unsigned i=0;i<3;++i)if(warningColors[i]!=b.warningColors[i])return false;return true;}
};
inline std::string encodeDisplayProfile(const DisplayProfile& p,bool legacy=false){
 char b[100];snprintf(b,sizeof(b),"SUPRA-DISPLAY-21\ncolor=%u\nslots=%u,%u,%u,%u,%u\n",p.color,p.slots[0],p.slots[1],p.slots[2],p.slots[3],p.slots[4]);std::string result=b;
 if(!legacy){snprintf(b,sizeof(b),"warnings=%u,%u,%u\n",p.warningColors[0],p.warningColors[1],p.warningColors[2]);result+=b;}return result;
}
inline bool readDisplayProfile(const char* path,DisplayProfile& result){
 if(!path||!*path)return false;struct stat s,o;
 if(lstat(path,&s)||!S_ISREG(s.st_mode)||s.st_nlink!=1||s.st_uid!=geteuid()||(s.st_mode&0022)||s.st_size<=0||s.st_size>=100)return false;
 int fd=open(path,O_RDONLY|O_NONBLOCK);if(fd<0)return false;
 bool same=!fstat(fd,&o)&&S_ISREG(o.st_mode)&&o.st_ino==s.st_ino&&o.st_dev==s.st_dev;
 char b[100]={0};ssize_t n=same?read(fd,b,99):-1;close(fd);if(n!=s.st_size)return false;
 DisplayProfile p;int end=0;
 if(sscanf(b,"SUPRA-DISPLAY-21\ncolor=%u\nslots=%u,%u,%u,%u,%u\n%n",&p.color,&p.slots[0],&p.slots[1],&p.slots[2],&p.slots[3],&p.slots[4],&end)!=6)return false;
 // Existing public2.1 profiles inherit the restored warning defaults. Reject
 // partial extensions and noncanonical bytes rather than silently resetting.
 bool legacy=end==n;
 if(!legacy){int used=0;if(sscanf(b+end,"warnings=%u,%u,%u\n%n",&p.warningColors[0],&p.warningColors[1],&p.warningColors[2],&used)!=3||end+used!=n)return false;}
 if(!p.valid()||encodeDisplayProfile(p,legacy)!=std::string(b,n))return false;
 result=p;return true;
}
inline bool writeDisplayProfile(const char* path,const DisplayProfile& p){
 if(!path||!*path||!p.valid())return false;struct stat s;DisplayProfile old;
 if(!lstat(path,&s)){if(!readDisplayProfile(path,old))return false;if(old==p)return true;}else if(errno!=ENOENT)return false;
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string tmp=std::string(path)+suffix,bytes=encodeDisplayProfile(p);
 int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
 bool ok=write(fd,bytes.data(),bytes.size())==(ssize_t)bytes.size();if(ok)ok=!fsync(fd);if(close(fd))ok=false;if(ok)ok=!rename(tmp.c_str(),path);if(!ok)unlink(tmp.c_str());return ok;
}
inline const char* displayProfilePath(){const char* p=getenv("SUPRA_V24_DISPLAY_FILE");return p?p:"/var/opt/supra-hud/v1/display-profile-v21";}
}
#endif
