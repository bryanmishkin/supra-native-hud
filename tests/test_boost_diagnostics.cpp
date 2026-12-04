#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <errno.h>
#include <unistd.h>
static bool partialFailure=false;static unsigned calls=0;
static ssize_t testWrite(int fd,const void* p,size_t n){if(!partialFailure)return ::write(fd,p,n);if(!calls++){return ::write(fd,p,4);}errno=ENOSPC;return -1;}
#define write testWrite
#include "boost_diagnostics.hpp"
#undef write
using namespace supra;
#ifdef __QNXNTO__
static char* mkdtemp(char* pattern){size_t n=strlen(pattern);for(unsigned i=0;i<100;++i){unsigned value=(unsigned(getpid())+i)%1000000;snprintf(pattern+n-6,7,"%06u",value);if(!mkdir(pattern,0700))return pattern;if(errno!=EEXIST)return 0;}return 0;}
#endif

static off_t size(const std::string& p){struct stat s;assert(!stat(p.c_str(),&s));return s.st_size;}
int main(){
 assert(boostUnsigned(0)=="0"&&boostUnsigned(~uint64_t(0))=="18446744073709551615");
 assert(boostSigned(-int64_t(9223372036854775807LL)-1)=="-9223372036854775808");
 PressureTrace trace;trace.did=0x4205;trace.requested=4294967296ULL;trace.error=-5;
 assert(trace.fields(4294967303ULL).find("\"elapsed_ms\":7,")!=std::string::npos);
 assert(trace.fields(4294967303ULL).find("\"destination\":0,")!=std::string::npos);

 char dir[]="/tmp/boost-errors-XXXXXX";assert(mkdtemp(dir));std::string base=std::string(dir)+"/errors";setenv("SUPRA_V2_BOOST_ERRORS",base.c_str(),1);
 FILE* ram=tmpfile();assert(ram);
 {
  BoostErrorJournal log;log.event("\"event\":\"first\"",1000,ram);off_t first=size(base);assert(recordTail(base,4096)=="{\"event\":\"first\",\"persistent_coalesced_events\":0,\"journal_rotations_this_worker\":0}\n");
  log.event("\"event\":\"intermediate\"",1100,ram);log.event("\"event\":\"recovered\"",1200,ram);assert(size(base)==first);
  log.flush(2000,ram);assert(size(base)>first);
  for(unsigned i=0;i<1200;++i)log.event("\"event\":\"rotation\"",3000+1000*i,ram);
  assert(size(base)<=65536&&size(base+".previous")<=65536&&log.errors()==0);
 }
 off_t retained=size(base);{BoostErrorJournal restarted;restarted.event("\"event\":\"new_worker\"",2000000,ram);assert(size(base)>retained);}
 // A short write followed by storage failure disables only diagnostics.
 {BoostErrorJournal log;partialFailure=true;log.event("\"event\":\"partial\"",3000000,ram);assert(log.errors()==1);off_t n=size(base);log.event("\"event\":\"refused\"",4000000,ram);assert(size(base)==n);partialFailure=false;}
 assert(!unlink(base.c_str()));
 {int fd=open(base.c_str(),O_CREAT|O_WRONLY,0600);assert(fd>=0&&!ftruncate(fd,65537));close(fd);BoostErrorJournal log;log.event("\"event\":\"oversized\"",1000,ram);assert(log.errors()==1&&size(base)==65537);}
 assert(!unlink(base.c_str()));assert(!symlink("/dev/null",base.c_str()));
 {BoostErrorJournal log;log.event("\"event\":\"symlink\"",1000,ram);assert(log.errors()==1);}
 assert(!unlink(base.c_str()));assert(!mkfifo(base.c_str(),0600));
 {BoostErrorJournal log;log.event("\"event\":\"fifo\"",1000,ram);assert(log.errors()==1);}
 unlink(base.c_str());unlink((base+".previous").c_str());assert(!rmdir(dir));fclose(ram);
 puts("Boost retention: rate/coalescing, bounded rotation, worker restart, short-write/storage failure and nonregular-file refusal passed");
}
