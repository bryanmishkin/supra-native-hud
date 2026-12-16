#include "v22_frame_preferences.hpp"
#include <cassert>
#include <cstdio>
int main(){
 supra::V22FramePreferences p;
 const supra::DisplayProfile saved=p.display;
 for(unsigned style=supra::Wave;style<=supra::MinimalSpeedFlash;++style){
  p.style=style;assert(p.needsFactorySport()==(style<supra::Ramp));
  assert(p.display==saved);
 }
 p.style=supra::Wave;
 for(unsigned i=0;i<5;++i)p.display.slots[i]=supra::MetricGear;
 assert(!p.needsFactorySport());
 p.display.slots[4]=supra::MetricPower;assert(p.needsFactorySport());
 p.display.slots[4]=supra::MetricTorque;assert(p.needsFactorySport());
 p.style=supra::MinimalRamp;assert(!p.needsFactorySport());
 puts("All eight view scopes, saved fields, HP-only and TQ-only demand passed");
}
