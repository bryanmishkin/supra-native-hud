// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// ABI declarations/construction adapted from NBT-AAD rhmiapp/nbt_aad_app.cpp.
// Required Notice: Copyright (c) 2026 nanaisu - NBT-AAD
// https://github.com/Sq00ky/Supra-iDrive6-Android-Auto
// Separate prototype app. No firmware, V1, input interception or focus forcing.
#include "v2_shift_preference.hpp"
#ifdef SUPRA_DUAL_DISPLAY_SETTINGS
#include "cluster_dashboard_preference.hpp"
#endif
#ifdef SUPRA_V22_SETTINGS
#include "dashboard_preference.hpp"
#include "shift_rpm_preference.hpp"
#ifdef SUPRA_V23_SETTINGS
#include "dashboard_style_preference.hpp"
#ifdef SUPRA_V24_SETTINGS
#include "display_profile.hpp"
#ifdef SUPRA_MINIMAL_SETTINGS
#include "minimal_preferences.hpp"
#endif
#endif
#endif
#endif
#include <new>
#include <stdint.h>
#include <stdlib.h>
namespace bmw {
class IDispatcher;class Bundle;
class Parcel {public:void readBool(bool&)const;
#ifdef SUPRA_V22_SETTINGS
 void readInt32(int&)const;
#endif
};
template<class T>class BasicString {T* data;public:BasicString(const T*);BasicString(const BasicString&);~BasicString();};
enum RHMIInterfaceVersion{RHMI_INTERFACE_VERSION_1=1};
template<class R,class A1,class A2,class A3,class A4>struct Delegate{void* object;R(*stub)(void*,A1);};
typedef Delegate<bool,const Parcel&,void,void,void> ActionDelegate;
class PluginApp {
public:
 unsigned char storage[0x200];
 PluginApp(IDispatcher&,BasicString<char>,unsigned,unsigned,RHMIInterfaceVersion,const Bundle&,const Bundle&);
 void addHandler(unsigned,const ActionDelegate&);
 void addHandler(unsigned,unsigned,const ActionDelegate&);
 void updateModel(unsigned,bool);
#ifdef SUPRA_V22_SETTINGS
 void updateModel(unsigned,const BasicString<char>&);
 void updateModel(unsigned,int);
#endif
 bool onInit();void onFinalize();
};
}
namespace {
bmw::PluginApp* current=0;void* table[43]; // Captured PluginApp vtable is172 bytes:2 ABI words +41 slots.
bool focused=false,flash=false,active=false;
#ifdef SUPRA_MINIMAL_SETTINGS
bool shiftFocused=false;
bool shiftPageFocused(){return shiftFocused;}
#else
bool shiftPageFocused(){return focused;}
#endif
const char* preferencePath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_SETTINGS_PATH");
#else
#ifdef SUPRA_V22_SETTINGS
 return "/var/opt/supra-hud/v1/shift-mode";
#else
 return supra::shiftPreferencePath();
#endif
#endif
}
#ifdef SUPRA_V22_SETTINGS
bool dashboard=true,rpmFocused=false,lightEnabled=true;unsigned threshold=supra::ShiftRpmDefault,rpmPreview=supra::ShiftRpmDefault;
const char* enablePath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_SHIFT_ENABLED_PATH");
#else
 return "/var/opt/supra-hud/v1/shift-light-enabled";
#endif
}
void enabledModel(bmw::PluginApp* p){lightEnabled=supra::dashboardPreference(enablePath())==1;p->updateModel(42,lightEnabled);}
bool toggleEnabled(void* p,const bmw::Parcel&){if(!active||!shiftPageFocused()||p!=current)return false;bool ok=supra::writeDashboardPreference(enablePath(),!lightEnabled);enabledModel((bmw::PluginApp*)p);return ok;}
const char* rpmPath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_SHIFT_RPM_PATH");
#else
 return "/var/opt/supra-hud/v1/shift-rpm";
