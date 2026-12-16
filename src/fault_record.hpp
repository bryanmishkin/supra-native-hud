#ifndef SUPRA_FAULT_RECORD_HPP
#define SUPRA_FAULT_RECORD_HPP
#include <string>
#include <sstream>
#include <fstream>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <sys/stat.h>
#include <stdint.h>
namespace supra {
inline std::string jsonString(const std::string& s){std::string out="\"";const char* hex="0123456789abcdef";for(size_t i=0;i<s.size();++i){unsigned char c=s[i];if(c=='"'||c=='\\'){out+='\\';out+=c;}else if(c<32||c>=127){out+="\\u00";out+=hex[c>>4];out+=hex[c&15];}else out+=c;}return out+'"';}
// Recovery must not initialize the target's C++ stream/locale runtime. The
// retained supervisor core reaches that runtime while opening worker.result.
// Read only a bounded regular file; never wait on a FIFO or accept a truncated
// suffix as a complete worker outcome. The caller owns the private directory.
inline bool readRecord(const std::string& path,unsigned limit,bool tail,std::string& out){
 out.clear();if(!limit||limit>1048576)return false;
 struct stat before,after;if(lstat(path.c_str(),&before)||!S_ISREG(before.st_mode)||before.st_size<0)return false;
 if(!tail&&uint64_t(before.st_size)>limit)return false;
 int flags=O_RDONLY|O_NONBLOCK;
#ifdef O_NOFOLLOW
 flags|=O_NOFOLLOW;
#endif
 int fd=open(path.c_str(),flags);if(fd<0)return false;
 bool ok=!fstat(fd,&after)&&S_ISREG(after.st_mode)&&before.st_dev==after.st_dev&&before.st_ino==after.st_ino&&before.st_size==after.st_size;
 off_t start=tail&&before.st_size>off_t(limit)?before.st_size-limit:0;
 size_t count=size_t(before.st_size-start),at=0;unsigned interrupted=0;
 if(ok&&lseek(fd,start,SEEK_SET)!=start)ok=false;
 std::string data;if(ok)data.resize(count);
 while(ok&&at<count){ssize_t n=read(fd,&data[at],count-at);if(n>0)at+=n;else if(n<0&&errno==EINTR&&++interrupted<=8)continue;else ok=false;}
 if(ok&&(fstat(fd,&after)||before.st_size!=after.st_size))ok=false;
 if(close(fd))ok=false;if(ok)out.swap(data);return ok;
}
inline std::string recordTail(const std::string& path,unsigned limit){std::string out;readRecord(path,limit,true,out);return out;}
// One atomic file per record; sync the bytes before publishing its name.
inline bool durableRecord(const std::string& path,const std::string& body){
 std::string temp=path+".new";int fd=open(temp.c_str(),O_WRONLY|O_CREAT|O_TRUNC,0600);if(fd<0)return false;
 size_t at=0;bool ok=true;while(at<body.size()){ssize_t n=write(fd,body.data()+at,body.size()-at);if(n>0)at+=n;else if(n<0&&errno==EINTR)continue;else{ok=false;break;}}
 if(ok&&fsync(fd))ok=false;if(close(fd))ok=false;
 if(ok&&rename(temp.c_str(),path.c_str()))ok=false;
 if(ok)sync();else unlink(temp.c_str());return ok;
}
}
#endif
