// Offline comparison only. Include the exact renderer to reuse its palette,
// gear and cue; this tool does not add a production style or change settings.
#include "../src/tach_bitmap.cpp"
#include "v22_shift_trigger.hpp"
#include <cassert>
#include <fstream>
#include <string>
using namespace supra;
typedef std::vector<unsigned char> Pixels;

static void save(const std::string& path,const Pixels& p){
 assert(p.size()==230*36*4);
 std::ofstream file(path.c_str(),std::ios::binary);assert(file);
 file.write((const char*)&p[0],p.size());assert(file);
}

static void frame(const char* root,const char* name,double rpm,uint64_t at,bool flash,V22ShiftTrigger& trigger,V2ShiftPhase& phase){
 Frame f;f.visible=true;f.rpm=rpm;f.sampleAt=at;
 V2WideOptions o;o.nowMs=at;o.tachColor=1;o.tachMaxRpm=7000;o.shiftRpm=6500;
 o.gearValidated=true;o.gear.valid=true;o.gear.factoryDiagnostics=true;o.gear.value=3;o.gear.at=at;
 o.shiftMode=flash?V2WideOptions::Flash:V2WideOptions::Steady;
 trigger.apply(f,o.shiftRpm,true,at);phase.apply(f,o);
 MinimalOptions m;m.mode=ShiftCueTach;m.tachStyle=4;MinimalSpeedAlert alert;Sample speed;
 Pixels ramp=minimalHudBitmap(f,o,speed,m,alert);
 m.tachStyle=MinimalBar;Pixels bar=minimalHudBitmap(f,o,speed,m,alert);
 for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x){
  const unsigned n=4*(y*230+x);assert(ramp[n+3]==255&&bar[n+3]==255);
  if(x<40||y<10||(x>=110&&x<120&&y<13))
   for(unsigned k=0;k<4;++k)assert(ramp[n+k]==bar[n+k]);
 }
 save(std::string(root)+"/"+name+"-ramp.bgra",ramp);
 save(std::string(root)+"/"+name+"-bar.bgra",bar);
}

int main(int argc,char** argv){
 assert(argc==2);
 const unsigned rpm[]={4250,6000,6500};
 for(unsigned i=0;i<3;++i){
  char name[32];snprintf(name,sizeof(name),"static-%u",rpm[i]);
  V22ShiftTrigger trigger;V2ShiftPhase phase;frame(argv[1],name,rpm[i],1000,false,trigger,phase);
 }
 V22ShiftTrigger trigger;V2ShiftPhase phase;
 for(unsigned i=0;i<200;++i){
  const unsigned t=i*25;
  double value=t<500?2500:t<2500?2500+(t-500)*2.0:t<3750?6500:4250;
  char name[32];snprintf(name,sizeof(name),"motion-%03u",i);
  frame(argv[1],name,value,1000+t,true,trigger,phase);
 }
 puts("203 matched pairs: 230x36 RGBA bounds and identical gear/cue pixels verified");
}
