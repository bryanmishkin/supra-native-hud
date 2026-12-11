#ifndef SUPRA_MINIMAL_HUD_HPP
#define SUPRA_MINIMAL_HUD_HPP
#include "tach_bitmap.hpp"
#include "minimal_preferences.hpp"
namespace supra {
// Optional presentation; the released/installed worker remains unchanged.
// Explicit activation and validated original input are required by the caller.
enum MinimalMode { FullDashboard=0, ShiftCueOnly=1, ShiftCueTach=2, SpeedOnly=3, SpeedAlert=4 };
struct MinimalOptions {
 unsigned mode,brightness,shiftColor,speedColor,alertColor,tachStyle;
 bool speedQualified,speedAlertEnabled;
 unsigned thresholdMph,hysteresisMph,flashHalfMs,flashPulses;
 MinimalOptions():mode(FullDashboard),brightness(100),shiftColor(7),speedColor(1),alertColor(4),tachStyle(4),speedQualified(false),speedAlertEnabled(false),thresholdMph(70),hysteresisMph(3),flashHalfMs(500),flashPulses(2){}
 bool alertValid()const{return thresholdMph>=20&&thresholdMph<=150&&hysteresisMph>=1&&hysteresisMph<=10&&hysteresisMph<thresholdMph&&flashHalfMs>=500&&flashHalfMs<=1000&&flashPulses>=1&&flashPulses<=3&&alertColor<13;}
 bool sameAlert(const MinimalOptions& o)const{return thresholdMph==o.thresholdMph&&hysteresisMph==o.hysteresisMph&&flashHalfMs==o.flashHalfMs&&flashPulses==o.flashPulses&&alertColor==o.alertColor;}
};
inline MinimalOptions minimalOptions(unsigned style,const MinimalPreferences& p){
 MinimalOptions m;if(style>=MinimalShift&&style<=MinimalSpeedFlash)m.mode=style-MinimalShift+1;
 if(style==MinimalBar){m.mode=ShiftCueTach;m.tachStyle=MinimalBar;}
 m.brightness=p.brightness;m.shiftColor=p.cueColor;m.speedColor=p.speedColor;m.alertColor=p.alertColor;m.thresholdMph=p.limitMph;m.flashHalfMs=p.halfMs;m.flashPulses=p.pulses;m.speedAlertEnabled=style==MinimalSpeedFlash;return m;
}
inline bool minimalSpeedFresh(const Sample& s,const MinimalOptions& o,uint64_t now){
 return o.speedQualified&&s.valid&&now>=s.at&&now-s.at<=metricFreshnessMs(MetricSpeed,s.factoryDiagnostics)&&s.value>=0&&s.value<=159;
}
// Own this state for a presentation session. Repeated draws never invent source
// timestamps. A late/invalid/changed session cancels the alert; no replay on resume.
class MinimalSpeedAlert {
 bool seen_,armed_,active_;uint64_t last_,onset_;MinimalOptions config_;
public:
 MinimalSpeedAlert():seen_(false),armed_(false),active_(false),last_(0),onset_(0){}
 bool update(const Sample& speed,const MinimalOptions& o,uint64_t now){
  if(o.mode!=SpeedAlert||!o.speedAlertEnabled||!o.alertValid()||!minimalSpeedFresh(speed,o,now)){
   seen_=armed_=active_=false;last_=now;config_=o;return false;
  }
  if(now<last_||now-last_>600||!o.sameAlert(config_))seen_=armed_=active_=false;
  last_=now;config_=o;
  if(!seen_){seen_=true;armed_=speed.value<o.thresholdMph;}
  if(speed.value<=o.thresholdMph-o.hysteresisMph){armed_=true;active_=false;}
  if(armed_&&speed.value>=o.thresholdMph){onset_=now;active_=true;armed_=false;}
  if(active_&&now-onset_>=uint64_t(o.flashHalfMs)*2*o.flashPulses)active_=false;
  return active_&&((now-onset_)/o.flashHalfMs)%2==0;
 }
};
// Requires SUPRA_MINIMAL_HUD + SUPRA_V24 build flags. speed is the existing
// decoder's MPH value; this API does no acquisition or receiver ownership work.
std::vector<unsigned char> minimalHudBitmap(const Frame&,const V2WideOptions&,const Sample& speed,const MinimalOptions&,MinimalSpeedAlert&);
}
#endif
