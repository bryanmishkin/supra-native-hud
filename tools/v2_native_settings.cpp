// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// ABI declarations/construction adapted from NBT-AAD rhmiapp/nbt_aad_app.cpp.
// Required Notice: Copyright (c) 2026 nanaisu - NBT-AAD
// https://github.com/Sq00ky/Supra-iDrive6-Android-Auto
// Separate prototype app. No firmware, V1, input interception or focus forcing.
#include "v2_shift_preference.hpp"
#include <new>
#include <stdint.h>
#include <stdlib.h>
namespace bmw {
class IDispatcher;class Bundle;
class Parcel {public:void readBool(bool&)const;};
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
 return supra::shiftPreferencePath();
#endif
}
bool focus(void* p,const bmw::Parcel& args){
 if(!active||p!=current)return false;
 bool value=false;args.readBool(value);focused=value;
 if(focused){bool saved=false;if(supra::readShiftPreference(preferencePath(),saved))flash=saved;((bmw::PluginApp*)p)->updateModel(34,flash);}return true;
}
bool toggle(void* p,const bmw::Parcel&){
 if(!active||!focused||p!=current)return false;
 bool next=!flash;if(!supra::writeShiftPreference(preferencePath(),next)){((bmw::PluginApp*)p)->updateModel(34,flash);return false;}
 flash=next;((bmw::PluginApp*)p)->updateModel(34,flash);return true;
}
bool init(bmw::PluginApp* app){
 focused=false;flash=false;supra::readShiftPreference(preferencePath(),flash);
 bmw::ActionDelegate a={app,toggle},f={app,focus};app->addHandler(24,a);app->addHandler(10,1,f);
 bool ok=app->onInit();active=ok;if(ok)app->updateModel(34,flash);return ok;
}
void finalize(bmw::PluginApp* app){focused=false;active=false;app->onFinalize();}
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
