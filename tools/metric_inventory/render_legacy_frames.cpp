// Compile against the pinned pre-change source for the complete-frame oracle.
#include "tach_bitmap.hpp"
#include <assert.h>
#include <fstream>
#include <unistd.h>
using namespace supra;
static Frame frame(){Frame f;f.visible=true;f.rpm=4250;f.boostVisible=true;f.boostPsi=12.4;return f;}
static V2WideOptions options(){
 V2WideOptions o;o.nowMs=1000;o.performanceValidated=o.gearValidated=true;
 o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
 o.gear.value=4;o.horsepower.value=320;o.torqueLbFt.value=390;
 o.gear.at=o.horsepower.at=o.torqueLbFt.at=1000;return o;
}
static void writeFrame(std::ofstream& out,const Frame& f,const V2WideOptions& o){
 const std::vector<unsigned char> pixels=tachBitmapV2Wide(f,o);assert(pixels.size()==33120);
 out.write(reinterpret_cast<const char*>(&pixels[0]),pixels.size());assert(out.good());
}
int main(int argc,char** argv){
 assert(argc==2&&access(argv[1],F_OK)!=0);
 std::ofstream out(argv[1],std::ios::binary);assert(out);
 for(unsigned style=1;style<=3;++style){
  for(unsigned color=0;color<6;++color)for(int gear=-1;gear<=6;++gear){
   Frame f=frame();V2WideOptions o=options();o.dashboardStyle=style;o.tachColor=color;o.gear.value=gear;writeFrame(out,f,o);
  }
  for(unsigned state=0;state<6;++state){
   Frame f=frame();V2WideOptions o=options();o.dashboardStyle=style;
   if(state==0)o.nowMs=1301;
   if(state==1)f.boostVisible=false;
   if(state==2){f.shiftLights=5;o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;}
   if(state==3){f.shiftLights=5;o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;o.nowMs=1125;}
   if(state==4)f.visible=false;
   if(state==5)f.rpm=8000;
   writeFrame(out,f,o);
  }
 }
 out.close();assert(out.good());return 0;
}
