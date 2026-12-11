#include "factory_rpm.hpp"
#include "factory_sport_requests.hpp"
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
#include "factory_notification_research.hpp"
#endif
#ifdef SUPRA_FACTORY_DIAGNOSTICS
#include "factory_diagnostics.hpp"
#endif
// Compile-time offline timing candidates; the released/default cadence stays
// 100 ms. This affects RPM only, not sport, diagnostics or freshness rules.
#ifndef SUPRA_FACTORY_RPM_POLL_MS
#define SUPRA_FACTORY_RPM_POLL_MS 100
#endif
#if SUPRA_FACTORY_RPM_POLL_MS < 5 || SUPRA_FACTORY_RPM_POLL_MS > 100
#error "RPM poll experiment must be between 5 and 100 ms"
#endif
#include "dsi_client.hpp"
#include "most/registry.hpp"
#include <pthread.h>
#include <time.h>
#include <unistd.h>
namespace supra {
using namespace nbt;using namespace nbt::most;
namespace {
uint64_t clockMs(){timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))return 0;return uint64_t(t.tv_sec)*1000+t.tv_nsec/1000000;}
struct Feed {
 pthread_mutex_t lock,sendLock;DsiClient client;uint32_t id;uint16_t self;bool registered,registry,subscribed;uint64_t lastRequest;Sample sample,gear;bool sport,sportDemand;FactorySportRequests sportRequests;FactorySportReadout readout;FactoryRpmStatus timing;
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
 FactoryNotificationResearch notifications;bool commKnown,commOK,ownerWasReady;uint64_t providerGeneration;
 void resetNotificationContext(){++providerGeneration;notifications.reset();sample=Sample();readout.reset();}
 void refreshResearchOwner(){bool ready=researchNativePropertyOwnerReady();if(ready!=ownerWasReady){ownerWasReady=ready;resetNotificationContext();}}
#endif
#ifdef SUPRA_TEST
 bool testStop;
#endif
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 FactoryDiagnosticState diagnostics;
#endif
#ifdef SUPRA_FACTORY_RPM_FAST
 pthread_cond_t updated;bool wakeReady,pendingRpm;uint64_t retryAfter;
#endif
 Feed():id(0),self(0),registered(false),registry(false),subscribed(false),lastRequest(0),sport(false),sportDemand(true){pthread_mutex_init(&lock,0);pthread_mutexattr_t a;pthread_mutexattr_init(&a);pthread_mutexattr_settype(&a,PTHREAD_MUTEX_RECURSIVE);pthread_mutex_init(&sendLock,&a);pthread_mutexattr_destroy(&a);
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
  commKnown=commOK=ownerWasReady=false;providerGeneration=0;
#endif
#ifdef SUPRA_TEST
  testStop=false;
#endif
#ifdef SUPRA_FACTORY_RPM_FAST
  pendingRpm=false;retryAfter=0;wakeReady=false;
#ifdef __APPLE__
  wakeReady=pthread_cond_init(&updated,0)==0;
#else
  pthread_condattr_t ca;if(!pthread_condattr_init(&ca)){
   if(!pthread_condattr_setclock(&ca,CLOCK_MONOTONIC))wakeReady=pthread_cond_init(&updated,&ca)==0;
   pthread_condattr_destroy(&ca);
  }
#endif
#endif
 }
#ifdef SUPRA_FACTORY_RPM_FAST
 void resetRpmWait(){pendingRpm=false;retryAfter=0;if(wakeReady)pthread_cond_broadcast(&updated);}
#endif
 static void attached(DsiClient*c,void*ctx){Feed& f=*(Feed*)ctx;pthread_mutex_lock(&f.sendLock);std::vector<uint8_t> p;DsiClient::putString(p,"SupraFactoryRpm");c->sendRequest(kReqRegisterClient,p);for(unsigned i=0;i<kClientSubscriptionCount;++i)c->setNotification(kClientSubscriptions[i]);pthread_mutex_unlock(&f.sendLock);}
 static void detached(DsiClient*,void* ctx){Feed& f=*(Feed*)ctx;pthread_mutex_lock(&f.lock);++f.timing.resets;f.sample=Sample();f.registered=f.registry=f.subscribed=false;f.lastRequest=0;f.sportRequests.reset();f.readout.reset();f.gear=Sample();
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
 f.commKnown=f.commOK=false;f.resetNotificationContext();
#endif
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 f.diagnostics.reset();
#endif
#ifdef SUPRA_FACTORY_RPM_FAST
 f.resetRpmWait();
#endif
 pthread_mutex_unlock(&f.lock);}
 static void data(DsiClient*c,uint32_t,uint32_t attr,uint32_t,const uint8_t*p,uint32_t n,void*ctx){
  Feed& f=*(Feed*)ctx;bool subscribe=false;uint32_t clientId=0;
  pthread_mutex_lock(&f.lock);
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
  f.refreshResearchOwner();
  if(attr==kAttrCommState){bool ok=n==4&&rdLe32(p)==kCommStateOk;
   if(!f.commKnown||f.commOK!=ok)f.resetNotificationContext();
   f.commKnown=true;f.commOK=ok;
  }
#endif
  if(attr==kInfoClientResponse&&n>=6){f.id=rdLe32(p);f.self=rdLe16(p+4);f.registered=f.id!=kClientRefused&&f.self!=0;f.sample=Sample();f.readout.reset();f.gear=Sample();f.sportRequests.reset();f.subscribed=false;subscribe=f.registered;
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
 f.commKnown=f.commOK=false;f.resetNotificationContext();
#endif
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 f.diagnostics.reset();
#endif
#ifdef SUPRA_FACTORY_RPM_FAST
 f.resetRpmWait();
#endif
 }
  if(attr==kAttrRegistry){std::vector<RegistryEntry> entries;bool ok=decodeRegistry(p,n,entries);const RegistryEntry*r=ok?findRegistryEntry(entries,0x0500):0;
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
   if(f.registry!=bool(r&&r->address==0x5000))f.resetNotificationContext();
#endif
   f.registry=r&&r->address==0x5000;if(!f.registry){f.sample=Sample();f.lastRequest=0;f.readout.reset();f.gear=Sample();f.sportRequests.reset();
#ifdef SUPRA_FACTORY_RPM_FAST
 f.resetRpmWait();
#endif
 }}
  if(attr==kInfoMessage&&f.registered&&f.registry
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
     &&f.subscribed&&f.commKnown&&f.commOK&&researchNativePropertyOwnerReady()
#endif
  ){View m;if(parseView(p,n,m)){const uint64_t at=clockMs();f.timing.lastCallbackMs=at;
#ifdef SUPRA_FACTORY_RPM_FAST
   if(decodeFactoryRpm(m,f.self,at,f.sample)){
    // A validated Status supplies the latest available RPM. The protocol has
    // no request ID here; do not claim to distinguish an unsolicited Status.
    ++f.timing.replies;if(f.sample.valid)f.timing.lastValidMs=at;else ++f.timing.rejected;f.pendingRpm=false;f.retryAfter=f.sample.valid?0:at+100;
    if(f.wakeReady)pthread_cond_broadcast(&f.updated);
   }
#else
   decodeFactoryRpm(m,f.self,at,f.sample);
#endif
   if(f.sport&&f.subscribed){f.sportRequests.consume(m,f.self);f.readout.consume(m,f.self,at);decodeFactoryGear(m,f.self,at,f.gear);}}}
  clientId=f.id;pthread_mutex_unlock(&f.lock);
  // No DSI calls under our mutex: a callback may be reentrant.
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
  if(subscribe){pthread_mutex_lock(&f.sendLock);c->setNotification(kAttrCommState);pthread_mutex_unlock(&f.sendLock);}
#endif
  if(subscribe){std::vector<uint16_t> keys(1,0x0500);
#ifdef SUPRA_FACTORY_DIAGNOSTICS
   keys.push_back(0x06f0);
#endif
   pthread_mutex_lock(&f.sendLock);bool ok=c->sendRequest(kReqRegisterDevCtrls,buildRegisterDevCtrls(clientId,keys));pthread_mutex_unlock(&f.sendLock);pthread_mutex_lock(&f.lock);f.subscribed=ok&&f.registered&&f.id==clientId;pthread_mutex_unlock(&f.lock);}
#ifdef SUPRA_FACTORY_DIAGNOSTICS
  pthread_mutex_lock(&f.lock);
  FactoryDiagnosticState& d=f.diagnostics;
  if(attr==kAttrRegistry){std::vector<RegistryEntry> rows;unsigned address=0,count=0;
   if(decodeRegistry(p,n,rows)&&n==4+rows.size()*4)for(size_t i=0;i<rows.size();++i)if(rows[i].key==0x06f0){address=rows[i].address;++count;}
   d.route(count==1?address:0);
  }
  if(attr==kInfoConnect){std::vector<RegistryEntry> rows;unsigned count=0,address=0;
   if(decodeRegistry(p,n,rows)&&n==4+rows.size()*4){for(size_t i=0;i<rows.size();++i)if(rows[i].key==0x06f0){address=rows[i].address;++count;}if(count)d.connected=count==1?address:0;}
  }
  if(attr==kInfoKeyVector4&&n>=4){unsigned count=rdLe32(p);
   if(count<=1024&&4+size_t(count)*2<=n)for(unsigned i=0;i<count;++i)if(rdLe16(p+4+2*i)==0x06f0){d.reset();break;}
  }
  d.self=f.self;d.admitted=f.registered&&f.subscribed;
  if(attr==kInfoMessage){View m;if(parseView(p,n,m)&&n==32+m.len)if(!d.consume(m,clockMs())&&d.result==FactoryDiagnosticState::Waiting&&m.fblock==6&&m.fkt==0x50)++d.rejectedReplies;}
  pthread_mutex_unlock(&f.lock);
#endif
 }
 // Only the single polling thread calls this wrapper. No file I/O and no DSI
 // calls under lock; callbacks can still arrive synchronously. These fields
 // distinguish waiting for sendLock from blocking in ANY poll-side native send.
 bool pollSend(const std::vector<uint8_t>& q,unsigned fblock,unsigned function){
  pthread_mutex_lock(&lock);timing.pollSendWaiting=true;timing.pollSendWaitMs=clockMs();timing.pollSendFblock=fblock;timing.pollSendFunction=function;timing.pollSendStartMs=timing.pollSendEndMs=0;timing.pollSendOK=false;pthread_mutex_unlock(&lock);
  pthread_mutex_lock(&sendLock);pthread_mutex_lock(&lock);timing.pollSendWaiting=false;timing.pollSendInFlight=true;timing.pollSendStartMs=clockMs();pthread_mutex_unlock(&lock);
  bool ok=client.sendRequest(kReqProcessMessage,q);
  pthread_mutex_lock(&lock);timing.pollSendEndMs=clockMs();timing.pollSendInFlight=false;timing.pollSendOK=ok;if(!ok)++timing.pollSendErrors;pthread_mutex_unlock(&lock);pthread_mutex_unlock(&sendLock);return ok;
 }
 static void* poll(void* ctx){
  Feed& f=*(Feed*)ctx;
  for(;;){
#ifdef SUPRA_TEST
   pthread_mutex_lock(&f.lock);bool stop=f.testStop;pthread_mutex_unlock(&f.lock);if(stop)break;
#endif
   pthread_mutex_lock(&f.lock);uint64_t t=clockMs();f.timing.pollMs=t;bool ready=f.registered&&f.registry&&f.subscribed&&t>=f.lastRequest&&t-f.lastRequest>=SUPRA_FACTORY_RPM_POLL_MS;
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
   ready=false; // Never infer a native request serializer from this fixture.
#endif
#ifdef SUPRA_FACTORY_RPM_FAST
   // Await source progress before another fast request. Do not enqueue timed
   // retries behind a slow reply: the existing stale-source exit bounds silence.
   // Fresh notifications also suppress polling. Status has no request token.
   ready=ready&&t>=f.retryAfter&&!f.pendingRpm&&
     (!f.sample.valid||(t>=f.sample.at&&t-f.sample.at>=SUPRA_FACTORY_RPM_POLL_MS));
   if(ready)f.pendingRpm=true;
#endif
   uint32_t clientId=f.id;uint16_t own=f.self;if(ready){f.lastRequest=t;++f.timing.requests;f.timing.lastRequestMs=t;}pthread_mutex_unlock(&f.lock);
   if(ready){Msg m;m.txType=0;m.varTag=1;m.varVal=0;m.dst=0x5000;m.src=own;m.fblock=5;m.inst=0;m.fkt=0xcd0;m.opType=kOpGet;m.hdrTag=0;std::vector<uint8_t> q;putLe32(q,clientId);std::vector<uint8_t>b=buildMessage(m);q.insert(q.end(),b.begin(),b.end());pthread_mutex_lock(&f.lock);f.timing.sendStartMs=clockMs();f.timing.sendInFlight=true;pthread_mutex_unlock(&f.lock);bool ok=f.pollSend(q,m.fblock,m.fkt);pthread_mutex_lock(&f.lock);f.timing.sendEndMs=clockMs();f.timing.sendInFlight=false;if(!ok)++f.timing.sendErrors;pthread_mutex_unlock(&f.lock);if(!ok){pthread_mutex_lock(&f.lock);f.sample=Sample();
#ifdef SUPRA_FACTORY_RPM_FAST
   f.pendingRpm=false;f.retryAfter=clockMs()+100;if(f.wakeReady)pthread_cond_broadcast(&f.updated);
#endif
   pthread_mutex_unlock(&f.lock);}}
   // One optional send per turn; recheck RPM before the next one. This does
   // not preempt a native send already blocked in the shared transport.
   pthread_mutex_lock(&f.lock);
   t=clockMs();bool sportReady=f.sport&&f.sportDemand&&f.registered&&f.registry&&f.subscribed;
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
   sportReady=false;
#endif
#ifdef SUPRA_V22
   const unsigned sportCount=3; // Manual gear uses the existing diagnostic owner.
#else
   const unsigned sportCount=4;
#endif
   const unsigned function=f.sportRequests.take(t,sportReady,sportCount);
   clientId=f.id;own=f.self;pthread_mutex_unlock(&f.lock);
   if(function){
    Msg m;m.txType=0;m.varTag=1;m.varVal=0;m.dst=0x5000;m.src=own;m.fblock=5;m.inst=0;m.fkt=function;m.opType=kOpGet;m.hdrTag=0;
    std::vector<uint8_t> q;putLe32(q,clientId);std::vector<uint8_t>b=buildMessage(m);q.insert(q.end(),b.begin(),b.end());
    bool ok=f.pollSend(q,m.fblock,m.fkt);
    if(!ok){pthread_mutex_lock(&f.lock);f.readout.reset();f.gear=Sample();pthread_mutex_unlock(&f.lock);}
   }
#ifdef SUPRA_FACTORY_NOTIFICATION_RESEARCH
   pthread_mutex_lock(&f.lock);t=clockMs();f.refreshResearchOwner();
   const bool notificationReady=f.registered&&f.registry&&f.subscribed&&f.commKnown&&f.commOK&&researchNativePropertyOwnerReady();
   const bool valid[]={f.sample.valid&&t>=f.sample.at&&t-f.sample.at<=300,
     f.readout.propertyFresh(0xc1f,t),f.readout.propertyFresh(0xc7a,t),f.readout.propertyFresh(0xc7b,t)};
   const unsigned action=f.notifications.take(t,notificationReady,f.sport&&f.sportDemand,valid);
   const uint64_t generation=f.providerGeneration;clientId=f.id;own=f.self;pthread_mutex_unlock(&f.lock);
   if(action){const unsigned functions[]={0xcd0,0xc1f,0xc7a,0xc7b};
    // Exactly the unqualified framework boundary. No vehicle transport bytes.
    pthread_mutex_lock(&f.sendLock);researchRequestPropertyNotification(clientId,own,functions[action-1],1,generation);pthread_mutex_unlock(&f.sendLock);
   }
#endif
#ifdef SUPRA_FACTORY_DIAGNOSTICS
   // Same registered client and serialized sender as RPM. Diagnostic waits
   // happen on the existing telemetry reader, never on this callback/poll path.
   Msg diagnostic;pthread_mutex_lock(&f.lock);uint64_t diagnosticGeneration=f.diagnostics.generation;
   bool diagnosticDue=f.diagnostics.take(clockMs(),diagnostic);clientId=f.id;pthread_mutex_unlock(&f.lock);
   if(diagnosticDue){std::vector<uint8_t> q;putLe32(q,clientId);std::vector<uint8_t>b=buildMessage(diagnostic);q.insert(q.end(),b.begin(),b.end());
    bool ok=f.pollSend(q,diagnostic.fblock,diagnostic.fkt);
    if(!ok){pthread_mutex_lock(&f.lock);if(f.diagnostics.generation==diagnosticGeneration){f.diagnostics.sendUncertain=true;f.diagnostics.expire();}pthread_mutex_unlock(&f.lock);}
   }
#endif
   #ifdef SUPRA_FACTORY_RPM_FAST
   usleep(1000);
#else
   usleep(SUPRA_FACTORY_RPM_POLL_MS<10?SUPRA_FACTORY_RPM_POLL_MS*1000:10000);
#endif
  }
  return 0;
 }

};
// Process-lifetime object; DSI callbacks must never outlive their storage.
Feed* feed=0;
}
FactoryRpmStatus factoryRpmStatus(){
 if(!feed)return FactoryRpmStatus();pthread_mutex_lock(&feed->lock);FactoryRpmStatus s=feed->timing;s.observedMs=clockMs();s.registered=feed->registered;s.registry=feed->registry;s.subscribed=feed->subscribed;s.sampleValid=feed->sample.valid;s.sampleMs=feed->sample.at;
#ifdef SUPRA_FACTORY_RPM_FAST
 s.pending=feed->pendingRpm;
#endif
 pthread_mutex_unlock(&feed->lock);return s;
}
bool startFactoryRpm(){if(feed)return true;feed=new Feed;
#ifdef SUPRA_FACTORY_RPM_FAST
 if(!feed->wakeReady)return false;
#endif
 feed->client.setQuiet(true);feed->client.setQuietTx(true);feed->client.setCallbacks(Feed::attached,Feed::data,feed);feed->client.setDetachCallback(Feed::detached);if(!feed->client.open(kServerInterface,kServerRole,kInterfaceMajor,kInterfaceMinor))return false;pthread_t t;if(pthread_create(&t,0,Feed::poll,feed))return false;pthread_detach(t);return true;}
