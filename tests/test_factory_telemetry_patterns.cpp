// Characterization of the actual feed, with an offline recording DSI boundary.
// These are discrepancies/limits, not claims of the cause of a vehicle incident.
#include "../src/factory_rpm.cpp"
#include <cassert>
#include <cstdio>
#include <map>
#include <set>

namespace {
supra::Feed* active=0;
std::map<unsigned,unsigned> requests;
std::set<unsigned> notifications;
bool dropRpm=false,dropSport=false,blockSport=false;
uint64_t previousRpm=0,maximumRpmGap=0,blockedCacheAge=0;
void deliver(unsigned function,const unsigned char* data,unsigned size){
 nbt::most::Msg m;m.txType=0;m.varTag=2;m.varVal=0;m.src=0x5000;m.dst=0x205e;
 m.fblock=5;m.inst=0;m.fkt=function;m.opType=12;m.hdrTag=0;m.data.assign(data,data+size);
 std::vector<unsigned char> b=nbt::most::buildMessage(m);
 supra::Feed::data(&active->client,0,nbt::most::kInfoMessage,0,&b[0],b.size(),active);
}
void registerFeed(supra::Feed& f){
 active=&f;supra::feed=&f;requests.clear();notifications.clear();
 dropRpm=dropSport=blockSport=false;previousRpm=maximumRpmGap=blockedCacheAge=0;
 const unsigned char response[]={1,0,0,0,0x5e,0x20},registry[]={1,0,0,0,0,0x50,0,5};
 supra::Feed::attached(&f.client,&f);
 supra::Feed::data(&f.client,0,nbt::most::kInfoClientResponse,0,response,sizeof(response),&f);
 supra::Feed::data(&f.client,0,nbt::most::kAttrRegistry,0,registry,sizeof(registry),&f);
}
void run(supra::Feed& f,unsigned durationUs){
 pthread_t t;assert(!pthread_create(&t,0,supra::Feed::poll,&f));
 usleep(durationUs);assert(!pthread_cancel(t));assert(!pthread_join(t,0));
}
void row(const char* name,supra::Feed& f){
 printf("{\"case\":\"%s\",\"rpm_gets\":%u,\"sport_gets\":%u,\"unit_gets\":%u,\"scale_gets\":%u,\"pending_rpm\":%s,\"rpm_max_gap_ms\":%llu,\"blocked_cache_age_ms\":%llu,\"comm_state_subscribed\":%s}\n",
  name,requests[0xcd0],requests[0xc7b],requests[0xc1f],requests[0xc7a],f.pendingRpm?"true":"false",
  (unsigned long long)maximumRpmGap,(unsigned long long)blockedCacheAge,
  notifications.count(nbt::most::kAttrCommState)?"true":"false");
}
}
namespace nbt {
DsiClient::DsiClient(){}
bool DsiClient::open(const char*,const char*,int,int){return true;}
void DsiClient::setCallbacks(AttachedCb,DataCb,void*){}
bool DsiClient::setNotification(uint32_t attr){notifications.insert(attr);return true;}
void DsiClient::putString(std::vector<uint8_t>&,const char*){}
bool DsiClient::sendRequest(uint32_t kind,const std::vector<uint8_t>& payload){
 if(kind==most::kReqRegisterClient||kind==most::kReqRegisterDevCtrls)return true;
 assert(kind==most::kReqProcessMessage&&payload.size()>4);
 most::View m;assert(most::parseView(&payload[4],payload.size()-4,m));
 assert(m.op==most::kOpGet&&m.src==0x205e&&m.dst==0x5000&&m.fblock==5&&m.inst==0&&m.len==0);
 ++requests[m.fkt];
 if(m.fkt==0xcd0){
  const uint64_t now=supra::clockMs();
  if(previousRpm&&now-previousRpm>maximumRpmGap)maximumRpmGap=now-previousRpm;
  previousRpm=now;
  if(!dropRpm){const unsigned char rpm[]={0x60,0xe0};deliver(m.fkt,rpm,2);}
 }else if(m.fkt==0xc7b){
  if(blockSport){blockSport=false;usleep(650000);blockedCacheAge=supra::clockMs()-active->sample.at;}
  if(!dropSport){const unsigned char pct[]={80,84};deliver(m.fkt,pct,2);}
 }else if(m.fkt==0xc1f){
  if(!dropSport){unsigned char units[12]={0};units[9]=units[10]=2;deliver(m.fkt,units,12);}
 }else if(m.fkt==0xc7a){
  if(!dropSport){const unsigned char scales[]={4,5,0,0,0,0,0,0};deliver(m.fkt,scales,8);}
 }else assert(false);
 return true;
}
}
int main(){
 // Explicit sport demand retains cadence when matching replies keep arriving.
 supra::Feed baseline;registerFeed(baseline);baseline.sport=true;run(baseline,450000);
 assert(requests[0xcd0]>20&&requests[0xc7b]>=4);
 assert(!notifications.count(nbt::most::kAttrCommState));row("explicit_sport_demand_polling",baseline);

 supra::Feed lost;registerFeed(lost);lost.sport=true;dropRpm=true;run(lost,450000);
 assert(requests[0xcd0]==1&&lost.pendingRpm&&requests[0xc7b]>=4);
 row("missing_rpm_reply_with_sport_alive",lost);

 supra::Feed optional;registerFeed(optional);optional.sport=true;dropSport=true;run(optional,450000);
 assert(requests[0xc7b]==1&&requests[0xc1f]==1&&requests[0xc7a]==1&&requests[0xcd0]>20);
 row("unanswered_sport_gets_bounded",optional);

 supra::Feed blocked;registerFeed(blocked);blocked.sport=true;blockSport=true;run(blocked,950000);
 assert(!blockSport&&maximumRpmGap>=650&&blockedCacheAge>=650&&!blocked.pendingRpm);
 row("optional_native_send_blocks_rpm_polling",blocked);

 supra::Feed down;registerFeed(down);const unsigned char comm[]={1,0,0,0};
 supra::Feed::data(&down.client,0,nbt::most::kAttrCommState,0,comm,sizeof(comm),&down);
 run(down,60000);assert(requests[0xcd0]>1&&down.sample.valid);
 row("explicit_comm_not_ok_ignored",down);

 supra::Feed cache;registerFeed(cache);const unsigned char rpm[]={0x60,0xe0};
 deliver(0xcd0,rpm,2);const uint64_t before=cache.sample.at;
 usleep(15000);deliver(0xcd0,rpm,2);
 assert(cache.sample.at>before&&cache.sample.value==6200);
 row("same_cached_wire_value_renews_receipt_timestamp",cache);
 supra::feed=0;active=0;
 return 0;
}
