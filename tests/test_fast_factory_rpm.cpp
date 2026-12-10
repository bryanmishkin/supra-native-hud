// Reuse the existing native feed boundary and registration/validation controls.
#define main baseline_test_main
#include "test_factory_sport_feed.cpp"
#undef main
#ifdef SUPRA_FACTORY_RPM_FAST
static void* updateAfterWait(void* ptr){
 usleep(10000);unsigned char value[]={0x65,0x90};deliver(*(supra::Feed*)ptr,0xcd0,value,2);return 0;
}
int main(){
 supra::Feed f;assert(f.wakeReady);supra::feed=&f;registerFeed(f);
 // No reply means one pending request, not a queue of repeated fast GETs.
 counts.clear();run(f,350000);assert(counts[0xcd0]==1&&f.pendingRpm);
 supra::FactoryRpmStatus waiting=supra::factoryRpmStatus();assert(waiting.pending&&waiting.requests==1&&waiting.replies==0&&waiting.lastRequestMs&&waiting.sendStartMs<=waiting.sendEndMs&&!waiting.sendInFlight);
 unsigned char rpm[]={0x60,0xe0}; // 6200 RPM
 deliver(f,0xcd0,rpm,2,0x5001);assert(f.pendingRpm&&!f.sample.valid);
 run(f,40000);assert(counts[0xcd0]==1);
 deliver(f,0xcd0,rpm,2);assert(!f.pendingRpm&&f.sample.valid);
 run(f,40000);assert(counts[0xcd0]==2&&f.pendingRpm);supra::FactoryRpmStatus replied=supra::factoryRpmStatus();assert(replied.replies==1&&replied.lastValidMs&&replied.lastCallbackMs>=replied.lastValidMs);
 // A rejected source reply uses bounded retry, never the fast interval.
 deliver(f,0xcd0,rpm,2,0x5000,15);assert(!f.sample.valid&&!f.pendingRpm);
 run(f,40000);assert(counts[0xcd0]==2);
 run(f,90000);assert(counts[0xcd0]==3&&f.pendingRpm);
 supra::Feed::detached(0,&f);run(f,150000);assert(counts[0xcd0]==3&&!f.pendingRpm);
 registerFeed(f);deliver(f,0xcd0,rpm,2);
 uint64_t old=f.sample.at;pthread_t t;assert(!pthread_create(&t,0,updateAfterWait,&f));
 uint64_t start=supra::clockMs();assert(supra::waitFactoryRpm(old,100));assert(supra::clockMs()-start<80);assert(!pthread_join(t,0));
 // An update before entering the wait is not lost.
 assert(supra::waitFactoryRpm(old,100));
 start=supra::clockMs();assert(!supra::waitFactoryRpm(f.sample.at,5));assert(supra::clockMs()-start>=4&&supra::clockMs()-start<80);
 deliver(f,0xcd0,rpm,1);assert(supra::waitFactoryRpm(f.sample.at,100));
 supra::Feed::detached(0,&f);assert(supra::waitFactoryRpm(0,5));
 // Contract limitation: a matching unsolicited Status has no correlation
 // token. It can release pending even with no answer to the earlier GET.
 // Retain this control rather than claiming a strict single in-flight RPC.
 registerFeed(f);counts.clear();f.lastRequest=0;run(f,25000);
 assert(counts[0xcd0]==1&&f.pendingRpm);
 for(unsigned i=0;i<3;++i){deliver(f,0xcd0,rpm,2);run(f,100000);}
 assert(counts[0xcd0]==4&&f.pendingRpm&&f.sample.valid);
 assert(supra::factoryRpmStatus().resets==2&&supra::factoryRpmStatus().rejected>=1);
 supra::feed=0;puts("Fast RPM pending/reply/error/detach/wake/timeout controls passed.");
}
#endif