#endif
}
// The native slider reports positions 0..60 (1000..7000 RPM). Each turn
// applies and atomically saves the setting. Press ends editing; Back returns.
// Echoing each change into the slider model is unnecessary: the native control
// already owns its edit position. Only initialization/page entry seeds it.
void rpmLabel(bmw::PluginApp* p){
 char text[48];snprintf(text,sizeof(text),"%u RPM",threshold);
 p->updateModel(38,bmw::BasicString<char>(text));
}
void rpmModel(bmw::PluginApp* p){
 supra::readShiftRpmPreference(rpmPath(),threshold);rpmPreview=threshold;rpmLabel(p);
 p->updateModel(44,(int)((threshold-supra::ShiftRpmMin)/supra::ShiftRpmStep));
}
bool rpmFocus(void* p,const bmw::Parcel& args){
 if(!active||p!=current)return false;
 bool v=false;args.readBool(v);rpmFocused=v;
 if(v)rpmModel((bmw::PluginApp*)p);
 return true;
}
bool rpmFromAction(const bmw::Parcel& args,unsigned& rpm){
 int position=-1;args.readInt32(position);
 if(position<0||position>(supra::ShiftRpmMax-supra::ShiftRpmMin)/supra::ShiftRpmStep)return false;
 rpm=supra::ShiftRpmMin+(unsigned)position*supra::ShiftRpmStep;return supra::validShiftRpm(rpm);
}
bool setRpm(void* p,const bmw::Parcel& args){
 if(!active||!rpmFocused||p!=current)return false;
 unsigned next;if(!rpmFromAction(args,next))return false;
 unsigned saved=0;
 // Confirming an already saved turn must not rewrite the preference.
 if(!(supra::readShiftRpmPreference(rpmPath(),saved)&&saved==next) &&
    !supra::writeShiftRpmPreference(rpmPath(),next)){
  char text[80];snprintf(text,sizeof(text),"Not saved. Still %u RPM. Press to retry.",threshold);
  ((bmw::PluginApp*)p)->updateModel(38,bmw::BasicString<char>(text));return false;
 }
 threshold=next;rpmPreview=next;rpmLabel((bmw::PluginApp*)p);return true;
}
bool previewRpm(void* p,const bmw::Parcel& args){return setRpm(p,args);}
bool saveRpm(void* p,const bmw::Parcel& args){return setRpm(p,args);}

const char* dashboardPath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_DASHBOARD_PATH");
#else
 return "/var/opt/supra-hud/v1/dashboard-mode";
#endif
}
#ifdef SUPRA_V23_SETTINGS
bool styleFocused=false,colorFocused=false;unsigned style=supra::Wave,color=supra::Cyan;
const char* choicePath(bool isStyle){
#ifdef SUPRA_TEST
 return getenv(isStyle?"SUPRA_TEST_STYLE_PATH":"SUPRA_TEST_COLOR_PATH");
#else
 return isStyle?"/var/opt/supra-hud/v1/dashboard-style":"/var/opt/supra-hud/v1/tach-color";
#endif
}
const char* styleNames[]={"Wave","Converge","Orbit","Ramp","Shift cue","Shift cue + Ramp","Speed only (MPH)","Speed alert (MPH)","Horizontal bar + gear"};
#ifdef SUPRA_V24_SETTINGS
#ifdef SUPRA_MINIMAL_SETTINGS
const unsigned lastStyle=supra::MinimalBar;
#else
const unsigned lastStyle=supra::Ramp;
#endif
#else
const unsigned lastStyle=supra::Orbit;
#endif
#ifdef SUPRA_V24_SETTINGS
supra::DisplayProfile displayProfile;
const char* profilePath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_DISPLAY_PATH");
#else
 return "/var/opt/supra-hud/v1/display-profile-v21";
