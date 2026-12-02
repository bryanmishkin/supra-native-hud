#ifndef SUPRA_V2_SHIFT_PREFERENCE_HPP
#define SUPRA_V2_SHIFT_PREFERENCE_HPP
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <string>
namespace supra {
// RAM-only bridge shared by the optional native settings page and V2 worker.
inline const char* shiftPreferencePath(){return "/tmp/supra-v2-settings/shift-mode";}
inline bool readShiftPreference(const char* path,bool& flash){
 if(!path||!*path)return false;
 struct stat st;if(lstat(path,&st)||!S_ISREG(st.st_mode)||st.st_size>7)return false;
 int fd=open(path,O_RDONLY|O_NONBLOCK);if(fd<0)return false;
 struct stat opened;bool same=!fstat(fd,&opened)&&S_ISREG(opened.st_mode)&&opened.st_dev==st.st_dev&&opened.st_ino==st.st_ino;
 char bytes[9];ssize_t n=same?read(fd,bytes,sizeof(bytes)):-1;close(fd);
 if(n==6&&!memcmp(bytes,"flash\n",6)){flash=true;return true;}
 if(n==7&&!memcmp(bytes,"steady\n",7)){flash=false;return true;}return false;
}
inline bool writeShiftPreference(const char* path,bool flash){
 if(!path||!*path)return false;
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string tmp=std::string(path)+suffix;
 int fd=open(tmp.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
 const char* bytes=flash?"flash\n":"steady\n";size_t len=strlen(bytes);
 bool ok=write(fd,bytes,len)==(ssize_t)len;if(ok)ok=fsync(fd)==0;if(close(fd))ok=false;
 if(ok)ok=rename(tmp.c_str(),path)==0;if(!ok)unlink(tmp.c_str());return ok;
}
}
#endif
