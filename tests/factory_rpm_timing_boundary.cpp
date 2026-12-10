// Host-only DSI boundary. The production feed, decoder, worker and RIC sender
// run unchanged apart from the disclosed compile-time RPM polling interval.
// All factory registrations/replies here are modeled, never vehicle evidence.
#include "dsi_client.hpp"
#include "factory_rpm.hpp"
#include "most/ids.hpp"
#include "most/msg.hpp"
#include <pthread.h>
#include <unistd.h>
#include <time.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cassert>
#include <deque>
#include <string>
namespace {
uint64_t ms(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return uint64_t(t.tv_sec)*1000+t.tv_nsec/1000000;}
struct Pending {unsigned function;uint64_t requested;};
struct Boundary {
 pthread_mutex_t mutex;std::deque<Pending> queue;
 nbt::DsiClient* client;nbt::DsiClient::DataCb callback;void* user;
 uint64_t started,cutoff;unsigned sourcePeriod,serviceMs;FILE* log;
 Boundary():client(0),callback(0),user(0),started(ms()),cutoff(0),sourcePeriod(0),serviceMs(3),log(0){pthread_mutex_init(&mutex,0);}
};
Boundary* state=0;
std::string control(){const char* p=getenv("SUPRA_TEST_DSI_CONTROL");if(!p)return "";FILE* f=fopen(p,"r");if(!f)return "";char b[64]={0};if(!fgets(b,sizeof(b),f))b[0]=0;fclose(f);return b;}
void event(unsigned attr,const unsigned char* p,unsigned n){state->callback(state->client,0,attr,0,p,n,state->user);}
void reply(unsigned function,uint64_t request,uint64_t sampled){
 using namespace nbt::most;
 Msg m;m.txType=0;m.varTag=2;m.varVal=0;m.src=0x5000;m.dst=0x205e;m.fblock=5;m.inst=0;m.fkt=function;m.opType=kOpStatus;m.hdrTag=0;
 unsigned rpm=0;
 if(function==0xcd0){
  // Alternating threshold crossings plus a changing RPM number. Cache period
  // independently limits source updates, without changing reply timestamps.
  uint64_t generation=(sampled-state->started)/13;
  rpm=((sampled-state->started)/337)%2?6600+generation%70:6200+generation%70;
  m.data.push_back((rpm*4)>>8);m.data.push_back((rpm*4)&255);
 }else if(function==0xc1f){m.data.assign(12,0);m.data[9]=m.data[10]=2;}
 else if(function==0xc7a){m.data.assign(8,0);m.data[0]=4;m.data[1]=5;}
 else if(function==0xc7b){m.data.push_back(80);m.data.push_back(84);}
 else assert(false);
 std::vector<unsigned char> bytes=buildMessage(m);uint64_t received=ms();
 event(kInfoMessage,&bytes[0],bytes.size());
 const uint64_t sampleAt=supra::latestFactoryRpm().at;
 pthread_mutex_lock(&state->mutex);
 fprintf(state->log,"{\"event\":\"reply\",\"function\":%u,\"request_ms\":%llu,\"source_ms\":%llu,\"received_ms\":%llu,\"sample_ms\":%llu,\"rpm\":%u,\"queued\":%u}\n",function,(unsigned long long)request,(unsigned long long)sampled,(unsigned long long)received,(unsigned long long)sampleAt,rpm,(unsigned)state->queue.size());fflush(state->log);
 pthread_mutex_unlock(&state->mutex);
}
void* responder(void*){
 for(;;){
  pthread_mutex_lock(&state->mutex);bool have=!state->queue.empty();Pending p;
  if(have){p=state->queue.front();state->queue.pop_front();}
  pthread_mutex_unlock(&state->mutex);
  if(!have){usleep(500);continue;}
  uint64_t sampled=ms();if(state->sourcePeriod)sampled=state->started+(sampled-state->started)/state->sourcePeriod*state->sourcePeriod;
  usleep(state->serviceMs*1000);
  if(p.function==0xcd0&&control()=="drop-rpm\n"){
   pthread_mutex_lock(&state->mutex);fprintf(state->log,"{\"event\":\"dropped_rpm\",\"request_ms\":%llu,\"at_ms\":%llu}\n",(unsigned long long)p.requested,(unsigned long long)ms());fflush(state->log);pthread_mutex_unlock(&state->mutex);
  }else if(!state->cutoff||ms()-state->started<state->cutoff)reply(p.function,p.requested,sampled);
 }
 return 0;
}
}
namespace nbt {
DsiClient::DsiClient():lib_(0),conn_(0),cli_(0),attached_(false),quiet_(false),quietTx_(false),attachedCb_(0),dataCb_(0),detachedCb_(0),user_(0){}
void DsiClient::setCallbacks(AttachedCb a,DataCb d,void* u){attachedCb_=a;dataCb_=d;user_=u;}
void DsiClient::putString(std::vector<uint8_t>&,const char*){}
bool DsiClient::setNotification(uint32_t){return true;}
bool DsiClient::open(const char*,const char*,int,int){
 assert(!state);state=new Boundary;state->client=this;state->callback=dataCb_;state->user=user_;
 const char* path=getenv("SUPRA_TEST_DSI_LOG");const char* dir=getenv("SUPRA_TEST_DSI_DIR");char processPath[1024];
 if(dir){assert(!path);snprintf(processPath,sizeof(processPath),"%s/%ld.jsonl",dir,(long)getpid());path=processPath;}
 assert(path);state->log=fopen(path,"wx");assert(state->log);
 const char* period=getenv("SUPRA_TEST_SOURCE_PERIOD_MS");if(period)state->sourcePeriod=atoi(period);
 const char* delay=getenv("SUPRA_TEST_SERVICE_MS");if(delay)state->serviceMs=atoi(delay);
 const char* cutoff=getenv("SUPRA_TEST_SOURCE_STOP_MS");if(cutoff)state->cutoff=atoi(cutoff);
 fprintf(state->log,"{\"event\":\"start\",\"at_ms\":%llu,\"source_period_ms\":%u,\"service_ms\":%u}\n",(unsigned long long)state->started,state->sourcePeriod,state->serviceMs);fflush(state->log);
 attached_=true;attachedCb_(this,user_);
 const unsigned char registry[8]={1,0,0,0,0,0x50,0,5};event(most::kAttrRegistry,registry,8);
 pthread_t t;assert(!pthread_create(&t,0,responder,0));pthread_detach(t);return true;
}
bool DsiClient::sendRequest(uint32_t request,const std::vector<uint8_t>& payload){
 using namespace most;
 if(request==kReqRegisterClient){const unsigned char response[6]={1,0,0,0,0x5e,0x20};event(kInfoClientResponse,response,6);return true;}
 if(request==kReqRegisterDevCtrls)return true;
 assert(request==kReqProcessMessage&&payload.size()>4);View m;assert(parseView(&payload[4],payload.size()-4,m));
 assert(m.op==kOpGet&&m.src==0x205e&&m.dst==0x5000&&m.fblock==5&&m.inst==0&&m.len==0);
 assert(m.fkt==0xcd0||m.fkt==0xc1f||m.fkt==0xc7a||m.fkt==0xc7b);
 if(m.fkt==0xc7b&&control()=="block-sport\n")usleep(650000);
 Pending p;p.function=m.fkt;p.requested=ms();pthread_mutex_lock(&state->mutex);state->queue.push_back(p);
 fprintf(state->log,"{\"event\":\"request\",\"function\":%u,\"at_ms\":%llu,\"queued\":%u}\n",p.function,(unsigned long long)p.requested,(unsigned)state->queue.size());fflush(state->log);pthread_mutex_unlock(&state->mutex);return true;
}
}
