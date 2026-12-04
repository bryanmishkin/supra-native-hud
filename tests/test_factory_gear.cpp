#include "factory_gear.hpp"
#include "tach_bitmap.hpp"
#include <cassert>
#include <cstring>
#include <limits>
int main(){
 nbt::most::View m;std::memset(&m,0,sizeof(m));m.varTag=2;m.src=0x5000;m.dst=0x205e;m.fblock=5;m.fkt=0x228;m.op=12;m.len=1;
 for(unsigned code=0;code<256;++code){
  unsigned char byte=code;m.data=&byte;supra::Sample raw;
  assert(supra::decodeFactoryGear(m,0x205e,1000,raw));assert(raw.valid==(code<=15));
  assert(!supra::factoryGearDisplay(raw).valid);
  supra::Sample display=supra::factoryGearDisplay(raw,true);assert(display.valid==(code>=1&&code<=12));
  if(code>=5&&code<=12)assert(display.value==code-4);
 }
 unsigned char byte=7;m.data=&byte;supra::Sample raw;
 assert(supra::decodeFactoryGear(m,0x205e,1000,raw));
 m.src=0x5001;assert(!supra::decodeFactoryGear(m,0x205e,2000,raw)&&raw.at==1000);
 m.src=0x5000;m.len=0;assert(supra::decodeFactoryGear(m,0x205e,2000,raw)&&!raw.valid);
 m.len=1;m.op=15;assert(supra::decodeFactoryGear(m,0x205e,2000,raw)&&!raw.valid);
 raw.valid=true;raw.value=std::numeric_limits<double>::quiet_NaN();assert(!supra::factoryGearDisplay(raw).valid);
 supra::Frame f;f.visible=true;f.rpm=1000;for(unsigned i=0;i<24;++i)f.tach[i].lit=false;supra::V2WideOptions o;o.nowMs=1000;
 const std::vector<unsigned char> blank=supra::tachBitmapV2Wide(f,o);
 o.gearValidated=true;o.gear.valid=true;o.gear.at=1000;
 for(int gear=-3;gear<=8;++gear){
  o.gear.value=gear;o.nowMs=1300;assert(supra::tachBitmapV2Wide(f,o)!=blank);
  o.nowMs=1301;assert(supra::tachBitmapV2Wide(f,o)==blank);
 }
}
