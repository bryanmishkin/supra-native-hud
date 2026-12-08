#ifndef SUPRA_V22_SHIFT_TRIGGER_HPP
#define SUPRA_V22_SHIFT_TRIGGER_HPP
#include "hud_core.hpp"
namespace supra {
// Immediate assertion at the selected threshold. Only release is hysteretic.
// A preference change or stale source cannot carry a previous assertion forward.
class V22ShiftTrigger {
 bool active_; double threshold_; uint64_t last_;
public:
 V22ShiftTrigger():active_(false),threshold_(0),last_(0){}
 void apply(Frame& f,double threshold,bool enabled,uint64_t t) {
  if(threshold!=threshold_||t<last_||t-last_>300)active_=false;
  threshold_=threshold;last_=t;
  const bool fresh=f.visible&&t>=f.sampleAt&&t-f.sampleAt<=300&&f.rpm>=0&&f.rpm<=7700;
  if(!enabled||!fresh)active_=false;
  else if(f.rpm>=threshold)active_=true;
  else if(f.rpm<=threshold-100)active_=false;
  f.shiftLights=active_?5:0;
 }
};
}
#endif
