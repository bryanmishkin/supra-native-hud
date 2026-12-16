#ifndef SUPRA_V22_FRAME_PREFERENCES_HPP
#define SUPRA_V22_FRAME_PREFERENCES_HPP
#include "shift_rpm_preference.hpp"
#include <stdint.h>
#ifdef SUPRA_V23
#include "dashboard_style_preference.hpp"
#endif
#include <cstdlib>
#ifdef SUPRA_V24
#include "display_profile.hpp"
#endif
#ifdef SUPRA_MINIMAL_HUD
#include "minimal_preferences.hpp"
#endif
namespace supra {
// Extra source/flash wakes must not multiply preference filesystem reads.
// Re-read bytes, including in-place changes, at least once per100ms of drawing.
class V22FramePreferences {
 ShiftRpmPreference threshold_; uint64_t readAt_; bool initialized_;
public:
 unsigned rpm; bool enabled,flash;
#ifdef SUPRA_V23
 unsigned style,color;
#endif
#ifdef SUPRA_V24
 DisplayProfile display;
#ifdef SUPRA_MINIMAL_HUD
 MinimalPreferences minimal;
#endif
#endif
 V22FramePreferences():readAt_(0),initialized_(false),rpm(6500),enabled(true),flash(false)
#ifdef SUPRA_V23
 ,style(Wave),color(Cyan)
#endif
#ifdef SUPRA_V24
 ,initializedProfile_(false)
#endif
 {}
 void refresh(uint64_t t) {
  if(initialized_&&t>=readAt_&&t-readAt_<100)return;
  readAt_=t;initialized_=true;
#ifdef SUPRA_V23
#ifdef SUPRA_V24
#ifdef SUPRA_MINIMAL_HUD
  readDashboardChoice(getenv("SUPRA_V23_STYLE_FILE"),Wave,MinimalBar,style);
  readMinimalPreferences(minimalPreferencePath(),minimal);
#else
  readDashboardChoice(getenv("SUPRA_V23_STYLE_FILE"),Wave,Ramp,style);
#endif
#else
  readDashboardChoice(getenv("SUPRA_V23_STYLE_FILE"),Wave,Orbit,style);
#endif
  readDashboardChoice(getenv("SUPRA_V23_COLOR_FILE"),Cyan,Violet,color);
#ifdef SUPRA_V24
  DisplayProfile latest=display;latest.color=color;
  if(readDisplayProfile(displayProfilePath(),latest))display=latest;
  else if(!initializedProfile_){display.color=color;}
  color=display.color;initializedProfile_=true;
#endif
#endif
  rpm=threshold_.refresh(getenv("SUPRA_V22_SHIFT_RPM_FILE"));
  const char* enable=getenv("SUPRA_V22_SHIFT_ENABLED_FILE");
  enabled=!enable||dashboardPreference(enable)==1;
  const char* mode=getenv("SUPRA_V2_SHIFT_MODE");flash=mode&&!strcmp(mode,"flash");
  bool selected=false;if(readShiftPreference(getenv("SUPRA_V2_SHIFT_MODE_FILE"),selected))flash=selected;
 }
#ifdef SUPRA_V24
 // Ramp has one dedicated gear value. Do not rewrite the user's five saved
 // fields or poll their hidden optional readings while this layout is shown.
 DisplayProfile acquisitionProfile() const {
  DisplayProfile result=display;
  if(style==Ramp)for(unsigned i=0;i<5;++i)result.slots[i]=MetricGear;
#ifdef SUPRA_MINIMAL_HUD
  if(style==MinimalShift)for(unsigned i=0;i<5;++i)result.slots[i]=MetricRpm;
  if(style==MinimalRamp||style==MinimalBar)for(unsigned i=0;i<5;++i)result.slots[i]=MetricGear;
  if(style==MinimalSpeed||style==MinimalSpeedFlash)for(unsigned i=0;i<5;++i)result.slots[i]=MetricSpeed;
#endif
  return result;
 }
// Reused from factory-feed alignment: hidden saved fields do not create demand.
 bool needsFactorySport() const {
  const DisplayProfile selected=acquisitionProfile();
  for(unsigned i=0;i<5;++i)if(selected.slots[i]==MetricPower||selected.slots[i]==MetricTorque)return true;
  return false;
 }
private: bool initializedProfile_;
#endif
};
}
#endif
