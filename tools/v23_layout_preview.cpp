#include "tach_bitmap.hpp"
#include "dashboard_style_preference.hpp"
#include <cstdio>
#include <cassert>
#include <string>
int main(int argc,char** argv){
 assert(argc==2);supra::Frame f;f.visible=true;f.rpm=4250;f.boostVisible=true;f.boostPsi=12.4;
 supra::V2WideOptions o;o.nowMs=1000;o.gearValidated=o.performanceValidated=true;o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
 o.gear.value=4;o.horsepower.value=320;o.torqueLbFt.value=390;o.gear.at=o.horsepower.at=o.torqueLbFt.at=1000;o.shiftRpm=6700;
 const char* names[]={"wave","converge","orbit"};
 for(unsigned style=1;style<=3;++style)for(unsigned color=0;color<6;++color)for(unsigned shift=0;shift<2;++shift){
  o.dashboardStyle=style;o.tachColor=color;f.rpm=shift?6700:4250;f.shiftLights=shift?5:0;
  std::vector<unsigned char> p=supra::tachBitmapV2Wide(f,o);assert(p.size()==230*36*4);
  char name[120];snprintf(name,sizeof(name),"/%s-%u-%u.bgra",names[style-1],color,shift);std::string path=argv[1];path+=name;
  FILE* out=fopen(path.c_str(),"wb");assert(out);assert(fwrite(&p[0],1,p.size(),out)==p.size());assert(!fclose(out));
 }
}
