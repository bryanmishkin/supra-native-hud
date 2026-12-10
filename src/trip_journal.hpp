#ifndef SUPRA_TRIP_JOURNAL_HPP
#define SUPRA_TRIP_JOURNAL_HPP
#include "boost_diagnostics.hpp"
#include <sys/statvfs.h>
#include <string.h>
#include <time.h>
#include <pthread.h>
namespace supra {
// Persistent, bounded reference-car diagnostics. Sixteen resident sessions,
// each with two 256 KiB detail segments, two 128 KiB critical segments,
// plus a small immutable start record. Worker
// handoffs share their resident session. No fsync on the display/reader path.
class TripJournal {
 std::string base_; unsigned dropped_; bool failed_;
 struct LocalGuard { bool owned;static pthread_mutex_t& mutex(){static pthread_mutex_t m=PTHREAD_MUTEX_INITIALIZER;return m;}
  LocalGuard():owned(pthread_mutex_trylock(&mutex())==0){}~LocalGuard(){if(owned)pthread_mutex_unlock(&mutex());}
 };
 static int flags(int f){
#ifdef O_NOFOLLOW
  f|=O_NOFOLLOW;
#endif
  return f;
 }
 static bool regular(const std::string& p,uint64_t limit,bool absent=true){
  struct stat s;if(lstat(p.c_str(),&s))return absent&&errno==ENOENT;
  return S_ISREG(s.st_mode)&&s.st_nlink==1&&s.st_uid==geteuid()&&!(s.st_mode&0077)&&s.st_size>=0&&uint64_t(s.st_size)<=limit;
 }
 static bool writeAll(int fd,const std::string& s){
  size_t at=0;unsigned attempts=0;
  while(at<s.size()&&++attempts<16){ssize_t n=write(fd,s.data()+at,s.size()-at);if(n>0)at+=n;else if(n<0&&errno==EINTR)continue;else return false;}
  return at==s.size();
 }
 static bool lock(int fd){struct flock l;memset(&l,0,sizeof(l));l.l_type=F_WRLCK;l.l_whence=SEEK_SET;return fcntl(fd,F_SETLK,&l)==0;}
 static bool space(const std::string& p){struct statvfs s;return !statvfs(p.c_str(),&s)&&uint64_t(s.f_bavail)*s.f_frsize>=8*1024*1024+32768;}
 static bool reset(const std::string& p,const std::string& body){
  if(!regular(p,262144))return false;
  int fd=open(p.c_str(),flags(O_WRONLY|O_CREAT|O_TRUNC|O_NONBLOCK),0600);if(fd<0)return false;
  bool ok=writeAll(fd,body);if(fsync(fd))ok=false;if(close(fd))ok=false;return ok;
 }
public:
 TripJournal():dropped_(0),failed_(false){const char* p=getenv("SUPRA_V22_TRIP_BASE");if(p)base_=p;}
 unsigned dropped()const{return dropped_;}
 bool failed()const{return failed_;}
 // Called once after existing resident singleton admission; never by a worker.
 // A corrupt index refuses logging, rather than guessing which evidence to erase.
 static std::string begin(const std::string& root,uint64_t nowMs){
  std::string dir=root+"/trips-v22";struct stat s;
  if(mkdir(dir.c_str(),0700)&&errno!=EEXIST)return "";
  if(lstat(dir.c_str(),&s)||!S_ISDIR(s.st_mode)||s.st_uid!=geteuid()||(s.st_mode&0077)||!space(dir))return "";
  std::string index=dir+"/index";if(!regular(index,32))return "";
  int fd=open(index.c_str(),flags(O_RDWR|O_CREAT|O_NONBLOCK),0600);if(fd<0)return "";
  if(!lock(fd)){close(fd);return "";}
  char b[33];ssize_t n=read(fd,b,32);uint64_t generation=0;bool ok=n>=0;
  if(n==0){for(unsigned i=0;i<16;++i){const char* old[]={".jsonl",".previous.jsonl",".start.json",".lock",".critical.jsonl",".critical.previous.jsonl"};for(unsigned j=0;j<6;++j){std::string p=dir+"/trip-"+boostUnsigned(i)+old[j];if(!lstat(p.c_str(),&s)||errno!=ENOENT)ok=false;}}}
  if(n){if(n<2||b[n-1]!='\n')ok=false;for(ssize_t i=0;ok&&i<n-1;++i){if(b[i]<'0'||b[i]>'9'||generation>1000000000000ULL)ok=false;else generation=generation*10+b[i]-'0';}}
  if(!ok){close(fd);return "";}++generation;
  std::string base=dir+"/trip-"+boostUnsigned(generation%16);
  const char* suffix[]={".jsonl",".previous.jsonl",".start.json",".lock",".critical.jsonl",".critical.previous.jsonl"};
  for(unsigned i=0;i<6;++i)if(!regular(base+suffix[i],i==3?0:262144))ok=false;
  // Commit allocation before touching an old slot. Interrupted allocation costs
  // a slot, not reuse of an ambiguous generation. Keep original bytes elsewhere.
  std::string number=boostUnsigned(generation)+"\n";
  if(ok&&(lseek(fd,0,SEEK_SET)<0||ftruncate(fd,0)||!writeAll(fd,number)||fsync(fd)))ok=false;
  if(ok){std::string start="{\"trip_start\":true,\"schema\":1,\"generation\":"+boostUnsigned(generation)+",\"wall_epoch\":"+boostSigned(time(0))+",\"monotonic_ms\":"+boostUnsigned(nowMs)+",\"pid\":"+boostSigned(getpid())+",\"retained_sessions\":16,\"segment_bytes\":262144,\"critical_segment_bytes\":131072,\"old_slot_discarded\":"+(generation>16?"true":"false")+"}\n";
   ok=reset(base+".start.json",start)&&reset(base+".jsonl",start)&&reset(base+".previous.jsonl","")&&reset(base+".lock","")&&reset(base+".critical.jsonl",start)&&reset(base+".critical.previous.jsonl","");}
  close(fd);return ok?base:"";
 }
 void critical(const std::string& fields,uint64_t nowMs){event(fields,nowMs,true);}
 void event(const std::string& fields,uint64_t nowMs,bool critical=false){
  if(base_.empty())return;
  if(failed_){++dropped_;return;}
  LocalGuard local;if(!local.owned){++dropped_;return;}
  const unsigned budget=critical?131072:262144;
  std::string prefix=base_+(critical?".critical":"");
  std::string path=prefix+".jsonl",previous=prefix+".previous.jsonl",lp=base_+".lock";
  if(!regular(lp,0,false)||!regular(path,budget,false)||!regular(previous,budget,false)){error();return;}
  int guard=open(lp.c_str(),flags(O_WRONLY|O_NONBLOCK));if(guard<0){error();return;}
  if(!lock(guard)){close(guard);++dropped_;return;}
  bool ok=space(base_.substr(0,base_.find_last_of('/')));struct stat s;bool rotated=false;
  std::string body="{\"monotonic_ms\":"+boostUnsigned(nowMs)+",\"wall_epoch\":"+boostSigned(time(0))+",\"pid\":"+boostSigned(getpid())+",\"dropped_records\":"+boostUnsigned(dropped_)+","+fields+"}\n";
  if(body.size()>8192)ok=false;
  if(ok&&(stat(path.c_str(),&s)||uint64_t(s.st_size)+body.size()+128>budget)){
   ok=!rename(path.c_str(),previous.c_str());rotated=ok;
  }
  int fd=ok?open(path.c_str(),flags(O_WRONLY|O_CREAT|O_APPEND|O_NONBLOCK),0600):-1;
  if(fd<0)ok=false;
  if(ok&&rotated)ok=writeAll(fd,"{\"segment_rotated\":true,\"older_segment_discarded\":true,\"coverage_may_be_incomplete\":true}\n");
  if(ok)ok=writeAll(fd,body);
  if(fd>=0&&close(fd))ok=false;
  close(guard);if(!ok)error();else dropped_=0;
 }
 void error(){++dropped_;failed_=true;fprintf(stderr,"V2.2 trip retention unavailable; coverage incomplete; display operation continues\n");}
};
}
#endif
