#define SUPRA_RESIDENT_NO_MAIN
#include "../tools/supra_resident.cpp"
#include <cassert>
#ifdef __QNXNTO__
static char* mkdtemp(char* pattern){size_t n=strlen(pattern);for(unsigned i=0;i<100;++i){unsigned value=(unsigned(getpid())+i)%1000000;snprintf(pattern+n-6,7,"%06u",value);if(!mkdir(pattern,0700))return pattern;if(errno!=EEXIST)return 0;}return 0;}
#endif
static std::string terminal(const char* reason){return std::string("{\"reason\":\"")+reason+"\",\"frames\":9,\"cleanup_verified\":true,\"factory_activity\":false,\"monitor_unknown\":false,\"automatic_resume\":false,\"shared_instance_preserved\":true}\n";}
#ifndef SUPRA_REAP_TEST_ENTRY
#define SUPRA_REAP_TEST_ENTRY main
#endif
int SUPRA_REAP_TEST_ENTRY(){
 unsetenv("SUPRA_V22_TRIP_BASE"); // Never inherit the installed journal path.
 char tmp[]="/tmp/supra-retention-XXXXXX";assert(mkdtemp(tmp));std::string root=std::string(tmp)+"/root",state=std::string(tmp)+"/ram";assert(!mkdir(root.c_str(),0700)&&!mkdir(state.c_str(),0700));
 assert(privateDir(root));Resident r(root.c_str(),state.c_str());r.cleanupProven=true;r.lastWaitStatus=512;
 saveText(state+"/worker.result",terminal("RPM stale"));saveText(state+"/active.jsonl","{\"rpm\":6500}\n");r.evidence("worker_exit",false);
 std::string first=recordTail(root+"/fault-first.json",1000000);assert(first.find("6500")!=std::string::npos&&first.find("RPM stale")!=std::string::npos);assert(r.evidenceSlot==1);
 r.evidence("worker_exit",false);assert(r.evidenceSlot==1);
 saveText(state+"/worker.result",terminal("invalid/stale RPM"));r.evidence("worker_exit",false);assert(r.evidenceSlot==2);assert(recordTail(root+"/fault-recent-1.json",1000000).find("invalid/stale RPM")!=std::string::npos);
 assert(recordTail(root+"/fault-first.json",1000000)==first);
 // Replay the saved zero-frame factory race through the real reap path.
 for(unsigned variant=0;variant<4;++variant){
  Resident race(root.c_str(),state.c_str());
  std::string result="{\"reason\":\"factory_activity_quiesced\",\"frames\":"+std::string(variant==1?"1":"0")+",\"cleanup_verified\":"+(variant==2?"false":"true")+",\"factory_activity\":true,\"monitor_unknown\":"+(variant==3?"true":"false")+",\"automatic_resume\":false,\"shared_instance_preserved\":true}\n";
  saveText(state+"/worker.result",result);race.child=fork();assert(race.child>=0);if(!race.child)_exit(2);
  for(unsigned n=0;race.child&&n<1000;++n){race.reap();usleep(1000);}assert(!race.child);
  if(!variant){assert(!race.lease.failed()&&race.cleanupProven&&race.retryAfter>now());race.spawn();assert(!race.child);assert(!race.lease.available());}
  else assert(race.lease.failed());
 }
 // The real reap path must never turn an absent, oversized, malformed or
 // incomplete result into permission to start another worker.
 for(unsigned variant=0;variant<4;++variant){
  Resident rejected(root.c_str(),state.c_str());rejected.cleanupProven=false;
  const std::string valid=terminal("RPM stale");
  if(!variant)assert(!unlink((state+"/worker.result").c_str()));
  else saveText(state+"/worker.result",variant==1?std::string(17000,' ')+valid:variant==2?"garbage\n":valid.substr(0,valid.size()/2));
  rejected.child=fork();assert(rejected.child>=0);if(!rejected.child)_exit(2);
  for(unsigned n=0;rejected.child&&n<1000;++n){rejected.reap();usleep(1000);}
  assert(!rejected.child&&rejected.lease.failed()&&!rejected.cleanupProven&&!rejected.ioRetries);
 }
 unlink((state+"/last-result").c_str());unlink((state+"/worker.result").c_str());unlink((state+"/active.jsonl").c_str());assert(!rmdir(state.c_str()));assert(recordTail(root+"/fault-first.json",1000000)==first);
 Resident next(root.c_str(),state.c_str());next.evidence("resident_terminal",true);assert(recordTail(root+"/fault-first.json",1000000)==first);
 Resident unavailable((root+"/missing").c_str(),state.c_str());unavailable.evidence("worker_exit",false);assert(unavailable.lease.failed()&&unavailable.retryAfter==~uint64_t(0));
 for(unsigned i=0;i<4;++i){char p[32];snprintf(p,sizeof(p),"/fault-recent-%u.json",i);unlink((root+p).c_str());}unlink((root+"/fault-first.json").c_str());rmdir(root.c_str());rmdir(tmp);
 puts("Real resident evidence: first preserved, changed reason immediate, repeat throttled, RAM deletion/restart survival, failed storage blocks resume");return 0;
}
