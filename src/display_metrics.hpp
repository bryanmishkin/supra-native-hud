#ifndef SUPRA_DISPLAY_METRICS_HPP
#define SUPRA_DISPLAY_METRICS_HPP
#include "hud_core.hpp"
#include <stddef.h>
namespace supra {
// Stable persisted IDs. Candidates are deliberately not selectable.
enum DisplayMetric { MetricRpm, MetricBoost, MetricPower, MetricTorque, MetricGear,
 MetricOil, MetricCoolant, MetricVoltage, MetricSpeed, MetricBarometer, MetricCount };
struct MetricDefinition { const char* name; const char* label; unsigned pid,bytes,staleMs; };
inline const MetricDefinition& metricDefinition(unsigned id) {
 static const MetricDefinition definitions[MetricCount]={
  {"RPM","RPM",0,0,300},{"Boost (PSI)","PSI",0,0,300},
  {"Horsepower","HP",0,0,300},{"Torque (lb-ft)","TQ",0,0,300},{"Gear","GEAR",0,0,300},
  {"Oil temperature (F)","OIL F",0x5c,1,2000},{"Coolant temperature (F)","CLT F",0x05,1,2000},
  {"System voltage (V)","VOLTS",0x42,2,2000},{"Road speed (MPH)","MPH",0x0d,1,500},
  {"Atmospheric pressure (kPa)","KPA",0x33,1,2000}};
 return definitions[id<MetricCount?id:0];
}
// Factory diagnostics are serialized: a mixed pressure/gear/optional cycle is
// about240ms at the measured54-66ms reply times. Speed shares every other
// optional turn, so its oldest request can be about550ms old before replacement.
// These explicit display ceilings never change a sample's original timestamp.
inline unsigned metricFreshnessMs(unsigned id,bool factoryDiagnostics){
 if(factoryDiagnostics&&(id==MetricBoost||id==MetricGear))return 400;
 if(factoryDiagnostics&&id==MetricSpeed)return 600;
 return metricDefinition(id).staleMs;
}
struct ExtraReadings { Sample samples[MetricCount-MetricOil]; };
// Exact service01 positive replies. No speculative F4xx DID translation.
inline bool decodeStandardMetric(unsigned id,const unsigned char* p,size_t n,uint64_t requested,uint64_t received,Sample& out) {
 out=Sample();if(id<MetricOil||id>=MetricCount||!p)return false;
 const MetricDefinition& d=metricDefinition(id);
 if(n!=d.bytes+2||p[0]!=0x41||p[1]!=d.pid||received<requested||received-requested>100)return false;
 double value=p[2];
 if(id==MetricOil||id==MetricCoolant)value=(value-40)*1.8+32;
 if(id==MetricVoltage)value=(unsigned(p[2])*256+p[3])/1000.0;
 if(id==MetricSpeed)value*=0.621371192237334;
 out.value=value;out.at=requested;out.valid=true;return true;
}
// Support pages must arrive in order, following the previous continuation bit.
class StandardSupport {
 unsigned next_;bool done_;unsigned masks_[3];bool known_[3];
public:
 StandardSupport():next_(0),done_(false){for(unsigned i=0;i<3;++i){masks_[i]=0;known_[i]=false;}}
 unsigned next()const{return next_;} bool done()const{return done_;}
 bool accept(const unsigned char* p,size_t n){
  if(done_||!p||n!=6||p[0]!=0x41||p[1]!=next_)return false;
  unsigned page=next_/32;unsigned bits=(unsigned(p[2])<<24)|(unsigned(p[3])<<16)|(unsigned(p[4])<<8)|p[5];
  masks_[page]=bits;known_[page]=true;
  if(!(bits&1)||next_==0x40)done_=true;else next_+=32;return true;
 }
 bool supports(unsigned pid)const{
  if(!pid||pid>0x60)return false;unsigned page=(pid-1)/32,offset=(pid-1)%32;
  return known_[page]&&(masks_[page]&(1u<<(31-offset)));
 }
};
}
#endif
