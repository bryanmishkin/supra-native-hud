#ifndef SUPRA_BOOST_DIAGNOSTICS_HPP
#define SUPRA_BOOST_DIAGNOSTICS_HPP
#include "fault_record.hpp"
#include <sys/stat.h>
#include <stdio.h>
#include <stdlib.h>
namespace supra {
// Avoid the target C++ numeric locale facets: the retained HU runtime can
// set stream failure on numeric insertion while accepting string insertion.
inline std::string boostUnsigned(uint64_t value){char text[21];char* p=text+sizeof(text);*--p=0;do{*--p=char('0'+value%10);value/=10;}while(value);return p;}
inline std::string boostSigned(int64_t value){return value<0?"-"+boostUnsigned(uint64_t(-(value+1))+1):boostUnsigned(uint64_t(value));}

// Only the pressure thread writes these two files. No sync/fsync on the HUD
// handoff path. Retained across normal worker/boot cycles, not power-loss proof.
class BoostErrorJournal {
 std::string path_,pending_;bool disabled_;uint64_t next_;unsigned suppressed_,errors_,rotations_;
 static bool regularOrAbsent(const std::string& p){struct stat s;if(lstat(p.c_str(),&s))return errno==ENOENT;return S_ISREG(s.st_mode)&&s.st_nlink==1&&s.st_size>=0&&s.st_size<=65536;}
 bool append(const std::string& body){
  if(body.size()>4096||!regularOrAbsent(path_)||!regularOrAbsent(path_+".previous"))return false;
  struct stat s;
  if(!stat(path_.c_str(),&s)&&uint64_t(s.st_size)+body.size()>65536){if(rename(path_.c_str(),(path_+".previous").c_str()))return false;++rotations_;}
  int flags=O_WRONLY|O_CREAT|O_APPEND|O_NONBLOCK;
#ifdef O_NOFOLLOW
  flags|=O_NOFOLLOW;
#endif
  int fd=open(path_.c_str(),flags,0600);if(fd<0)return false;
  bool ok=!fstat(fd,&s)&&S_ISREG(s.st_mode)&&s.st_nlink==1&&uint64_t(s.st_size)+body.size()<=65536;
  size_t at=0;unsigned tries=0;
  while(ok&&at<body.size()&&++tries<=8){ssize_t n=write(fd,body.data()+at,body.size()-at);if(n>0)at+=n;else if(n<0&&errno==EINTR)continue;else ok=false;}
  if(close(fd))ok=false;return ok&&at==body.size();
 }
public:
 BoostErrorJournal():disabled_(false),next_(0),suppressed_(0),errors_(0),rotations_(0){const char* p=getenv("SUPRA_V2_BOOST_ERRORS");if(p&&*p)path_=p;}
 unsigned errors()const{return errors_;}
 unsigned suppressed()const{return suppressed_;}
 // fields is an internally constructed JSON object body; raw bytes are hex.
 void event(const std::string& fields,uint64_t at,FILE* ram){
  if(path_.empty()||disabled_)return;
  if(!pending_.empty())++suppressed_;pending_=fields;flush(at,ram);
 }
 void flush(uint64_t at,FILE* ram,bool final=false){
  if(pending_.empty()||disabled_||(!final&&at<next_))return;
  std::ostringstream b;b<<"{"<<pending_<<",\"persistent_coalesced_events\":"<<boostUnsigned(suppressed_)<<",\"journal_rotations_this_worker\":"<<boostUnsigned(rotations_)<<"}\n";
  if(!append(b.str())){++errors_;disabled_=true;fprintf(stderr,"boost diagnostic retention unavailable; pressure/RPM operation continues\n");if(ram){fprintf(ram,"{\"boost_log_error\":true,\"monotonic_ms\":%llu,\"persistent_disabled\":true}\n",(unsigned long long)at);fflush(ram);}}
  else{suppressed_=0;next_=at+1000;}pending_.clear();
 }
};
struct PressureTrace {
 unsigned did,service,pid,kind,length,source,destination,frames,pending,connectionGeneration,recoveryFailures;bool connectionReused;uint64_t requested,recoveryUntil;const char* stage;std::string reason,hex,headerHex;int error;const char* transport;uint64_t factoryQueuedMs,factoryDispatchMs,receivedMs,returnedMs;unsigned rejectedReplies;const char* factoryOutcome;
 PressureTrace():did(0),service(0x22),pid(0),kind(0),length(0),source(0),destination(0),frames(0),pending(0),connectionGeneration(0),recoveryFailures(0),connectionReused(false),requested(0),recoveryUntil(0),stage("idle"),error(0),transport("hsfz"),factoryQueuedMs(0),factoryDispatchMs(0),receivedMs(0),returnedMs(0),rejectedReplies(0),factoryOutcome("unused"){}
 const char* errorName()const{
  // Use the compiler's target constants: QNX's261 is ECONNREFUSED, not a
  // Linux errno. A zero here means no captured system error, not success.
  if(!error)return "none";
  if(error==ECONNREFUSED)return "ECONNREFUSED";
  if(error==ECONNRESET)return "ECONNRESET";
  if(error==ETIMEDOUT)return "ETIMEDOUT";
  if(error==ENETUNREACH)return "ENETUNREACH";
  if(error==EHOSTUNREACH)return "EHOSTUNREACH";
  if(error==EADDRNOTAVAIL)return "EADDRNOTAVAIL";
  return "other";
 }
 void payload(const unsigned char* p,unsigned n){static const char* h="0123456789abcdef";hex.clear();for(unsigned i=0;i<n&&i<64;++i){hex+=h[p[i]>>4];hex+=h[p[i]&15];}}
 std::string fields(uint64_t t)const{
  std::ostringstream b;b<<"\"did\":"<<boostUnsigned(did)<<",\"stage\":"<<jsonString(stage)<<",\"reason\":"<<jsonString(reason)<<",\"system_errno\":"<<boostSigned(error)<<",\"system_error_name\":"<<jsonString(errorName())
   <<",\"requested_ms\":"<<boostUnsigned(requested)<<",\"elapsed_ms\":"<<boostUnsigned(t>=requested?t-requested:0)
   <<",\"request_service\":"<<boostUnsigned(service)<<",\"request_pid\":"<<boostUnsigned(pid)<<",\"diagnostic_transport\":"<<jsonString(transport)
   <<",\"enet_kind\":"<<boostUnsigned(kind)<<",\"enet_length\":"<<boostUnsigned(length)<<",\"source\":"<<boostUnsigned(source)<<",\"destination\":"<<boostUnsigned(destination)
   <<",\"frames_seen\":"<<boostUnsigned(frames)<<",\"pending_responses\":"<<boostUnsigned(pending)<<",\"header_hex\":"<<jsonString(headerHex)
   <<",\"connection_generation\":"<<boostUnsigned(connectionGeneration)<<",\"connection_reused\":"<<(connectionReused?"true":"false")
   <<",\"shared_recovery_failures\":"<<boostUnsigned(recoveryFailures)<<",\"shared_retry_at_ms\":"<<boostUnsigned(recoveryUntil)
   <<",\"factory_queued_ms\":"<<boostUnsigned(factoryQueuedMs)<<",\"factory_dispatch_ms\":"<<boostUnsigned(factoryDispatchMs)<<",\"callback_received_ms\":"<<boostUnsigned(receivedMs)<<",\"caller_returned_ms\":"<<boostUnsigned(returnedMs)<<",\"factory_outcome\":"<<jsonString(factoryOutcome)<<",\"rejected_replies\":"<<boostUnsigned(rejectedReplies)
   <<",\"payload_hex\":"<<jsonString(hex)<<",\"payload_truncated\":"<<(length>66?"true":"false");return b.str();
 }
};
}
#endif
