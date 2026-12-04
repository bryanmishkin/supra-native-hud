// External sender artwork, using the actual V2 wave/shift/metric renderer.
#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include <fstream>
#include <cstdio>
int main(int argc,char** argv){
 if(argc!=2)return 2;
 supra::V2ShiftPhase phase;
 for(unsigned i=0;i<24;i++){
  supra::Config c;c.maxRpm=7000;c.shiftRpm=6500;c.thresholdsValidated=true;
  supra::Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;
  in.rpm.valid=true;in.rpm.value=1800+(i<20?i:19)*260;in.rpm.at=1137+i*100;
  supra::HudCore core(c);supra::Frame f=core.update(in,in.rpm.at).frame;
  f.boostVisible=true;f.boostPsi=2+i*0.8;
  supra::V2WideOptions o;o.nowMs=in.rpm.at;o.simulated=true;o.performanceValidated=true;
  o.shiftMode=supra::V2WideOptions::Flash;
  o.horsepower.valid=o.torqueLbFt.valid=true;o.horsepower.at=o.torqueLbFt.at=o.nowMs;
  o.torqueLbFt.value=230+i*6;o.horsepower.value=o.torqueLbFt.value*f.rpm/5252.;
  phase.apply(f,o);std::vector<unsigned char> pixels=supra::tachBitmapV2Wide(f,o);
  char name[4096];snprintf(name,sizeof(name),"%s/dashboard-%02u.bgra",argv[1],i);
  std::ofstream out(name,std::ios::binary);out.write((const char*)&pixels[0],pixels.size());if(!out)return 3;
 }
}
