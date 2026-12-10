// Production factory poll/callback/state logic with a disclosed DSI boundary.
// No QNX, ECU, vehicle socket or original diagnostic response is simulated as real.
#include "../src/factory_rpm.cpp"
#include <cassert>
#include <cstdio>
using namespace nbt::most;
static supra::Feed* fixture;
static unsigned rpmRequests=0,diagnosticRequests=0;
static bool answer=true;
static void event(unsigned attr,const std::vector<unsigned char>& p){supra::Feed::data(&fixture->client,0,attr,0,p.empty()?0:&p[0],p.size(),fixture);}
static void receive(Msg m){m.varTag=2;m.src=m.dst;m.dst=0x205e;m.opType=12;event(kInfoMessage,buildMessage(m));}
namespace nbt {
DsiClient::DsiClient(){}
bool DsiClient::open(const char*,const char*,int,int){return true;}
void DsiClient::setCallbacks(AttachedCb,DataCb,void*){}
bool DsiClient::setNotification(uint32_t){return true;}
void DsiClient::putString(std::vector<uint8_t>&,const char*){}
bool DsiClient::sendRequest(uint32_t id,const std::vector<uint8_t>& p){
 if(id==kReqRegisterDevCtrls){assert(p.size()==12&&rdLe32(&p[4])==2&&rdLe16(&p[8])==0x500&&rdLe16(&p[10])==0x6f0);return true;}
 assert(id==kReqProcessMessage);Msg m;assert(parseMessage(&p[4],p.size()-4,m));
 if(m.fblock==5){assert(m.fkt==0xcd0);++rpmRequests;m.data.assign(2,0);m.data[0]=0x3e;m.data[1]=0x80;receive(m);return true;}
 assert(m.fblock==6&&m.inst==0xf0&&m.fkt==0x50&&m.src==0x205e&&m.dst==0x1002&&m.opType==0);
 ++diagnosticRequests;assert(m.data.size()==12&&m.data[9]==0x22&&m.data[10]==0x59&&m.data[11]==0x40);
 if(answer){unsigned char body[]={0xf0,0x63,0x71,1,0xf,0xb,0x12,0,4,0x62,0x59,0x40,0x84};m.data.assign(body,body+sizeof(body));receive(m);}return true;
}
}
static std::vector<unsigned char> rows(unsigned address,bool withRpm){std::vector<unsigned char> p;putLe32(p,withRpm?2:1);if(withRpm){putLe16(p,0x5000);putLe16(p,0x500);}putLe16(p,address);putLe16(p,0x6f0);return p;}
static Msg response(){Msg m;m.txType=0;m.varTag=2;m.varVal=0;m.src=0x1002;m.dst=0x205e;m.fblock=6;m.inst=0xf0;m.fkt=0x50;m.opType=12;m.hdrTag=0;unsigned char p[]={0xf0,0x63,0x71,1,0xf,0xb,0x12,0,4,0x62,0x59,0x40,0x84};m.data.assign(p,p+sizeof(p));return m;}
static View view(const Msg& m,std::vector<unsigned char>& b){b=buildMessage(m);View v;assert(parseView(&b[0],b.size(),v));return v;}
int main(){
 using supra::FactoryDiagnosticState;const unsigned char q[]={0x22,0x59,0x40};
 FactoryDiagnosticState d;d.route(0x1002);d.connected=0x1002;d.self=0x205e;d.admitted=true;
 assert(d.begin(q,3,100));Msg send;assert(d.take(10,send));assert(send.dst==0x1002&&send.data.size()==12);
 std::vector<unsigned char> b;Msg m=response();assert(d.consume(view(m,b),50));assert(d.result==FactoryDiagnosticState::Complete&&d.reply[3]==0x84);
 // Reject wrong provider/client/inner ECU, reversed addresses, routine, DID,
 // length, operation and transmission status; retain outstanding ownership.
 for(unsigned i=0;i<11;++i){assert(d.begin(q,3,100));assert(d.take(10,send));m=response();
  switch(i){case 0:++m.src;break;case 1:++m.dst;break;case 2:m.data[6]=0x13;break;case 3:m.data[0]=0x63;break;case 4:++m.data[5];break;case 5:++m.data[11];break;case 6:++m.data[8];break;case 7:m.data.push_back(0);break;case 8:m.opType=0;break;case 9:m.varVal=4;break;case 10:m.varTag=1;break;}
  assert(!d.consume(view(m,b),50)&&d.result==FactoryDiagnosticState::Waiting);m=response();assert(d.consume(view(m,b),50));
 }
 assert(d.begin(q,3,100));assert(d.take(10,send));d.expire();assert(!d.begin(q,3,200));m=response();assert(d.consume(view(m,b),150)&&d.reply.empty()&&d.result==FactoryDiagnosticState::Expired);
 assert(d.begin(q,3,200));assert(d.take(160,send));assert(d.consume(view(m,b),180));
 // The retained original F101 response is68 bytes, exceeding metric bounds.
 // Only that fixed identity read gets the reference tunnel's512-byte ceiling.
 {FactoryDiagnosticState id;id.route(0x1002);id.connected=0x1002;id.self=0x205e;id.admitted=true;
  const unsigned char iq[]={0x22,0xf1,1};assert(id.begin(iq,3,100));assert(id.take(10,send));
  m=response();m.data.resize(9+68,0);m.data[8]=68;m.data[10]=0xf1;m.data[11]=1;
  assert(id.consume(view(m,b),50)&&id.reply.size()==68);
  assert(id.begin(iq,3,100));assert(id.take(10,send));m.data.resize(9+513,0);m.data[7]=2;m.data[8]=1;
  assert(!id.consume(view(m,b),50));
 }
 // Pending does not extend the absolute deadline; final negatives drain.
 {FactoryDiagnosticState nd;nd.route(0x1002);nd.connected=0x1002;nd.self=0x205e;nd.admitted=true;
  assert(nd.begin(q,3,100));assert(nd.take(10,send));m=response();m.data.resize(12);m.data[8]=3;m.data[9]=0x7f;m.data[10]=0x22;m.data[11]=0x78;
  assert(nd.consume(view(m,b),90)&&nd.deadline==100&&nd.result==FactoryDiagnosticState::Waiting);
  m.data[11]=0x31;assert(nd.consume(view(m,b),95)&&nd.result==FactoryDiagnosticState::Complete&&nd.reply[0]==0x7f);
 }
 // No sends after queued deadline; route loss cancels pending work.
 assert(d.begin(q,3,200));assert(!d.take(200,send));assert(d.begin(q,3,300));d.route(0);assert(!d.take(210,send)&&!d.ready());
 for(unsigned service=0;service<256;++service){unsigned char p[]={static_cast<unsigned char>(service),1,0};if(service!=1&&service!=0x22)assert(!supra::factoryDiagnosticAllowed(p,3));}
 unsigned char write[]={0x2e,0x59,0x40};assert(!supra::factoryDiagnosticAllowed(write,3));
 // Actual registration/connect callbacks in either order; no made-up provider.
 supra::Feed f;fixture=&f;supra::feed=&f;std::vector<unsigned char> client;putLe32(client,1);putLe16(client,0x205e);event(kInfoClientResponse,client);
 event(kInfoConnect,rows(0x1002,false));assert(!supra::factoryDiagnosticAvailable());event(kAttrRegistry,rows(0x1002,true));assert(supra::factoryDiagnosticAvailable());
 pthread_t t;assert(!pthread_create(&t,0,supra::Feed::poll,&f));std::vector<unsigned char> reply;
 for(unsigned i=0;i<30;++i){supra::FactoryDiagnosticObservation o;assert(supra::factoryDiagnosticRead(q,3,supra::clockMs()+100,reply,&o));assert(o.queuedMs<=o.dispatchMs&&o.dispatchMs<=o.receivedMs&&o.receivedMs<=o.returnedMs&&!strcmp(o.outcome,"factory_complete"));assert(reply.size()==4&&reply[3]==0x84);}
 assert(!pthread_cancel(t));assert(!pthread_join(t,0));assert(diagnosticRequests==30&&rpmRequests>0);
 answer=false;assert(!pthread_create(&t,0,supra::Feed::poll,&f));uint64_t start=supra::clockMs();supra::FactoryDiagnosticObservation expired;assert(!supra::factoryDiagnosticRead(q,3,start+20,reply,&expired));assert(!strcmp(expired.outcome,"factory_reply_deadline")&&expired.dispatchMs&&!expired.receivedMs);assert(supra::clockMs()-start<100);assert(!supra::factoryDiagnosticAvailable());
 // Lost reply cannot contaminate a repeated query. Factory RPM remains alive.
 usleep(25000);assert(!pthread_cancel(t));assert(!pthread_join(t,0));assert(f.sample.valid&&diagnosticRequests==31);
 std::vector<unsigned char> disconnect;putLe32(disconnect,1);putLe16(disconnect,0x6f0);event(kInfoKeyVector4,disconnect);assert(!supra::factoryDiagnosticAvailable());
 event(kAttrRegistry,rows(0x1002,true));assert(!supra::factoryDiagnosticAvailable());event(kInfoConnect,rows(0x1002,false));assert(!supra::factoryDiagnosticAvailable()&&f.diagnostics.poisoned);
 supra::Feed::detached(0,&f);assert(!supra::factoryDiagnosticAvailable());supra::feed=0;
 puts("factory diagnostic state, native-feed integration, 30 replies, timeout isolation and reconnect controls passed");
}
