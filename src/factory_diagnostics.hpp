#ifndef SUPRA_FACTORY_DIAGNOSTICS_HPP
#define SUPRA_FACTORY_DIAGNOSTICS_HPP
#include "most/msg.hpp"
#include "most/ids.hpp"
#include <vector>
namespace supra {
// Candidate, not vehicle-qualified. Protocol reference: ID6 Apps MOST.md and
// most_proto.c (MIT, ID6 Apps contributors). See THIRD_PARTY_NOTICES.md.
// Only existing read requests are admitted; this is not a generic UDS bridge.
inline bool factoryDiagnosticAllowed(const unsigned char* p,size_t n){
 if(!p)return false;
 if(n==3&&p[0]==0x22){unsigned did=(p[1]<<8)|p[2];return did==0x4205||did==0x4201||did==0x5940||did==0xf101;}
 if(n==2&&p[0]==1)return p[1]==0||p[1]==0x20||p[1]==0x40||p[1]==5||p[1]==0xd||p[1]==0x33||p[1]==0x42||p[1]==0x5c;
 return false;
}
struct FactoryDiagnosticState {
 enum Result { Idle,Queued,Waiting,Complete,Refused,Lost,Expired };
 Result result;unsigned provider,connected,self;bool admitted,abandoned,poisoned;uint64_t deadline,generation;
 std::vector<unsigned char> request,reply;
 FactoryDiagnosticState():result(Idle),provider(0),connected(0),self(0),admitted(false),abandoned(false),poisoned(false),deadline(0),generation(0){}
 void reset(){
  // Losing a provider with an unanswered sent request gives no drain witness.
  // A later same-address reconnect is insufficient to disambiguate its reply.
  // Keep this candidate route disabled for this process; HSFZ may still recover.
  if(result==Waiting)poisoned=true;
  result=Lost;provider=connected=self=0;admitted=false;abandoned=false;request.clear();reply.clear();++generation;
 }
 void route(unsigned address){if(provider!=address){unsigned observed=connected;reset();provider=address;if(observed==address)connected=observed;}}
 bool ready()const{return !poisoned&&admitted&&self&&provider&&connected==provider;}
 bool begin(const unsigned char*p,size_t n,uint64_t until){
  if(!ready()||result==Queued||result==Waiting||!factoryDiagnosticAllowed(p,n))return false;
  request.assign(p,p+n);reply.clear();deadline=until;result=Queued;abandoned=false;return true;
 }
 bool take(uint64_t at,nbt::most::Msg& m){
  if(result!=Queued)return false;
  if(at>=deadline){result=Expired;return false;}
  if(!ready()){result=Lost;return false;}
  m.txType=0;m.varTag=1;m.varVal=0;m.dst=provider;m.src=self;m.fblock=6;m.inst=0xf0;m.fkt=0x50;m.opType=nbt::most::kOpSet;m.hdrTag=0;
  const unsigned char envelope[]={0x63,0xf0,0x31,1,0xf,0xb,0x12,0,(unsigned char)request.size()};
  m.data.assign(envelope,envelope+sizeof(envelope));m.data.insert(m.data.end(),request.begin(),request.end());result=Waiting;return true;
 }
 void expire(){
  // A sent transaction has no nonce. Keep it outstanding after caller timeout;
  // no subsequent request may consume its late reply. A final matching reply
  // drains it; a provider disconnect invalidates the connection generation.
  if(result==Waiting)abandoned=true;
  else if(result==Queued)result=Expired;
 }
 bool consume(const nbt::most::View& m,uint64_t at){
  using namespace nbt::most;
  const size_t limit=request.size()==3&&request[0]==0x22&&request[1]==0xf1&&request[2]==1?512:64;
  if(result!=Waiting||classify(m)!=kNormal||m.txType!=0||m.src!=provider||m.dst!=self||m.fblock!=6||m.inst!=0xf0||m.fkt!=0x50||m.op!=kOpStatus||!m.data||m.len<5||m.len>9+limit)return false;
  const unsigned char*p=m.data;
  if(p[0]!=0xf0||p[1]!=0x63)return false;
  if(m.len==5&&p[2]==0x7f&&p[3]==0x31){if(p[4]==0x78)return true;result=Refused;reply.clear();return true;}
  if(m.len<9||p[2]!=0x71||p[3]!=1||p[4]!=0xf||p[5]!=0xb||p[6]!=0x12)return false;
  size_t n=(p[7]<<8)|p[8];if(n!=m.len-9||n<2||n>limit)return false;p+=9;
  if(n==3&&p[0]==0x7f&&p[1]==request[0]){if(p[2]==0x78)return true;}
  else{if(p[0]!=(unsigned char)(request[0]+0x40))return false;
   size_t echo=request[0]==0x22?2:1;if(n<=echo||request.size()<=echo)return false;
   for(size_t i=1;i<=echo;++i)if(p[i]!=request[i])return false;
  }
  if(abandoned||at>=deadline){result=Expired;reply.clear();return true;}
  reply.assign(p,p+n);result=Complete;return true;
 }
};
// Uses the existing factory client/poll thread. Caller waits only to its own
// deadline; no callback retains a caller-owned buffer.
bool factoryDiagnosticAvailable();
bool factoryDiagnosticRead(const unsigned char*,size_t,uint64_t,std::vector<unsigned char>&);
struct FactoryDiagnosticStatus {
 unsigned provider,connected,self;bool admitted,poisoned;uint64_t generation;
 FactoryDiagnosticStatus():provider(0),connected(0),self(0),admitted(false),poisoned(false),generation(0){}
};
FactoryDiagnosticStatus factoryDiagnosticStatus();
}
#endif
