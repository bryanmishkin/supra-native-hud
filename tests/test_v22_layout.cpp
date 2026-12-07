#include "tach_bitmap.hpp"
#include "manual_gear_candidate.hpp"
#include <cassert>
#include <set>
int main(){
 using namespace supra;Frame f;f.visible=true;f.rpm=7700;f.boostVisible=true;f.boostPsi=-30;f.shiftLights=5;
 for(unsigned i=0;i<24;++i)f.tach[i].lit=true;
 V2WideOptions o;o.nowMs=1000;o.gearValidated=true;o.performanceValidated=true;o.horsepower.valid=o.torqueLbFt.valid=true;o.horsepower.at=o.torqueLbFt.at=1000;o.horsepower.value=o.torqueLbFt.value=2000;
 const unsigned raws[]={0x0c,0xc0,0x81,0x82,0x84,0x88,0x90,0xa0};std::set<std::vector<unsigned char> > distinct;
 for(unsigned g=0;g<8;++g){o.gear=verifiedManualGearDisplay(decodeManualLever(raws[g],1000),1000);std::vector<unsigned char> p=tachBitmapV2Wide(f,o);assert(p.size()==230*36*4);distinct.insert(p);
  // Owner-requested empty band, even at maximum RPM/shift and longest values.
  for(unsigned y=10;y<13;++y)for(unsigned x=0;x<230;++x)for(unsigned c=0;c<3;++c)assert(p[4*(230*y+x)+c]==0);
  for(unsigned i=3;i<p.size();i+=4)assert(p[i]==255);
  for(unsigned x=0;x<230;++x)for(unsigned c=0;c<3;++c)assert(p[4*(230*35+x)+c]==0);
 }
 assert(distinct.size()==8);
}
