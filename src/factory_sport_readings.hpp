#ifndef SUPRA_FACTORY_SPORT_READINGS_HPP
#define SUPRA_FACTORY_SPORT_READINGS_HPP
#include "factory_sport_values.hpp"
namespace supra {
// Values in the factory-selected units, not calibrated mechanical horsepower.
struct FactorySportReadings {
 double power,torque; unsigned powerUnit,torqueUnit;
 uint64_t at; bool powerValid,torqueValid;
 FactorySportReadings():power(0),torque(0),powerUnit(0),torqueUnit(0),at(0),powerValid(false),torqueValid(false){}
};
inline unsigned factorySportScale(unsigned code,bool torque){
 if(code<12)return (code+1)*80;
 if(code==12)return 120;
 if(code==13)return 200;
 if(torque&&code==14)return 40;
 return 0; // Do not retain the factory consumer's previous scale on unknown codes.
}
class FactorySportReadout {
 FactorySportValues values_; FactorySportScaling scale_; FactorySportUnits units_;
 uint64_t last_; bool haveLast_;
 void invalidateValues(){values_.powerValid=values_.torqueValid=false;}
 static bool fresh(uint64_t at,uint64_t now,uint64_t limit){return at<=now&&now-at<=limit;}
public:
 FactorySportReadout():last_(0),haveLast_(false){}
 void reset(){values_=FactorySportValues();scale_=FactorySportScaling();units_=FactorySportUnits();last_=0;haveLast_=false;}
 bool propertyFresh(unsigned function,uint64_t now)const{
  if(function==0xc1f)return units_.valid&&fresh(units_.at,now,5000);
  if(function==0xc7a)return units_.valid&&scale_.valid&&fresh(scale_.at,now,5000);
  return function==0xc7b&&units_.valid&&scale_.valid&&
    (values_.powerValid||values_.torqueValid)&&fresh(values_.at,now,300);
 }
 bool consume(const nbt::most::View& m,unsigned self,uint64_t at){
  if(!sportMessage(m,self,0xc1f)&&!sportMessage(m,self,0xc7a)&&!sportMessage(m,self,0xc7b))return false;
  // Arrival times must come from one monotonic clock. A reversal loses all state.
  if(haveLast_&&at<last_){reset();return true;}
  last_=at;haveLast_=true;
  if(m.fkt==0xc1f){
   FactorySportUnits next;decodeFactorySportUnits(m,self,at,next);
   if(!next.valid||!units_.valid||next.power!=units_.power||next.torque!=units_.torque){scale_.valid=false;invalidateValues();}
   units_=next;
  }else if(m.fkt==0xc7a){
   FactorySportScaling next;decodeFactorySportScaling(m,self,at,next);
   if(!next.valid||!scale_.valid||next.codeA!=scale_.codeA||next.codeB!=scale_.codeB||next.metadataA!=scale_.metadataA||next.metadataB!=scale_.metadataB||next.metadataC!=scale_.metadataC||next.metadataD!=scale_.metadataD)invalidateValues();
   // Require scale receipt after the current unit configuration.
   if(!units_.valid)next.valid=false;
   scale_=next;
  }else{
   decodeFactorySportValues(m,self,at,values_);
   if(!units_.valid||!scale_.valid)invalidateValues();
  }
  return true;
 }
 FactorySportReadings readings(uint64_t now)const{
  FactorySportReadings r;
  // Configuration heartbeat policy is conservative and awaits live validation.
  if(!units_.valid||!scale_.valid||!fresh(units_.at,now,5000)||!fresh(scale_.at,now,5000)||!fresh(values_.at,now,300))return r;
  const unsigned p=factorySportScale(scale_.codeB,false),t=factorySportScale(scale_.codeA,true);
  r.powerUnit=units_.power;r.torqueUnit=units_.torque;r.at=values_.at;
  r.powerValid=units_.powerValid&&values_.powerValid&&p;
  r.torqueValid=units_.torqueValid&&values_.torqueValid&&t;
  if(r.powerValid)r.power=values_.powerPercent*p/100.;
  if(r.torqueValid)r.torque=values_.torquePercent*t/100.;
  return r;
 }
};
}
#endif
