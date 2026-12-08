// Exercise the production async reader's journal rotation and thread lifecycle.
// Only pressure acquisition is replaced; no network or vehicle is accessed.
#include <pthread.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <string>
#include <stdexcept>
#include <assert.h>
static uint64_t now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return uint64_t(t.tv_sec)*1000+t.tv_nsec/1000000;}
static void fail(const char* s){throw std::runtime_error(s);}
struct Monitor {};
struct BoostCandidate { unsigned value;BoostCandidate():value(0){} };
struct BoostReader {
 void finish(FILE*){}
 unsigned sequence;BoostReader():sequence(0){}
 BoostCandidate sample(const char*,const char*,Monitor&,FILE* f){
  char block[65536];memset(block,'x',sizeof(block));
  if(f&&(fwrite(block,1,sizeof(block),f)!=sizeof(block)||fflush(f)))fail("fixture journal write");
  BoostCandidate v;v.value=++sequence;return v;
 }
};
static bool failRotation=false;
static int rotationProbe(int fd,off_t n){if(failRotation){errno=ENOSPC;return -1;}return ::ftruncate(fd,n);}
#define ftruncate rotationProbe
#include "async_boost.inc"
#undef ftruncate
int main(){
 char dir[]="/tmp/supra-async-XXXXXX";assert(mkdtemp(dir));
 std::string base=std::string(dir)+"/journal",path=base+".pressure.jsonl";
 for(unsigned run=0;run<4;++run){
  failRotation=run==3;
  AsyncBoost reader;reader.start("fixture","fixture",base.c_str());
  uint64_t start=now();off_t previous=0;unsigned rotations=0;unsigned last=0;
  while(now()-start<2100){
   usleep(20000);struct stat s;assert(!stat(path.c_str(),&s));
   assert(s.st_size<=1048576+65536);if(s.st_size<previous)++rotations;previous=s.st_size;
   BoostCandidate value=reader.snapshot();assert(value.value>=last);last=value.value;
  }
  assert(last>=18);if(!failRotation)assert(rotations>=1);else assert(rotations==0);
  start=now();reader.shutdown();assert(now()-start<500);reader.shutdown();
  assert(!unlink(path.c_str()));
 }
 assert(!rmdir(dir));puts("Production async journal: three start/rotate/stop lifecycles plus failed rotation with continuing acquisition, bounded size, advancing samples, bounded idempotent shutdown passed");
}
