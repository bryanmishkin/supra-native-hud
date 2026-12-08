// Runs the actual feed poll loop against a recording DSI boundary, no network.
#include "../src/factory_rpm.cpp"
#include <cassert>
#include <map>
namespace {pthread_mutex_t recordsLock=PTHREAD_MUTEX_INITIALIZER;std::map<unsigned,unsigned> counts;bool subscriptionAccepted=true;}
namespace nbt {
DsiClient::DsiClient(){}
bool DsiClient::open(const char*,const char*,int,int){return true;}
void DsiClient::setCallbacks(AttachedCb,DataCb,void*){}
bool DsiClient::setNotification(uint32_t){return true;}
void DsiClient::putString(std::vector<uint8_t>&,const char*){}
bool DsiClient::sendRequest(uint32_t request,const std::vector<uint8_t>& payload){
 if(request==most::kReqRegisterDevCtrls)return subscriptionAccepted;
 assert(request==most::kReqProcessMessage&&payload.size()>4);
 most::View m;assert(most::parseView(&payload[4],payload.size()-4,m));
 assert(m.op==most::kOpGet&&m.src==0x205e&&m.dst==0x5000&&m.fblock==5&&m.inst==0&&m.len==0);
 assert(m.fkt==0xcd0||m.fkt==0xc1f||m.fkt==0xc7a||m.fkt==0xc7b||m.fkt==0x228);
 pthread_mutex_lock(&recordsLock);++counts[m.fkt];pthread_mutex_unlock(&recordsLock);return true;
}
}
static void run(supra::Feed& f,unsigned duration){pthread_t t;assert(!pthread_create(&t,0,supra::Feed::poll,&f));usleep(duration);assert(!pthread_cancel(t));assert(!pthread_join(t,0));}
static void deliver(supra::Feed& f,unsigned function,const unsigned char* data,unsigned size,unsigned source=0x5000,unsigned op=12){
 nbt::most::Msg m;m.txType=0;m.varTag=2;m.varVal=0;m.src=source;m.dst=0x205e;m.fblock=5;m.inst=0;m.fkt=function;m.opType=op;m.hdrTag=0;m.data.assign(data,data+size);
 std::vector<unsigned char> bytes=nbt::most::buildMessage(m);
 supra::Feed::data(&f.client,0,nbt::most::kInfoMessage,0,&bytes[0],bytes.size(),&f);
}
static void properties(supra::Feed& f){
 unsigned char u[12]={0},s[8]={4,5,0,0,0,0,0,0},v[2]={80,84};u[9]=u[10]=2;
 deliver(f,0xc1f,u,12);deliver(f,0xc7a,s,8);deliver(f,0xc7b,v,2);
}
static bool valid(supra::Feed& f){return f.readout.readings(supra::clockMs()).powerValid;}
static void registerFeed(supra::Feed& f){
 const unsigned char response[6]={1,0,0,0,0x5e,0x20};
 supra::Feed::data(&f.client,0,nbt::most::kInfoClientResponse,0,response,6,&f);
 const unsigned char registry[8]={1,0,0,0,0,0x50,0,5};
 supra::Feed::data(&f.client,0,nbt::most::kAttrRegistry,0,registry,8,&f);
}
int main(){
 supra::Feed f;f.registered=f.registry=f.subscribed=true;f.id=1;f.self=0x205e;
 run(f,350000);assert(counts[0xcd0]>=3&&counts[0xcd0]<=4);assert(!counts[0xc7b]&&!counts[0xc1f]&&!counts[0xc7a]&&!counts[0x228]);
 counts.clear();f.sport=true;run(f,1150000);
 assert(counts[0xcd0]>=10&&counts[0xcd0]<=12);assert(counts[0xc7b]>=10&&counts[0xc7b]<=12);
 assert(counts[0xc1f]==2&&counts[0xc7a]==2);
#ifdef SUPRA_V22
 assert(counts[0x228]==0);
#else
 assert(counts[0x228]>=10&&counts[0x228]<=12);
#endif
 counts.clear();f.registry=false;run(f,150000);assert(counts.empty());
 f.registry=true;f.subscribed=false;run(f,150000);assert(counts.empty());
 f.subscribed=true;supra::Feed::detached(0,&f);run(f,150000);assert(counts.empty());
 assert(!valid(f));
 // Exercise production data callbacks using serialized MOST/DSI payloads.
 supra::Feed fresh;registerFeed(fresh);properties(fresh);assert(!valid(fresh)); // default opt-out
 fresh.sport=true;properties(fresh);assert(valid(fresh));
 supra::FactorySportReadings r=fresh.readout.readings(supra::clockMs());assert(r.power==403.2&&r.torque==320);
 unsigned char pct[2]={0,0};deliver(fresh,0xc7b,pct,2,0x5001);assert(fresh.readout.readings(supra::clockMs()).power==403.2);
 deliver(fresh,0xc7b,pct,2,0x5000,15);assert(!valid(fresh));properties(fresh);assert(valid(fresh));
 const unsigned char badRegistry[8]={1,0,0,0,1,0x50,0,5};
 supra::Feed::data(&fresh.client,0,nbt::most::kAttrRegistry,0,badRegistry,8,&fresh);assert(!valid(fresh));properties(fresh);assert(!valid(fresh));
 registerFeed(fresh);assert(!valid(fresh));deliver(fresh,0xc7b,pct,2);assert(!valid(fresh));properties(fresh);assert(valid(fresh));
 supra::Feed::detached(0,&fresh);assert(!valid(fresh));properties(fresh);assert(!valid(fresh));
 subscriptionAccepted=false;registerFeed(fresh);assert(!fresh.subscribed);properties(fresh);assert(!valid(fresh));
 subscriptionAccepted=true;registerFeed(fresh);properties(fresh);assert(valid(fresh));
 unsigned char gear=7;deliver(fresh,0x228,&gear,1);assert(fresh.gear.valid&&!supra::factoryGearDisplay(fresh.gear).valid);
 assert(supra::factoryGearDisplay(fresh.gear,true).value==3); // Explicit reference-map fixture only.
 deliver(fresh,0x228,&gear,1,0x5001);assert(fresh.gear.valid);
 deliver(fresh,0x228,&gear,1,0x5000,15);assert(!fresh.gear.valid);
 deliver(fresh,0x228,&gear,1);supra::Feed::detached(0,&fresh);assert(!fresh.gear.valid);
 return 0;
}
