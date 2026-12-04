#include "tach_bitmap.hpp"
#include <cassert>
int main(){
 using namespace supra;
 Frame f;f.visible=true;f.rpm=6700;f.shiftLights=5;
 for(unsigned offset=0;offset<250;offset++){
  V2ShiftPhase phase;V2WideOptions o;o.shiftMode=V2WideOptions::Flash;o.nowMs=1000+offset;
  phase.apply(f,o);assert(o.shiftOnsetMs==o.nowMs);
  const std::vector<unsigned char> on=tachBitmapV2Wide(f,o);
  V2WideOptions steady=o;steady.shiftMode=V2WideOptions::Steady;assert(on==tachBitmapV2Wide(f,steady));
  o.nowMs+=125;phase.apply(f,o);assert(on!=tachBitmapV2Wide(f,o));
  o.nowMs+=125;phase.apply(f,o);assert(on==tachBitmapV2Wide(f,o));
  f.shiftLights=0;phase.apply(f,o);f.shiftLights=5;++o.nowMs;phase.apply(f,o);assert(on==tachBitmapV2Wide(f,o));
  o.nowMs+=301;phase.apply(f,o);assert(o.shiftOnsetMs==o.nowMs);
  o.nowMs=1;phase.apply(f,o);assert(o.shiftOnsetMs==1);
  o.shiftMode=V2WideOptions::Steady;++o.nowMs;phase.apply(f,o);
  o.shiftMode=V2WideOptions::Flash;++o.nowMs;phase.apply(f,o);assert(o.shiftOnsetMs==o.nowMs);
  f.visible=false;phase.apply(f,o);f.visible=true;++o.nowMs;phase.apply(f,o);assert(o.shiftOnsetMs==o.nowMs);
 }
}