#endif
}
void readProfile(){struct stat s;if(profilePath()&&lstat(profilePath(),&s)&&errno==ENOENT)supra::readDashboardChoice(choicePath(false),0,5,displayProfile.color);supra::readDisplayProfile(profilePath(),displayProfile);color=displayProfile.color;}
void fieldModels(bmw::PluginApp* p);
void warningModels(bmw::PluginApp* p);
#ifdef SUPRA_MINIMAL_SETTINGS
void minimalModels(bmw::PluginApp* p);
#endif
#else
const char* colorNames[]={"Cyan","White","Blue","Green","Amber","Violet"};
#endif
void choiceModels(bmw::PluginApp* p){
 supra::readDashboardChoice(choicePath(true),supra::Wave,lastStyle,style);
 supra::readDashboardChoice(choicePath(false),supra::Cyan,supra::Violet,color);
 char label[64];snprintf(label,sizeof(label),
#ifdef SUPRA_MINIMAL_SETTINGS
 "View: %s",
#else
 "Dashboard style: %s",
#endif
 styleNames[style-1]);p->updateModel(150,bmw::BasicString<char>(label));
#ifdef SUPRA_V24_SETTINGS
 readProfile();fieldModels(p);warningModels(p);
#ifdef SUPRA_MINIMAL_SETTINGS
 minimalModels(p);
#endif
snprintf(label,sizeof(label),"Tach color: %s",supra::displayColorName(color));
#else
 snprintf(label,sizeof(label),"Tach color: %s",colorNames[color]);
#endif
 p->updateModel(151,bmw::BasicString<char>(label));
 for(unsigned i=0;i<lastStyle;++i)p->updateModel(160+i,style==i+1);
#ifdef SUPRA_V24_SETTINGS
 for(unsigned i=0;i<supra::DisplayColors;++i)p->updateModel(170+i,color==i);
#else
 for(unsigned i=0;i<6;++i)p->updateModel(170+i,color==i);
#endif
}
bool choiceFocus(void* p,const bmw::Parcel& args,bool isStyle){
 if(!active||p!=current)return false;bool v=false;args.readBool(v);
 if(isStyle)styleFocused=v;else colorFocused=v;
 if(v)choiceModels((bmw::PluginApp*)p);return true;
}
bool styleFocus(void* p,const bmw::Parcel& a){return choiceFocus(p,a,true);}
bool colorFocus(void* p,const bmw::Parcel& a){return choiceFocus(p,a,false);}
template<unsigned Value,bool IsStyle>bool choose(void* p,const bmw::Parcel&){
 if(!active||p!=current||!(IsStyle?styleFocused:colorFocused))return false;
#ifdef SUPRA_V24_SETTINGS
 bool ok;
 if(IsStyle)ok=supra::writeDashboardChoice(choicePath(true),1,lastStyle,Value);
 else{readProfile();supra::DisplayProfile next=displayProfile;next.color=Value;ok=supra::writeDisplayProfile(profilePath(),next);}
#else
 bool ok=supra::writeDashboardChoice(choicePath(IsStyle),IsStyle?1:0,IsStyle?3:5,Value);
#endif
 choiceModels((bmw::PluginApp*)p);
 if(!ok)((bmw::PluginApp*)p)->updateModel(IsStyle?150:151,bmw::BasicString<char>("Not saved. Select again to retry."));
 return ok;
}
#ifdef SUPRA_V24_SETTINGS
#include "v24_settings_fields.inc"
#include "v24_settings_warnings.inc"
#ifdef SUPRA_MINIMAL_SETTINGS
#include "minimal_settings.inc"
#endif
#ifdef SUPRA_DUAL_DISPLAY_SETTINGS
#include "cluster_settings.inc"
#endif
#endif
void initChoices(bmw::PluginApp* app){
 styleFocused=colorFocused=false;style=supra::Wave;color=supra::Cyan;
 bmw::ActionDelegate sf={app,styleFocus},cf={app,colorFocus};app->addHandler(12,1,sf);app->addHandler(13,1,cf);
 bmw::ActionDelegate selections[]={
  {app,choose<1,true>},{app,choose<2,true>},{app,choose<3,true>},
  {app,choose<0,false>},{app,choose<1,false>},{app,choose<2,false>},
  {app,choose<3,false>},{app,choose<4,false>},{app,choose<5,false>}};
 for(unsigned i=0;i<9;++i)app->addHandler(i<3?110+i:117+i,selections[i]);
#ifdef SUPRA_V24_SETTINGS
 bmw::ActionDelegate ramp={app,choose<4,true>};app->addHandler(113,ramp);
 displayProfile=supra::DisplayProfile();initFields(app);initWarnings(app);
#ifdef SUPRA_MINIMAL_SETTINGS
 bmw::ActionDelegate minimalStyles[]={{app,choose<5,true>},{app,choose<6,true>},{app,choose<7,true>},{app,choose<8,true>},{app,choose<9,true>}};
 for(unsigned i=0;i<5;++i)app->addHandler(114+i,minimalStyles[i]);initMinimal(app);
#ifdef SUPRA_DUAL_DISPLAY_SETTINGS
 initCluster(app);
#endif
#endif
 bmw::ActionDelegate extraColors[]={{app,choose<6,false>},{app,choose<7,false>},{app,choose<8,false>},{app,choose<9,false>},{app,choose<10,false>},{app,choose<11,false>},{app,choose<12,false>}};
 for(unsigned i=0;i<7;++i)app->addHandler(126+i,extraColors[i]);
#endif
}
#endif
void dashboardModel(bmw::PluginApp* p){dashboard=supra::dashboardPreference(dashboardPath())==1;p->updateModel(36,dashboard);}
bool toggleDashboard(void* p,const bmw::Parcel&){
 if(!active||!focused||p!=current)return false;
 bool next=!dashboard;if(!supra::writeDashboardPreference(dashboardPath(),next)){dashboardModel((bmw::PluginApp*)p);return false;}
 dashboard=next;((bmw::PluginApp*)p)->updateModel(36,dashboard);return true;
}
#endif
bool focus(void* p,const bmw::Parcel& args){
 if(!active||p!=current)return false;
 bool value=false;args.readBool(value);focused=value;
 if(focused){bool saved=false;if(supra::readShiftPreference(preferencePath(),saved))flash=saved;((bmw::PluginApp*)p)->updateModel(34,flash);
#ifdef SUPRA_V22_SETTINGS
 dashboardModel((bmw::PluginApp*)p);enabledModel((bmw::PluginApp*)p);
#ifdef SUPRA_V23_SETTINGS
 choiceModels((bmw::PluginApp*)p);
#endif
#endif
 }return true;
}
bool toggle(void* p,const bmw::Parcel&){
 if(!active||!shiftPageFocused()||p!=current)return false;
 bool next=!flash;if(!supra::writeShiftPreference(preferencePath(),next)){((bmw::PluginApp*)p)->updateModel(34,flash);return false;}
 flash=next;((bmw::PluginApp*)p)->updateModel(34,flash);return true;
}
bool init(bmw::PluginApp* app){
 focused=false;flash=false;supra::readShiftPreference(preferencePath(),flash);
 bmw::ActionDelegate a={app,toggle},f={app,focus};app->addHandler(24,a);app->addHandler(10,1,f);
#ifdef SUPRA_V22_SETTINGS
 rpmFocused=false;threshold=supra::ShiftRpmDefault;
 bmw::ActionDelegate d={app,toggleDashboard},en={app,toggleEnabled},preview={app,previewRpm},save={app,saveRpm},rf={app,rpmFocus};app->addHandler(25,d);app->addHandler(29,en);app->addHandler(30,preview);app->addHandler(31,save);app->addHandler(11,1,rf);
#endif
 #ifdef SUPRA_V23_SETTINGS
 initChoices(app);
#endif
 bool ok=app->onInit();active=ok;if(ok){app->updateModel(34,flash);
#ifdef SUPRA_V22_SETTINGS
 dashboardModel(app);enabledModel(app);rpmModel(app);
#ifdef SUPRA_V23_SETTINGS
 choiceModels(app);
#endif
#endif
 }return ok;
}
void finalize(bmw::PluginApp* app){focused=false;active=false;
#ifdef SUPRA_V22_SETTINGS
rpmFocused=false;
#ifdef SUPRA_V23_SETTINGS
styleFocused=colorFocused=false;
#endif
#endif
app->onFinalize();}
bmw::PluginApp* create(bmw::IDispatcher& d,const char* name,const bmw::Bundle& params,const bmw::Bundle& config){
 if(current)return 0;
 // Framework creates only this separate app object; receiver code is untouched.
 void* mem=::operator new(0x200);memset(mem,0,0x200);
 current=new(mem)bmw::PluginApp(d,bmw::BasicString<char>(name?name:"SupraV2Settings"),1,0,bmw::RHMI_INTERFACE_VERSION_1,params,config);
 void** base=*(void***)current;memcpy(table,base-2,sizeof(table));table[24]=(void*)&init;table[25]=(void*)&finalize;*(void***)current=table+2;
 return current;
}
void destroy(void* app){if(!app)return;focused=false;active=false;void** vt=*(void***)app;((void(*)(void*))vt[1])(app);if(app==current)current=0;}
}
extern "C" {
struct Info{uint16_t major,minor;const char* name;const char* vendor;uint32_t rhmi;bmw::PluginApp*(*create)(bmw::IDispatcher&,const char*,const bmw::Bundle&,const bmw::Bundle&);void(*destroy)(void*);};
__attribute__((visibility("default"))) Info pluginAppInfo={1,0,"Performance HUD","Supra HUD",1,create,destroy};
}
