#ifndef SUPRA_V2_INPUT_OBSERVER_HPP
#define SUPRA_V2_INPUT_OBSERVER_HPP
#include "dsi_client.hpp"
#include "most/ids.hpp"
#include "most/registry.hpp"
#include <pthread.h>
#include <time.h>
#include <stdio.h>
namespace supra {
// Separate bounded observation tool. No display connection, MOST commands,
// input interception, V1 change, or synthetic values. Subscription only.
struct V2InputObserver {
 pthread_mutex_t lock;nbt::DsiClient client;FILE* journal;bool finished,registered,subscribed;
 unsigned id,self,records;std::vector<nbt::most::RegistryEntry> registry;
 explicit V2InputObserver(FILE* log):journal(log),finished(false),registered(false),subscribed(false),id(0),self(0),records(0){pthread_mutex_init(&lock,0);}
 static unsigned long long now(){timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))return 0;return (unsigned long long)t.tv_sec*1000+t.tv_nsec/1000000;}
 static void attached(nbt::DsiClient* c,void*){
  std::vector<unsigned char> p;nbt::DsiClient::putString(p,"SupraV2InputObserver");c->sendRequest(nbt::most::kReqRegisterClient,p);
  for(unsigned i=0;i<nbt::most::kClientSubscriptionCount;++i)c->setNotification(nbt::most::kClientSubscriptions[i]);
 }
 static void detached(nbt::DsiClient*,void* context){
  V2InputObserver& o=*(V2InputObserver*)context;pthread_mutex_lock(&o.lock);o.registered=o.subscribed=false;o.registry.clear();
  if(!o.finished){fprintf(o.journal,"{\"link_lost_ms\":%llu}\n",now());fflush(o.journal);}pthread_mutex_unlock(&o.lock);
 }
 static void data(nbt::DsiClient* c,uint32_t,uint32_t attr,uint32_t,const uint8_t* p,uint32_t n,void* context){
  using namespace nbt::most;V2InputObserver& o=*(V2InputObserver*)context;
  bool subscribe=false;unsigned clientId=0;pthread_mutex_lock(&o.lock);
  if(o.finished){pthread_mutex_unlock(&o.lock);return;}
  if(attr==kInfoClientResponse&&n>=6){o.id=rdLe32(p);o.self=rdLe16(p+4);o.registered=o.id!=kClientRefused&&o.self!=0;o.subscribed=false;o.registry.clear();subscribe=o.registered;clientId=o.id;}
  if(attr==kAttrRegistry){if(!decodeRegistry(p,n,o.registry))o.registry.clear();}
  if(attr==kInfoMessage&&o.registered&&o.subscribed){View m;if(parseView(p,n,m)&&classify(m)==kNormal&&
    ((m.fblock==0xe5&&(m.fkt==0xc46||m.fkt==0xc47||m.fkt==0xc4f||m.fkt==0xc10||m.fkt==0xc20))||
     (m.fblock==5&&m.inst==0&&(m.fkt==0x228||m.fkt==0xcd0||m.fkt==0xc1f||m.fkt==0xc7a||m.fkt==0xc7b)))){
    const RegistryEntry* source=findRegistryEntry(o.registry,registryKey(m.fblock,m.inst));
    fprintf(o.journal,"{\"observed_ms\":%llu,\"source\":%u,\"destination\":%u,\"self\":%u,\"registered_source\":%s,\"block\":%u,\"instance\":%u,\"function\":%u,\"operation\":%u,\"length\":%u,\"payload\":\"",now(),m.src,m.dst,o.self,source&&source->address==m.src?"true":"false",m.fblock,m.inst,m.fkt,m.op,unsigned(m.len));
    for(unsigned i=0;i<m.len&&i<64;++i)fprintf(o.journal,"%02x",m.data[i]);
    fprintf(o.journal,"\",\"truncated\":%s}\n",m.len>64?"true":"false");fflush(o.journal);++o.records;
   }}
  pthread_mutex_unlock(&o.lock);
  if(subscribe){
   const unsigned short raw[]={0x0500,0xe503,0xe501,0xe510,0xe505,0xe512,0xe514,0xe502};
   std::vector<unsigned short> keys(raw,raw+8);bool ok=c->sendRequest(kReqRegisterDevCtrls,buildRegisterDevCtrls(clientId,keys));
   pthread_mutex_lock(&o.lock);o.subscribed=ok&&o.registered&&o.id==clientId;
   if(!o.finished){fprintf(o.journal,"{\"subscription_sent\":%s,\"input_focus_owned\":false}\n",o.subscribed?"true":"false");fflush(o.journal);}pthread_mutex_unlock(&o.lock);
  }
 }
 void finish(){pthread_mutex_lock(&lock);finished=true;fprintf(journal,"{\"observer_finished\":true,\"records\":%u,\"hud_writes\":0,\"controller_commands\":0,\"input_focus_owned\":false}\n",records);fflush(journal);pthread_mutex_unlock(&lock);}
};
}
#endif
