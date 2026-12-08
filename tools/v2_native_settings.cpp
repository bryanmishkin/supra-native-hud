// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// ABI declarations/construction adapted from NBT-AAD rhmiapp/nbt_aad_app.cpp.
// Required Notice: Copyright (c) 2026 nanaisu - NBT-AAD
// https://github.com/Sq00ky/Supra-iDrive6-Android-Auto
// Separate prototype app. No firmware, V1, input interception or focus forcing.
#include "v2_shift_preference.hpp"
#ifdef SUPRA_V22_SETTINGS
#include "dashboard_preference.hpp"
#include "shift_rpm_preference.hpp"
#include "appearance_preference.hpp"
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
bool styleFocused=false,colorFocused=false;
unsigned selectedStyle=supra::V2StyleBasic,selectedColor=supra::V2ColorCyan;
const char* stylePath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_DASHBOARD_STYLE_PATH");
#else
 return "/var/opt/supra-hud/v1/dashboard-style";
#endif
}
const char* colorPath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_TACH_COLOR_PATH");
#else
 return "/var/opt/supra-hud/v1/tach-color";
#endif
}
void styleLabel(bmw::PluginApp* p,bool failed=false){
 char text[96];snprintf(text,sizeof(text),failed?"Not saved. Still %s. Select to retry.":"Selected: %s",supra::dashboardStyleName(selectedStyle));
 p->updateModel(93,bmw::BasicString<char>(text));
}
void colorLabel(bmw::PluginApp* p,bool failed=false){
 char text[96];snprintf(text,sizeof(text),failed?"Not saved. Still %s. Select to retry.":"Selected: %s",supra::tachColorName(selectedColor));
 p->updateModel(94,bmw::BasicString<char>(text));
}
void appearanceModels(bmw::PluginApp* p){
 supra::readDashboardStylePreference(stylePath(),selectedStyle);
 supra::readTachColorPreference(colorPath(),selectedColor);
 styleLabel(p);colorLabel(p);
}
bool styleFocus(void* p,const bmw::Parcel& args){
 if(!active||p!=current)return false;
 bool value=false;args.readBool(value);styleFocused=value;
 if(value){focused=rpmFocused=colorFocused=false;supra::readDashboardStylePreference(stylePath(),selectedStyle);styleLabel((bmw::PluginApp*)p);}
 return true;
}
bool colorFocus(void* p,const bmw::Parcel& args){
 if(!active||p!=current)return false;
 bool value=false;args.readBool(value);colorFocused=value;
 if(value){focused=rpmFocused=styleFocused=false;supra::readTachColorPreference(colorPath(),selectedColor);colorLabel((bmw::PluginApp*)p);}
 return true;
}
bool chooseStyle(void* p,unsigned next){
 if(!active||!styleFocused||p!=current||!supra::validDashboardStyle(next))return false;
 unsigned saved=0;
 if(!(supra::readDashboardStylePreference(stylePath(),saved)&&saved==next)&&
    !supra::writeDashboardStylePreference(stylePath(),next)){styleLabel((bmw::PluginApp*)p,true);return false;}
 selectedStyle=next;styleLabel((bmw::PluginApp*)p);return true;
}
bool chooseColor(void* p,unsigned next){
 if(!active||!colorFocused||p!=current||!supra::validTachColor(next))return false;
 unsigned saved=0;
 if(!(supra::readTachColorPreference(colorPath(),saved)&&saved==next)&&
    !supra::writeTachColorPreference(colorPath(),next)){colorLabel((bmw::PluginApp*)p,true);return false;}
 selectedColor=next;colorLabel((bmw::PluginApp*)p);return true;
}
template<unsigned Value>bool styleAction(void* p,const bmw::Parcel&){return chooseStyle(p,Value);}
template<unsigned Value>bool colorAction(void* p,const bmw::Parcel&){return chooseColor(p,Value);}
const char* enablePath(){
#ifdef SUPRA_TEST
 return getenv("SUPRA_TEST_SHIFT_ENABLED_PATH");
#else
 return "/var/opt/supra-hud/v1/shift-light-enabled";
#endif
}
void enabledModel(bmw::PluginApp* p){lightEnabled=supra::dashboardPreference(enablePath())==1;p->updateModel(42,lightEnabled);}
bool toggleEnabled(void* p,const bmw::Parcel&){if(!active||!focused||p!=current)return false;bool ok=supra::writeDashboardPreference(enablePath(),!lightEnabled);enabledModel((bmw::PluginApp*)p);return ok;}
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
 if(v){focused=styleFocused=colorFocused=false;rpmModel((bmw::PluginApp*)p);}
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
 rpmFocused=styleFocused=colorFocused=false;dashboardModel((bmw::PluginApp*)p);enabledModel((bmw::PluginApp*)p);
#endif
 }return true;
}
bool toggle(void* p,const bmw::Parcel&){
 if(!active||!focused||p!=current)return false;
 bool next=!flash;if(!supra::writeShiftPreference(preferencePath(),next)){((bmw::PluginApp*)p)->updateModel(34,flash);return false;}
 flash=next;((bmw::PluginApp*)p)->updateModel(34,flash);return true;
}
bool init(bmw::PluginApp* app){
 focused=false;flash=false;supra::readShiftPreference(preferencePath(),flash);
 bmw::ActionDelegate a={app,toggle},f={app,focus};app->addHandler(24,a);app->addHandler(10,1,f);
#ifdef SUPRA_V22_SETTINGS
 rpmFocused=styleFocused=colorFocused=false;threshold=supra::ShiftRpmDefault;
 selectedStyle=supra::V2StyleBasic;selectedColor=supra::V2ColorCyan;
 bmw::ActionDelegate d={app,toggleDashboard},en={app,toggleEnabled},preview={app,previewRpm},save={app,saveRpm},rf={app,rpmFocus};app->addHandler(25,d);app->addHandler(29,en);app->addHandler(30,preview);app->addHandler(31,save);app->addHandler(11,1,rf);
 bmw::ActionDelegate sf={app,styleFocus},cf={app,colorFocus};app->addHandler(12,1,sf);app->addHandler(13,1,cf);
 const bmw::ActionDelegate styles[]={{app,styleAction<supra::V2StyleBasic>},{app,styleAction<supra::V2StyleOrbit>},{app,styleAction<supra::V2StyleConverge>}};
 const bmw::ActionDelegate colors[]={{app,colorAction<supra::V2ColorCyan>},{app,colorAction<supra::V2ColorWhite>},{app,colorAction<supra::V2ColorGreen>},{app,colorAction<supra::V2ColorAmber>},{app,colorAction<supra::V2ColorBlue>},{app,colorAction<supra::V2ColorPurple>}};
 for(unsigned i=0;i<3;++i)app->addHandler(82+i,styles[i]);
 for(unsigned i=0;i<6;++i)app->addHandler(85+i,colors[i]);
#endif
 bool ok=app->onInit();active=ok;if(ok){app->updateModel(34,flash);
#ifdef SUPRA_V22_SETTINGS
 dashboardModel(app);enabledModel(app);rpmModel(app);appearanceModels(app);
#endif
 }return ok;
}
void finalize(bmw::PluginApp* app){focused=false;active=false;
#ifdef SUPRA_V22_SETTINGS
rpmFocused=styleFocused=colorFocused=false;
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
