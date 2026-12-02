// Runs the actual feed poll loop against a recording DSI boundary, no network.
#include "../src/factory_rpm.cpp"
#include <cassert>
#include <map>
namespace {pthread_mutex_t recordsLock=PTHREAD_MUTEX_INITIALIZER;std::map<unsigned,unsigned> counts;}
namespace nbt {
DsiClient::DsiClient(){}
bool DsiClient::open(const char*,const char*,int,int){return true;}
void DsiClient::setCallbacks(AttachedCb,DataCb,void*){}
bool DsiClient::setNotification(uint32_t){return true;}
void DsiClient::putString(std::vector<uint8_t>&,const char*){}
bool DsiClient::sendRequest(uint32_t request,const std::vector<uint8_t>& payload){
 assert(request==most::kReqProcessMessage&&payload.size()>4);
 most::View m;assert(most::parseView(&payload[4],payload.size()-4,m));
 assert(m.op==most::kOpGet&&m.src==0x205e&&m.dst==0x5000&&m.fblock==5&&m.inst==0&&m.len==0);
 assert(m.fkt==0xcd0||m.fkt==0xc1f||m.fkt==0xc7a||m.fkt==0xc7b);
 pthread_mutex_lock(&recordsLock);++counts[m.fkt];pthread_mutex_unlock(&recordsLock);return true;
}
}
static void run(supra::Feed& f,unsigned duration){pthread_t t;assert(!pthread_create(&t,0,supra::Feed::poll,&f));usleep(duration);assert(!pthread_cancel(t));assert(!pthread_join(t,0));}
int main(){
 supra::Feed f;f.registered=f.registry=f.subscribed=true;f.id=1;f.self=0x205e;
 run(f,350000);assert(counts[0xcd0]>=3&&counts[0xcd0]<=4);assert(!counts[0xc7b]&&!counts[0xc1f]&&!counts[0xc7a]);
 counts.clear();f.sport=true;run(f,1150000);
 assert(counts[0xcd0]>=10&&counts[0xcd0]<=12);assert(counts[0xc7b]>=10&&counts[0xc7b]<=12);
 assert(counts[0xc1f]==2&&counts[0xc7a]==2);
 counts.clear();f.registry=false;run(f,150000);assert(counts.empty());
 f.registry=true;f.subscribed=false;run(f,150000);assert(counts.empty());
 f.subscribed=true;supra::Feed::detached(0,&f);run(f,150000);assert(counts.empty());
 assert(!f.readout.readings(supra::clockMs()).powerValid);
}
