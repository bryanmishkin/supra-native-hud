#ifndef SUPRA_V2_SHIFT_MENU_HPP
#define SUPRA_V2_SHIFT_MENU_HPP
#include "tach_bitmap.hpp"
namespace supra {
// Transport-independent menu. No controller subscription or car input takeover.
// Caller must explicitly open while parked with established display ownership.
class V2ShiftMenu {
 V2WideOptions::ShiftMode saved_,selected_;bool open_;uint64_t last_;
public:
 explicit V2ShiftMenu(V2WideOptions::ShiftMode initial=V2WideOptions::Steady):saved_(initial),selected_(initial),open_(false),last_(0){}
 bool open(uint64_t now,bool parked,bool owned){if(!parked||!owned)return false;selected_=saved_;open_=true;last_=now;return true;}
 void cancel(){open_=false;selected_=saved_;}
 void tick(uint64_t now,bool parked,bool owned){if(open_&&(!parked||!owned||now<last_||now-last_>=10000))cancel();}
 bool rotate(int delta,uint64_t now,bool parked,bool owned){
  tick(now,parked,owned);if(!open_||!delta)return false;
  // Two fixed entries: no wrap or multi-event bounce at either end.
  selected_=delta>0?V2WideOptions::Flash:V2WideOptions::Steady;last_=now;return true;
 }
 bool confirm(uint64_t now,bool parked,bool owned){
  tick(now,parked,owned);if(!open_)return false;saved_=selected_;open_=false;return true;
 }
 void apply(V2WideOptions& options)const{options.menu=open_;options.shiftMode=open_?selected_:saved_;}
 bool visible()const{return open_;}
 V2WideOptions::ShiftMode saved()const{return saved_;}
};
}
#endif