bool startFactorySport(bool demanded){if(!startFactoryRpm())return false;pthread_mutex_lock(&feed->lock);feed->sport=true;feed->sportDemand=demanded;pthread_mutex_unlock(&feed->lock);return true;}
void setFactorySportDemand(bool demanded){if(!feed)return;pthread_mutex_lock(&feed->lock);feed->sportDemand=demanded;pthread_mutex_unlock(&feed->lock);}
unsigned factorySportStalled(unsigned waitMs){if(!feed)return 0;pthread_mutex_lock(&feed->lock);unsigned function=feed->sport&&feed->sportDemand&&feed->registered&&feed->registry&&feed->subscribed?feed->sportRequests.stalled(clockMs(),waitMs):0;pthread_mutex_unlock(&feed->lock);return function;}
FactorySportReadings latestFactorySport(){if(!feed)return FactorySportReadings();pthread_mutex_lock(&feed->lock);FactorySportReadings r=feed->readout.readings(clockMs());pthread_mutex_unlock(&feed->lock);return r;}
Sample latestFactoryGear(){if(!feed)return Sample();pthread_mutex_lock(&feed->lock);Sample s=feed->gear;pthread_mutex_unlock(&feed->lock);return s;}
#ifdef SUPRA_FACTORY_DIAGNOSTICS
FactoryDiagnosticStatus factoryDiagnosticStatus(){
 FactoryDiagnosticStatus s;if(!feed)return s;pthread_mutex_lock(&feed->lock);const FactoryDiagnosticState& d=feed->diagnostics;
 s.provider=d.provider;s.connected=d.connected;s.self=d.self;s.admitted=d.admitted;s.poisoned=d.poisoned;s.abandoned=d.abandoned;s.state=d.result;s.generation=d.generation;s.dispatchMs=d.dispatchMs;pthread_mutex_unlock(&feed->lock);return s;
}
bool factoryDiagnosticAvailable(){if(!feed)return false;pthread_mutex_lock(&feed->lock);bool ok=feed->diagnostics.ready()&&feed->diagnostics.result!=FactoryDiagnosticState::Waiting&&feed->diagnostics.result!=FactoryDiagnosticState::Queued;pthread_mutex_unlock(&feed->lock);return ok;}
bool factoryDiagnosticRead(const unsigned char*p,size_t n,uint64_t deadline,std::vector<unsigned char>& out,FactoryDiagnosticObservation* observation){
 out.clear();if(observation)*observation=FactoryDiagnosticObservation();if(!feed||clockMs()>=deadline)return false;
 pthread_mutex_lock(&feed->lock);bool started=feed->diagnostics.begin(p,n,deadline,clockMs());uint64_t generation=feed->diagnostics.generation;
 if(observation)*observation=feed->diagnostics.observation(clockMs());pthread_mutex_unlock(&feed->lock);if(!started)return false;
 for(;;){pthread_mutex_lock(&feed->lock);FactoryDiagnosticState& d=feed->diagnostics;
  if(observation)*observation=d.observation(clockMs());
  if(d.generation!=generation){if(observation)observation->outcome="factory_provider_lost";pthread_mutex_unlock(&feed->lock);return false;}
  if(d.result==FactoryDiagnosticState::Complete){out=d.reply;d.result=FactoryDiagnosticState::Idle;pthread_mutex_unlock(&feed->lock);return true;}
  if(d.result!=FactoryDiagnosticState::Queued&&d.result!=FactoryDiagnosticState::Waiting){pthread_mutex_unlock(&feed->lock);return false;}
  if(clockMs()>=deadline){d.expire();if(observation){*observation=d.observation(clockMs());observation->outcome=d.sendUncertain?"factory_send_uncertain":d.dispatchMs?"factory_reply_deadline":"factory_queue_deadline";}pthread_mutex_unlock(&feed->lock);return false;}
  pthread_mutex_unlock(&feed->lock);usleep(1000);
 }
}
#endif
#ifdef SUPRA_FACTORY_RPM_FAST
bool waitFactoryRpm(uint64_t previous,unsigned timeoutMs){
 if(!feed||!feed->wakeReady)return true;
 pthread_mutex_lock(&feed->lock);
 if(feed->sample.valid&&feed->sample.at<=previous){
  timespec limit;
#ifdef __APPLE__
  limit.tv_sec=timeoutMs/1000;limit.tv_nsec=(timeoutMs%1000)*1000000;
  pthread_cond_timedwait_relative_np(&feed->updated,&feed->lock,&limit);
#else
  if(!clock_gettime(CLOCK_MONOTONIC,&limit)){
   limit.tv_nsec+=(timeoutMs%1000)*1000000;limit.tv_sec+=timeoutMs/1000+limit.tv_nsec/1000000000;limit.tv_nsec%=1000000000;
   pthread_cond_timedwait(&feed->updated,&feed->lock,&limit);
  }
#endif
 }
 bool changed=!feed->sample.valid||feed->sample.at>previous;
 pthread_mutex_unlock(&feed->lock);return changed;
}
#endif
Sample latestFactoryRpm(){if(!feed)return Sample();pthread_mutex_lock(&feed->lock);Sample s=feed->sample;pthread_mutex_unlock(&feed->lock);return s;}
}
