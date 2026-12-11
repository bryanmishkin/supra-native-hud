// Production callbacks consume the retained native service's decoded output.
// The generated header is a fixture re-encoding, not a captured DSI stream.
#include "../src/factory_rpm.cpp"
#include "native_optional_corpus.hpp"
#include <cassert>
#include <cstdio>
namespace { unsigned registrations=0; }
namespace nbt {
DsiClient::DsiClient(){}
bool DsiClient::open(const char*,const char*,int,int){return true;}
void DsiClient::setCallbacks(AttachedCb,DataCb,void*){}
bool DsiClient::setNotification(uint32_t){return true;}
void DsiClient::putString(std::vector<uint8_t>&,const char*){}
bool DsiClient::sendRequest(uint32_t id,const std::vector<uint8_t>& p){
 assert(id==most::kReqRegisterDevCtrls);
 assert(p.size()>=8);unsigned owner=most::rdLe32(&p[0]), count=most::rdLe32(&p[4]);
 assert(owner==nativeClients[0].id||owner==nativeClients[1].id);
 assert(count==(owner==nativeClients[0].id?1U:2U));
 assert(most::rdLe16(&p[8])==0x0500);
 if(count==2)assert(most::rdLe16(&p[10])==0x06f0);
 ++registrations;return true;
}
}
static void deliver(supra::Feed& f,uint32_t attr,const unsigned char* p,unsigned n){
 supra::Feed::data(&f.client,0,attr,0,p,n,&f);
}
static void registered(supra::Feed& f,unsigned index){
 std::vector<unsigned char> p;
 nbt::most::putLe32(p,nativeClients[index].id);nbt::most::putLe16(p,nativeClients[index].address);
 deliver(f,nbt::most::kInfoClientResponse,&p[0],p.size());
 // Separately disclosed historical provider-address fixture; the registration
 // response does not supply or discover these registry rows.
 const unsigned char registry[]={2,0,0,0,0,0x50,0,5,2,0x10,0xf0,6};
 deliver(f,nbt::most::kAttrRegistry,registry,sizeof(registry));
 const unsigned char connected[]={1,0,0,0,2,0x10,0xf0,6};
 deliver(f,nbt::most::kInfoConnect,connected,sizeof(connected));
}
int main(){
 supra::Feed rpm,optional(true);registered(rpm,0);registered(optional,1);
 assert(registrations==2&&rpm.registered&&optional.registered&&rpm.subscribed&&optional.subscribed);
 assert(!rpm.diagnosticEnabled&&optional.diagnosticEnabled);
 optional.sport=true;
 uint64_t now=supra::clockMs();
 for(unsigned i=0;i<3;++i)assert(optional.sportRequests.take(now,true,3));
 const unsigned char read[]={0x22,0x59,0x40};
 assert(optional.diagnostics.begin(read,sizeof(read),now+1000));
 nbt::most::Msg request;assert(optional.diagnostics.take(now,request));
 for(unsigned i=0;i<nativeRecordCount;++i){
  const NativeRecord& r=nativeRecords[i];
  supra::Feed& f=r.context==nativeClients[0].context?rpm:optional;
  assert(r.context==nativeClients[0].context||r.context==nativeClients[1].context);
  const uint64_t previous=rpm.sample.at;
  deliver(f,nbt::most::kInfoMessage,r.bytes,r.size);
  if(i>1)assert(rpm.sample.at==previous); // Fan-out cannot refresh unrelated RPM.
  assert(!optional.sample.valid);
 }
 assert(rpm.sample.valid&&rpm.sample.value==4000);
 assert(!rpm.readout.readings(supra::clockMs()).powerValid);
 supra::FactorySportReadings values=optional.readout.readings(supra::clockMs());
 assert(values.powerValid&&values.power==403.2&&values.torque==320);
 assert(optional.diagnostics.result==supra::FactoryDiagnosticState::Complete);
 assert(optional.diagnostics.reply.size()==4&&optional.diagnostics.reply[3]==0x84);
 assert(rpm.diagnostics.reply.empty());
 for(unsigned i=0;i<3;++i)assert(!optional.sportRequests.pending(i));
 const uint64_t stamp=rpm.sample.at;
 supra::Feed::detached(0,&optional);
 assert(!optional.registered&&!optional.readout.readings(supra::clockMs()).powerValid);
 assert(rpm.registered&&rpm.sample.valid&&rpm.sample.at==stamp);
 // Replay after detach cannot resurrect optional cached values or mint RPM age.
 for(unsigned i=0;i<nativeRecordCount;++i)if(nativeRecords[i].context==nativeClients[1].context)
  deliver(optional,nbt::most::kInfoMessage,nativeRecords[i].bytes,nativeRecords[i].size);
 assert(!optional.readout.readings(supra::clockMs()).powerValid&&rpm.sample.at==stamp);
 supra::Feed::detached(0,&rpm);assert(!rpm.sample.valid);
 puts("Native-assigned identities, production controller keys, native fan-out destination/role filters, RPM provenance, sport values/pending drain and independent detach passed");
}
