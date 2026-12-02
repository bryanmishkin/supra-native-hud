#ifndef SUPRA_V2_CONTROLLER_MENU_HPP
#define SUPRA_V2_CONTROLLER_MENU_HPP
#include "v2_shift_menu.hpp"
#include "most/msg.hpp"
namespace supra {
// CCS35up wire layout documented by the retained NBT reference decoder.
// No subscription or takeover here. Input focus must come from a separately
// verified authority; having a HUD bitmap is NOT proof of controller focus.
class V2ControllerMenu {
 V2ShiftMenu menu_;bool rotary_,keys_,push_,armed_;unsigned pos_,counter_;
 unsigned char keysState_[7];uint64_t lastRotary_,lastKeys_;
 void resetInput(){rotary_=keys_=push_=armed_=false;}
public:
 V2ControllerMenu():rotary_(false),keys_(false),push_(false),armed_(false),pos_(0),counter_(0),lastRotary_(0),lastKeys_(0){}
 void tick(uint64_t now,bool parked,bool displayOwned,bool inputFocused){
  menu_.tick(now,parked,displayOwned&&inputFocused);
  if(!parked||!displayOwned||!inputFocused){menu_.cancel();resetInput();}
 }
 void disconnect(){menu_.cancel();resetInput();}
 bool feed(const nbt::most::View& m,unsigned source,unsigned self,unsigned instance,uint64_t now,bool parked,bool displayOwned,bool inputFocused){
  tick(now,parked,displayOwned,inputFocused);
  if(!parked||!displayOwned||!inputFocused)return false;
  if(nbt::most::classify(m)!=nbt::most::kNormal||!source||m.src!=source||m.dst!=self||m.fblock!=0xe5||m.inst!=instance)return false;
  if(m.fkt!=0xc46&&m.fkt!=0xc47&&m.fkt!=0xc4f)return false;
  if(m.op!=12||!m.data){disconnect();return false;}
  const unsigned char* d=m.data;
  if(m.fkt==0xc46){
   if(m.len!=8||d[3]>1||d[4]>12||d[5]||d[6]||d[7]!=255){disconnect();return false;}
   const unsigned pos=(unsigned(d[1])<<8)|d[2];
   if(!rotary_||now<lastRotary_||now-lastRotary_>300){
    if(rotary_)menu_.cancel();rotary_=true;pos_=pos;counter_=d[0];push_=d[3]!=0;armed_=false;lastRotary_=now;return false;
   }
   const unsigned step=(unsigned(d[0])-counter_)&255;
   if(!step)return false; // duplicates must not refresh freshness or press state
   if(step>127){disconnect();return false;}
   int delta=int((pos-pos_)&65535);if(delta>32767)delta-=65536;
   if(delta>8||delta< -8){disconnect();return false;}
   pos_=pos;counter_=d[0];lastRotary_=now;
   if(d[4]){menu_.cancel();armed_=false;} // unbound tilt never confirms
   if(delta){menu_.rotate(delta,now,true,true);armed_=false;}
   if(d[3]&&!push_)armed_=menu_.visible();
   bool saved=false;
   if(!d[3]&&push_&&armed_){saved=menu_.confirm(now,true,true);armed_=false;}
   push_=d[3]!=0;return saved;
  }
  if(m.len!=(m.fkt==0xc47?7u:8u)||(m.fkt==0xc4f&&d[7]!=7)){disconnect();return false;}
  for(unsigned i=0;i<7;++i)if(d[i]>1){disconnect();return false;}
  if(!keys_||now<lastKeys_||now-lastKeys_>300){
   if(keys_)menu_.cancel();keys_=true;for(unsigned i=0;i<7;++i)keysState_[i]=d[i];lastKeys_=now;return false;
  }
  bool foreign=false;for(unsigned i=0;i<7;++i)if(i!=2&&d[i]&&!keysState_[i])foreign=true;
  if(foreign){menu_.cancel();armed_=false;}
  else if(d[2]&&!keysState_[2]){menu_.open(now,true,true);armed_=false;}
  for(unsigned i=0;i<7;++i)keysState_[i]=d[i];lastKeys_=now;return false;
 }
 void apply(V2WideOptions& options)const{menu_.apply(options);}
 bool visible()const{return menu_.visible();}
 V2WideOptions::ShiftMode saved()const{return menu_.saved();}
};
}
#endif
