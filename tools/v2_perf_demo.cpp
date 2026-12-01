// Offline synthetic performance sequence, including the selectable shift menu.
#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include <fstream>
#include <cstdio>
#include <cstdlib>
int main(int argc,char** argv){
 if(argc!=2)return 2;
 for(unsigned i=0;i<85;++i){
  supra::Config c;c.maxRpm=7000;c.shiftRpm=6500;c.thresholdsValidated=true;
  supra::Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;
  in.rpm.valid=true;in.rpm.value=i<60?1500+i*90:6700;in.rpm.at=1000+i*100;
  supra::HudCore core(c);supra::Frame f=core.update(in,in.rpm.at).frame;
  supra::V2WideOptions o;o.nowMs=in.rpm.at;o.simulated=true;o.performanceValidated=true;
  o.shiftMode=i<70?supra::V2WideOptions::Steady:supra::V2WideOptions::Flash;
  o.menu=i==60||i==70;
  o.horsepower.valid=o.torqueLbFt.valid=true;o.horsepower.at=o.torqueLbFt.at=o.nowMs;
  o.torqueLbFt.value=320;o.horsepower.value=320*in.rpm.value/5252.;
  f.boostVisible=true;f.boostPsi=18.;
  if(i==84){o.horsepower.at=o.torqueLbFt.at=0;f.boostVisible=false;}
  std::vector<unsigned char> p=supra::tachBitmapV2Wide(f,o);
  char path[4096];::snprintf(path,sizeof(path),"%s/perf-%03u.bgra",argv[1],i);
  std::ofstream out(path,std::ios::binary);out.write((const char*)&p[0],p.size());if(!out)return 3;
 }
 return 0;
}
