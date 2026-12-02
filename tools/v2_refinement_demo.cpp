// Offline visual stress sequence. All values, including gear/boost, are synthetic.
#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include <fstream>
#include <cstdio>
#include <cassert>
#include <limits>
#include <time.h>
static double ns(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
int main(int argc,char** argv){
 if(argc!=2)return 2;
 char path[4096];::snprintf(path,sizeof(path),"%s/refinement.csv",argv[1]);
 std::ofstream log(path);log<<"frame,rpm,gear,boost,power,torque,render_us,lit\n";
 for(unsigned i=0;i<85;++i){
  supra::Config c;c.maxRpm=7000;c.shiftRpm=6500;c.thresholdsValidated=true;
  supra::Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;
  const uint64_t now=1000+i*125;
  in.rpm.valid=true;in.rpm.at=now;
  in.rpm.value=i<24?i*300:i<48?(47-i)*300:6700;
  if(i>=58&&i<68)in.rpm.value=(i-58)*777;
  supra::HudCore core(c);supra::Frame f=core.update(in,now).frame;
  supra::V2WideOptions o;o.nowMs=now;o.simulated=true;o.performanceValidated=o.gearValidated=true;
  o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
  o.gear.at=o.horsepower.at=o.torqueLbFt.at=now;
  o.gear.value=i<24?2:i<48?3:i<56?int(i)-49:6;
  o.horsepower.value=i>=58&&i<68?(i-58)*111:403;
  o.torqueLbFt.value=i>=58&&i<68?(i-58)*111:320;
  f.boostVisible=true;f.boostPsi=i<48?i*.5-10:12.4;
  if(i==56)o.gear.value=7;
  if(i==57)o.gear.at=now+1;
  if(i==68){o.horsepower.value=o.torqueLbFt.value=2000;f.boostPsi=-30;}
  if(i==69)f.boostPsi=60;
  if(i>=70&&i<78)o.shiftMode=supra::V2WideOptions::Flash;
  if(i==79||i==80)o.gear.at=o.horsepower.at=o.torqueLbFt.at=now-(i==79?300:301);
  if(i==82){o.horsepower.value=std::numeric_limits<double>::quiet_NaN();o.torqueLbFt.value=2001;f.boostPsi=61;}
  if(i==83)f.visible=false;
  const double start=ns();std::vector<unsigned char> pixels=supra::tachBitmapV2Wide(f,o);const double cost=(ns()-start)/1000;
  assert(pixels.size()==230*36*4);
  for(unsigned n=3;n<pixels.size();n+=4)assert(pixels[n]==255);
  if(i==83)for(unsigned n=0;n<pixels.size();++n)assert(pixels[n]==(n%4==3?255:0));
  unsigned lit=0;for(unsigned n=0;n<24;++n)if(f.tach[n].lit)++lit;
  ::snprintf(path,sizeof(path),"%s/perf-%03u.bgra",argv[1],i);
  std::ofstream out(path,std::ios::binary);out.write((const char*)&pixels[0],pixels.size());if(!out)return 3;
  log<<i<<','<<in.rpm.value<<','<<o.gear.value<<','<<f.boostPsi<<','<<o.horsepower.value<<','<<o.torqueLbFt.value<<','<<cost<<','<<lit<<'\n';
 }
 return log?0:4;
}
