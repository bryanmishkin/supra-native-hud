#ifndef SUPRA_FACTORY_GEAR_HPP
#define SUPRA_FACTORY_GEAR_HPP
#include "hud_core.hpp"
#include "most/ids.hpp"
#include "most/msg.hpp"
namespace supra {
// Vehicle05/00 GearBox228. Native HMI decoder accepts one enum byte0..15.
// Keep raw enum separate from the display value; this is not an RPM-derived gear.
inline bool decodeFactoryGear(const nbt::most::View& m,unsigned self,uint64_t at,Sample& out){
 if(nbt::most::classify(m)!=nbt::most::kNormal||m.src!=0x5000||m.dst!=self||m.fblock!=5||m.inst||m.fkt!=0x228)return false;
 out=Sample();out.at=at;
 if(m.op!=nbt::most::kOpStatus||m.len!=1||!m.data)return true;
 out.value=m.data[0];out.valid=m.data[0]<=15;return true;
}
inline Sample factoryGearDisplay(const Sample& raw,bool mappingValidated=false){
 Sample s=raw;s.valid=false;
 if(!mappingValidated||!raw.valid||!(raw.value>=0&&raw.value<=15)||raw.value!=int(raw.value))return s;
 const int code=int(raw.value);
 // Native speed-lock confirms1=N,3=P. Reference Vehicle enum supplies R/D
 // and numbered forward gears5..12 ->1..8; actual Supra mapping needs capture.
 if(code==1){s.value=0;s.valid=true;}
 else if(code==2){s.value=-1;s.valid=true;}
 else if(code==3){s.value=-2;s.valid=true;}
 else if(code==4){s.value=-3;s.valid=true;}
 else if(code>=5&&code<=12){s.value=code-4;s.valid=true;}
 return s;
}
}
#endif
