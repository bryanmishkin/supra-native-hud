#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <errno.h>
#include <cassert>
#include <cstdlib>
#include <cstdio>
#include <string>
static unsigned mode=0,calls=0;
static const char* mutatePath=0;
static ssize_t controlledRead(int fd,void* out,size_t n){
 ++calls;
 if(mode==1&&calls<=3){errno=EINTR;return -1;}
 if(mode==2){errno=EINTR;return -1;}
 if(mode==3){errno=EIO;return -1;}
 if(n>2)n=2;
 ssize_t r=::read(fd,out,n);
 if(mode==4&&calls==1)assert(!truncate(mutatePath,1));
 return r;
}
#define read controlledRead
#include "fault_record.hpp"
#undef read
using namespace supra;
int main(){
 char tmp[]="/tmp/supra-record-XXXXXX";assert(mkdtemp(tmp));
 const std::string dir=tmp,p=dir+"/record",fifo=dir+"/fifo",link=dir+"/link";
 int fd=open(p.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);assert(fd>=0&&write(fd,"abcdef\n",7)==7&&!close(fd));
 std::string out;
 assert(readRecord(p,7,false,out)&&out=="abcdef\n"&&calls==4);
 assert(!readRecord(p,6,false,out)&&out.empty()); // Never accept a suffix as a complete result.
 assert(recordTail(p,3)=="ef\n");
 assert(!readRecord(p,0,true,out)&&!readRecord(p,1048577,true,out));
 assert(!readRecord(dir,10,true,out));
 assert(!mkfifo(fifo.c_str(),0600)&&!readRecord(fifo,10,true,out));
 assert(!symlink(p.c_str(),link.c_str())&&!readRecord(link,10,true,out));
 assert(!readRecord(dir+"/absent",10,false,out));
 mode=1;calls=0;assert(readRecord(p,7,false,out)&&out=="abcdef\n"&&calls==7);
 mode=2;calls=0;assert(!readRecord(p,7,false,out)&&out.empty()&&calls==9);
 mode=3;calls=0;assert(!readRecord(p,7,false,out)&&out.empty()&&calls==1);
 mode=4;calls=0;mutatePath=p.c_str();assert(!readRecord(p,7,false,out)&&out.empty());
 assert(!unlink(link.c_str())&&!unlink(fifo.c_str())&&!unlink(p.c_str())&&!rmdir(dir.c_str()));
 puts("Bounded record reads: partial reads, EINTR bound, I/O error, truncation, oversized outcome, FIFO/directory/symlink rejection passed");
}
