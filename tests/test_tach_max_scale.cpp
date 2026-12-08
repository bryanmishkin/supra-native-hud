#include "tach_bitmap.hpp"
#include "v22_shift_trigger.hpp"
#include <cassert>
#include <cstdio>
#include <fstream>
#include <string>
using namespace supra;
typedef std::vector<unsigned char> Pixels;
static Frame frame(double rpm,unsigned maximum,unsigned shift) {
 Config c;c.maxRpm=maximum;c.shiftRpm=shift;c.thresholdsValidated=true;
 Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;
 in.rpm.valid=true;in.rpm.value=rpm;in.rpm.at=1000;
 HudCore core(c);return core.update(in,1000).frame;
}
static bool tachPixel(unsigned style,int x,int y) {
 if(style==1)return y<10&&x<213;
 if(style==2)return y<7&&(x<96||x>=134);
 const int dx=x-18,dy=y-17;
 return x<36&&dx*dx+dy*dy>=12*12;
}
static unsigned energy(const Pixels& p,unsigned style) {
 unsigned result=0;
 for(int y=0;y<36;++y)for(int x=0;x<230;++x)if(tachPixel(style,x,y))
  for(unsigned c=0;c<3;++c)result+=p[4*(y*230+x)+c];
 return result;
}
static void black(const Pixels& p) {
 for(unsigned i=0;i<p.size();++i)assert(p[i]==(i%4==3?255:0));
}
int main(int argc,char** argv) {
 assert(argc==1||argc==2);V2WideOptions o;o.nowMs=1000;o.shiftEnabled=false;
 const unsigned rpms[]={0,1000,3500,6000,6500,6700,6999,7000,7100,7700};
 for(unsigned style=1;style<=3;++style){o.dashboardStyle=style;o.tachMaxRpm=7000;
  for(unsigned n=0;n<sizeof(rpms)/sizeof(rpms[0]);++n){
   const unsigned rpm=rpms[n];o.shiftRpm=6500;
   Pixels reference=tachBitmapV2Wide(frame(rpm,7000,6500),o);
   // Exercise real core output with every menu threshold. With the light off,
   // a threshold change must leave the complete dashboard byte-identical.
   for(unsigned shift=1000;shift<=7000;shift+=100){o.shiftRpm=shift;
    assert(tachBitmapV2Wide(frame(rpm,7000,shift),o)==reference);
   }
   if(argc==2){char name[80];snprintf(name,sizeof(name),"/layout-%u-rpm-%u.bgra",style,rpm);
    std::ofstream f((std::string(argv[1])+name).c_str(),std::ios::binary);assert(f);
    f.write((const char*)&reference[0],reference.size());assert(f);
   }
  }
  const unsigned full=energy(tachBitmapV2Wide(frame(7000,7000,6500),o),style);
  assert(energy(tachBitmapV2Wide(frame(6500,7000,6500),o),style)<full);
  assert(energy(tachBitmapV2Wide(frame(6999,7000,6500),o),style)<full);
  assert(energy(tachBitmapV2Wide(frame(7100,7000,6500),o),style)==full);
  // The supplied maximum, not a hidden hardcoded scale, defines completion.
  o.tachMaxRpm=6000;
  const unsigned alternate=energy(tachBitmapV2Wide(frame(6000,6000,5500),o),style);
  assert(alternate==full);
  assert(energy(tachBitmapV2Wide(frame(5999,6000,5500),o),style)<alternate);
  o.tachMaxRpm=7000;o.shiftEnabled=true;o.shiftRpm=6500;
  Frame below=frame(6499,7000,6500),at=frame(6500,7000,6500),max=frame(7000,7000,6500);
  V22ShiftTrigger trigger;trigger.apply(below,6500,true,1000);assert(!below.shiftLights);
  trigger.apply(at,6500,true,1000);assert(at.shiftLights==5);
  assert(energy(tachBitmapV2Wide(at,o),style)<energy(tachBitmapV2Wide(max,o),style));
  o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;
  Pixels on=tachBitmapV2Wide(at,o);o.nowMs=1125;assert(tachBitmapV2Wide(at,o)!=on);
  o.shiftEnabled=false;o.shiftMode=V2WideOptions::Steady;o.nowMs=1000;
  o.tachMaxRpm=0;black(tachBitmapV2Wide(at,o));o.tachMaxRpm=7000;
  Frame hidden=at;hidden.visible=false;black(tachBitmapV2Wide(hidden,o));
 }
 puts("Three layouts: all 61 shift thresholds preserve full frames with light off; max endpoint, overrun clamp, alternate maximum, independent shift onset/flash, invalid scale and hidden controls pass");
}
