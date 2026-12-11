#include "minimal_hud.hpp"
#include <cassert>
#include <cstdio>
#include <limits>
using namespace supra;
typedef std::vector<unsigned char> Pixels;
static Pixels render(const Frame& f,const V2WideOptions& o,unsigned style){
 MinimalOptions m=minimalOptions(style,MinimalPreferences());MinimalSpeedAlert alert;
 return minimalHudBitmap(f,o,Sample(),m,alert);
}
static bool black(const Pixels& p){
 assert(p.size()==230*36*4);
 for(unsigned i=0;i<p.size();++i){if(i%4==3)assert(p[i]==255);else if(p[i])return false;}
 return true;
}
int main(){
 Frame f;f.visible=true;f.sampleAt=1000;
 V2WideOptions o;o.nowMs=1000;o.tachColor=1;o.gearValidated=o.gear.valid=o.gear.factoryDiagnostics=true;o.gear.at=1000;
 assert(minimalOptions(MinimalBar,MinimalPreferences()).mode==ShiftCueTach);
 const unsigned rpms[]={0,1000,4250,6000,6500,7000,7700};
 for(int gear=-1;gear<=6;++gear)for(unsigned r=0;r<7;++r)for(unsigned cue=0;cue<2;++cue){
  o.gear.value=gear;f.rpm=rpms[r];f.shiftLights=cue?5:0;
  Pixels a=render(f,o,MinimalRamp),b=render(f,o,MinimalBar);assert(a.size()==b.size());
  for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x){
   const unsigned n=4*(y*230+x);assert(b[n+3]==255);
   if(x<40||y<10||(x>=110&&x<120&&y<13))for(unsigned k=0;k<4;++k)assert(a[n+k]==b[n+k]);
  }
 }
 // Continuous, monotonic fill; no full-scale change when shift point changes.
 o.warningColors[0]=o.warningColors[1]=o.warningColors[2]=1;unsigned prior=0;
 for(unsigned rpm=0;rpm<=7700;rpm+=25){
  f.rpm=rpm;Pixels p=render(f,o,MinimalBar);unsigned lit=0;
  for(unsigned x=40;x<224;++x)if(p[4*(25*230+x)]>200)++lit;
  assert(lit>=prior&&lit<=184);prior=lit;
  if(rpm>=7000)assert(lit==184);
 }
 f.rpm=4250;Pixels reference=render(f,o,MinimalBar);
 for(unsigned shift=1000;shift<=7000;shift+=100){o.shiftRpm=shift;assert(render(f,o,MinimalBar)==reference);}
 // Existing unavailable-gear glyph and freshness gates survive unchanged.
 o.gear.valid=false;Pixels dash=render(f,o,MinimalBar);o.gear.valid=true;o.gear.at=599;assert(render(f,o,MinimalBar)==dash);
 o.gear.at=1001;assert(render(f,o,MinimalBar)==dash);o.gear.at=1000;o.gear.value=7;assert(render(f,o,MinimalBar)==dash);
 o.gear.value=3;o.gearValidated=false;assert(render(f,o,MinimalBar)==dash);o.gearValidated=true;
 f.sampleAt=699;assert(black(render(f,o,MinimalBar)));f.sampleAt=1001;assert(black(render(f,o,MinimalBar)));f.sampleAt=1000;
 f.visible=false;assert(black(render(f,o,MinimalBar)));f.visible=true;
 f.rpm=std::numeric_limits<double>::quiet_NaN();assert(black(render(f,o,MinimalBar)));
 f.rpm=6500;f.shiftLights=5;o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;
 for(unsigned dt=0;dt<=250;dt+=125){
  o.nowMs=1000+dt;f.sampleAt=o.gear.at=o.nowMs;
  Pixels a=render(f,o,MinimalRamp),b=render(f,o,MinimalBar);
  for(unsigned y=3;y<13;++y)for(unsigned x=110;x<120;++x)for(unsigned k=0;k<4;++k)assert(a[4*(y*230+x)+k]==b[4*(y*230+x)+k]);
  assert((b[4*(3*230+110)]!=0)==(dt!=125));
 }
 puts("Horizontal bar: 112 matched gear/cue cases, continuous fill, scale independence, invalid/stale input suppression and identical flash phases passed");
}
