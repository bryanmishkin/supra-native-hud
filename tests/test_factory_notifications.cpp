// Actual Feed/decoders/HudCore; logical native-owner/request and incoming
// notification delivery are explicitly modeled. No sockets or vehicle calls.
#include "../src/factory_rpm.cpp"
#include <cassert>
#include <cstdio>
#include <map>
#include <set>
namespace {
pthread_mutex_t events=PTHREAD_MUTEX_INITIALIZER;
supra::Feed* active=0;
std::map<unsigned,unsigned> renewals;
std::set<unsigned> subscriptions;
bool ownerReady=true,blockOptional=false,insideBlock=false,sendOK=true;
unsigned requestGets=0;
uint64_t generationSeen=0;
void deliver(unsigned function,const unsigned char* data,unsigned n,unsigned source=0x5000,unsigned op=12){
 nbt::most::Msg m;m.txType=0;m.varTag=2;m.varVal=0;m.src=source;m.dst=0x205e;
 m.fblock=5;m.inst=0;m.fkt=function;m.opType=op;m.hdrTag=0;m.data.assign(data,data+n);
 std::vector<unsigned char> b=nbt::most::buildMessage(m);
 supra::Feed::data(&active->client,0,nbt::most::kInfoMessage,0,&b[0],b.size(),active);
}
void rpm(unsigned raw=26400){unsigned char v[]={(unsigned char)(raw>>8),(unsigned char)raw};deliver(0xcd0,v,2);}
void comm(unsigned value){unsigned char p[]={(unsigned char)value,0,0,0};supra::Feed::data(&active->client,0,nbt::most::kAttrCommState,0,p,4,active);}
void registry(bool exists){unsigned char p[]={1,0,0,0,0,0x50,0,5};if(!exists)p[0]=0;supra::Feed::data(&active->client,0,nbt::most::kAttrRegistry,0,p,exists?8:4,active);}
void init(supra::Feed& f){
 active=&f;supra::feed=&f;renewals.clear();subscriptions.clear();requestGets=0;
 ownerReady=true;blockOptional=insideBlock=false;sendOK=true;generationSeen=0;
 const unsigned char p[]={1,0,0,0,0x5e,0x20};
 supra::Feed::attached(&f.client,&f);supra::Feed::data(&f.client,0,nbt::most::kInfoClientResponse,0,p,6,&f);registry(true);comm(2);
 assert(subscriptions.count(nbt::most::kAttrCommState));
}
pthread_t start(supra::Feed& f){pthread_mutex_lock(&f.lock);f.testStop=false;pthread_mutex_unlock(&f.lock);pthread_t t;assert(!pthread_create(&t,0,supra::Feed::poll,&f));return t;}
void stop(supra::Feed& f,pthread_t t){pthread_mutex_lock(&f.lock);f.testStop=true;pthread_mutex_unlock(&f.lock);assert(!pthread_join(t,0));assert(!requestGets);}
void run(supra::Feed& f,unsigned milliseconds){pthread_t t=start(f);usleep(milliseconds*1000);stop(f,t);}
unsigned count(unsigned function){pthread_mutex_lock(&events);unsigned n=renewals[function];pthread_mutex_unlock(&events);return n;}
void row(const char* name,unsigned maxAge=0,unsigned maxGap=0){printf("{\"case\":\"%s\",\"rpm_gets\":%u,\"rpm_notification_requests\":%u,\"sport_notification_requests\":%u,\"max_receipt_age_ms\":%u,\"max_receipt_gap_ms\":%u}\n",name,requestGets,count(0xcd0),count(0xc7b),maxAge,maxGap);}
}
namespace nbt {
DsiClient::DsiClient(){}
bool DsiClient::open(const char*,const char*,int,int){return true;}
void DsiClient::setCallbacks(AttachedCb,DataCb,void*){}
bool DsiClient::setNotification(uint32_t attr){subscriptions.insert(attr);return true;}
void DsiClient::putString(std::vector<uint8_t>&,const char*){}
bool DsiClient::sendRequest(uint32_t kind,const std::vector<uint8_t>&){if(kind==most::kReqProcessMessage)++requestGets;return true;}
}
namespace supra {
bool researchNativePropertyOwnerReady(){return ownerReady;}
bool researchRequestPropertyNotification(unsigned id,unsigned self,unsigned function,unsigned control,uint64_t generation){
 assert(id==1&&self==0x205e&&control==1);
 pthread_mutex_lock(&events);++renewals[function];generationSeen=generation;
 bool block=blockOptional&&function==0xc7b;if(block){blockOptional=false;insideBlock=true;}bool ok=sendOK;pthread_mutex_unlock(&events);
 if(block){usleep(650000);pthread_mutex_lock(&events);insideBlock=false;pthread_mutex_unlock(&events);}
 return ok;
}
}
int main(){
 supra::Feed f;init(f);run(f,20);assert(count(0xcd0)==1&&!count(0xc7b));
 // Burst + unchanged payload: only actual callbacks advance receipt time.
 for(unsigned i=0;i<50;++i)rpm(24000+i*4);
 uint64_t before=supra::latestFactoryRpm().at;usleep(10000);rpm(24196);
 assert(supra::latestFactoryRpm().at>before);uint64_t receipt=supra::latestFactoryRpm().at;
 run(f,100);assert(count(0xcd0)==1&&supra::latestFactoryRpm().at==receipt);row("bursts_equal_values_cached_reads");
 // A change-only source must still expire. Renewal is not a freshness witness.
 supra::Config c;c.maxRpm=7000;c.shiftRpm=6500;c.thresholdsValidated=true;supra::HudCore hud(c);
 supra::Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;rpm();in.rpm=supra::latestFactoryRpm();
 assert(hud.update(in,supra::clockMs()).frame.shiftLights==5);receipt=in.rpm.at;
 run(f,650);assert(count(0xcd0)>=2&&count(0xcd0)<=4&&supra::latestFactoryRpm().at==receipt);
 in.rpm=supra::latestFactoryRpm();assert(hud.update(in,supra::clockMs()).action==supra::ClearOwned);row("silence_withdraws_stale_shift_cue");
 unsigned char bad[]={0xff,0xff};deliver(0xcd0,bad,2);assert(!supra::latestFactoryRpm().valid);
 rpm(24000);assert(supra::latestFactoryRpm().valid);deliver(0xcd0,bad,2,0x5001);assert(supra::latestFactoryRpm().valid);
 deliver(0xcd0,bad,1);assert(!supra::latestFactoryRpm().valid);row("malformed_wrong_source_and_recovery");
 rpm();uint64_t generation=f.providerGeneration;comm(1);assert(!supra::latestFactoryRpm().valid&&f.providerGeneration>generation);
 unsigned requests=count(0xcd0);rpm();run(f,280);assert(!supra::latestFactoryRpm().valid&&count(0xcd0)==requests);
 comm(2);run(f,20);assert(count(0xcd0)==requests+1);rpm();assert(supra::latestFactoryRpm().valid);
 registry(false);rpm();assert(!supra::latestFactoryRpm().valid);registry(true);run(f,20);rpm();assert(supra::latestFactoryRpm().valid);
 // Same-address late Status after return is indistinguishable: retain this
 // negative control instead of asserting that a local generation is on wire.
 receipt=supra::latestFactoryRpm().at;usleep(3000);rpm();assert(supra::latestFactoryRpm().at>receipt);row("provider_loss_return_late_status_ambiguity");
 supra::Feed::detached(0,&f);run(f,20);assert(!supra::latestFactoryRpm().valid);row("detach_and_cooperative_stop");
 supra::Feed unavailable;init(unavailable);ownerReady=false;run(unavailable,280);assert(!count(0xcd0));ownerReady=true;
 sendOK=false;run(unavailable,600);assert(count(0xcd0)==3&&!supra::latestFactoryRpm().valid);row("missing_owner_and_rejected_logical_subscription");
 // New process context/owner: a periodic callback producer runs independently
 // while the poll thread is blocked. This independence is a modeled premise.
 for(unsigned period=10;period<=100;period+=90){
  supra::Feed periodic;init(periodic);periodic.sport=true;blockOptional=true;
  pthread_t t=start(periodic);unsigned maxAge=0,maxGap=0;uint64_t first=supra::clockMs(),last=0,next=first;bool observedBlock=false;
  while(supra::clockMs()-first<950){uint64_t now=supra::clockMs();
   if(now>=next){rpm();uint64_t at=supra::latestFactoryRpm().at;if(last&&at-last>maxGap)maxGap=at-last;last=at;next=now+period;}
   supra::Sample sample=supra::latestFactoryRpm();now=supra::clockMs();if(sample.valid&&now-sample.at>maxAge)maxAge=now-sample.at;
   pthread_mutex_lock(&events);observedBlock=observedBlock||insideBlock;pthread_mutex_unlock(&events);usleep(1000);
  }
  stop(periodic,t);assert(observedBlock&&count(0xcd0)==1&&maxAge<150&&maxGap<150);
  row(period==10?"independent_10ms_callbacks_during_650ms_send":"independent_100ms_callbacks_during_650ms_send",maxAge,maxGap);
  supra::Feed::detached(0,&periodic);assert(!supra::latestFactoryRpm().valid);
 }
 supra::feed=0;active=0;
}
