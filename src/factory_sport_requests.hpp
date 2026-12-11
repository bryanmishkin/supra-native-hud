#ifndef SUPRA_FACTORY_SPORT_REQUESTS_HPP
#define SUPRA_FACTORY_SPORT_REQUESTS_HPP
#include "factory_sport_readings.hpp"
namespace supra {
// One tracked logical Get per property. MOST Status has no request nonce:
// unsolicited Status can release pending too. Demand changes and elapsed time
// never cancel ownership. A failed native send is conservatively still pending.
class FactorySportRequests {
 bool pending_[4]; uint64_t sent_[4]; unsigned cursor_;
public:
 FactorySportRequests(){reset();}
 void reset(){cursor_=0;for(unsigned i=0;i<4;++i){pending_[i]=false;sent_[i]=0;}}
 static unsigned function(unsigned i){const unsigned f[]={0xc1f,0xc7a,0xc7b,0x228};return i<4?f[i]:0;}
 bool pending(unsigned i)const{return i<4&&pending_[i];}
 unsigned stalled(uint64_t now,unsigned waitMs)const{
  for(unsigned i=0;i<4;++i)if(pending_[i]&&sent_[i]&&now>=sent_[i]&&now-sent_[i]>=waitMs)return function(i);
  return 0;
 }
 unsigned take(uint64_t now,bool demanded,unsigned count){
  if(!demanded||count==0||count>4)return 0;
  for(unsigned n=0;n<count;++n){unsigned i=(cursor_+n)%count;
   if(!pending_[i]&&(!sent_[i]||(now>=sent_[i]&&now-sent_[i]>=(i<2?1000:100)))){
    pending_[i]=true;sent_[i]=now;cursor_=(i+1)%count;return function(i);
   }
  }
  return 0;
 }
 void consume(const nbt::most::View& m,unsigned self){
  if(m.op!=nbt::most::kOpStatus&&m.op!=15)return;
  for(unsigned i=0;i<4;++i)if(sportMessage(m,self,function(i)))pending_[i]=false;
 }
};
}
#endif
