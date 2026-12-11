#define SUPRA_MINIMAL_SETTINGS
#define SUPRA_TEST
#define SUPRA_V22_SETTINGS
#define SUPRA_V23_SETTINGS
#define SUPRA_V24_SETTINGS
#include "../tools/v2_native_settings.cpp"
#include "tach_bitmap.hpp"
#include "v22_frame_preferences.hpp"
#include <cassert>
#include <map>
static std::map<unsigned,bmw::ActionDelegate> actions,focusActions;
static std::map<unsigned,bool> bools;
static std::map<unsigned,std::string> strings;
static bool parcelBool;static int parcelInt;
static void* baseTable[43];
namespace bmw {
class IDispatcher{};class Bundle{};
void Parcel::readBool(bool& b)const{b=parcelBool;}void Parcel::readInt32(int& n)const{n=parcelInt;}
template<class T>BasicString<T>::BasicString(const T* p){data=(T*)p;}
template<class T>BasicString<T>::BasicString(const BasicString& p){data=p.data;}
template<class T>BasicString<T>::~BasicString(){}
PluginApp::PluginApp(IDispatcher&,BasicString<char>,unsigned,unsigned,RHMIInterfaceVersion,const Bundle&,const Bundle&){*(void***)this=baseTable+2;}
void PluginApp::addHandler(unsigned i,const ActionDelegate& a){assert(!actions.count(i));actions[i]=a;}
void PluginApp::addHandler(unsigned i,unsigned kind,const ActionDelegate& a){assert(kind==1&&!focusActions.count(i));focusActions[i]=a;}
void PluginApp::updateModel(unsigned i,bool v){bools[i]=v;}void PluginApp::updateModel(unsigned,int){}
void PluginApp::updateModel(unsigned i,const BasicString<char>& s){strings[i]=*(const char* const*)&s;}
bool PluginApp::onInit(){return true;}void PluginApp::onFinalize(){}
}
static void deleting(void* p){::operator delete(p);}
#include "minimal_hud.hpp"
int main(){
 char dir[]="/tmp/minimal-menu-XXXXXX";assert(mkdtemp(dir));std::string root=dir;
 const char* env[]={"SUPRA_TEST_SETTINGS_PATH","SUPRA_TEST_DASHBOARD_PATH","SUPRA_TEST_SHIFT_RPM_PATH","SUPRA_TEST_SHIFT_ENABLED_PATH","SUPRA_TEST_STYLE_PATH","SUPRA_TEST_COLOR_PATH","SUPRA_TEST_DISPLAY_PATH","SUPRA_MINIMAL_FILE"};
 const char* names[]={"shift","dashboard","rpm","enabled","style","color","display","minimal"};
 for(unsigned i=0;i<8;++i)setenv(env[i],(root+"/"+names[i]).c_str(),1);
 setenv("SUPRA_V23_STYLE_FILE",(root+"/style").c_str(),1);setenv("SUPRA_V24_DISPLAY_FILE",(root+"/display").c_str(),1);
 supra::DisplayProfile saved;saved.color=12;for(unsigned i=0;i<5;++i)saved.slots[i]=i+5;assert(supra::writeDisplayProfile((root+"/display").c_str(),saved));
 baseTable[3]=(void*)&deleting;bmw::IDispatcher d;bmw::Bundle b;bmw::Parcel p;
 bmw::PluginApp* app=pluginAppInfo.create(d,"fixture",b,b);void** vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));
 assert(!actions[114].stub(app,p));parcelBool=true;assert(focusActions[12].stub(app,p));
 for(unsigned v=1;v<=9;++v){assert(actions[109+v].stub(app,p));assert(style==v);supra::V22FramePreferences f;f.refresh(1000);assert(f.style==v&&f.display==saved);
  for(unsigned i=0;i<5;++i)assert(f.acquisitionProfile().slots[i]==(v==4||v==6||v==9?supra::MetricGear:v==5?supra::MetricRpm:v>=7?supra::MetricSpeed:saved.slots[i]));}
 parcelBool=false;assert(focusActions[12].stub(app,p));assert(!actions[110].stub(app,p));
 for(unsigned page=51;page<58;++page){parcelBool=true;assert(focusActions.count(page)&&focusActions[page].stub(app,p));assert(style==9);parcelBool=false;assert(focusActions[page].stub(app,p));}
 // Root owns dashboard visibility; the separate Shift light page alone owns
 // enable/flash. Neither an unfocused page nor another app may write them.
 parcelBool=true;assert(focusActions[10].stub(app,p));assert(actions[25].stub(app,p));
 assert(!actions[24].stub(app,p)&&!actions[29].stub(app,p));
 parcelBool=false;assert(focusActions[10].stub(app,p));parcelBool=true;assert(focusActions[50].stub(app,p));
 assert(!actions[25].stub(app,p));assert(actions[24].stub(app,p)&&actions[29].stub(app,p));
 assert(!actions[24].stub(0,p)&&!actions[29].stub(0,p));
 parcelBool=false;assert(focusActions[50].stub(app,p));assert(!actions[24].stub(app,p)&&!actions[29].stub(app,p));
 for(unsigned kind=0;kind<7;++kind){
  unsigned id=9000+100*kind+((kind==0||kind==4)?98:0);assert(!actions[id].stub(app,p));
  parcelBool=true;assert(focusActions[41+kind].stub(app,p));
  unsigned count=kind==0?16:kind==4?131:kind==5?2:kind==6?3:13;
  for(unsigned value=0;value<count;++value){parcelInt=value;assert(actions[(kind==0||kind==4)?id:9000+100*kind+value].stub(app,p));supra::MinimalPreferences read;assert(supra::readMinimalPreferences((root+"/minimal").c_str(),read)&&read.valid());}
  if(kind==0||kind==4){parcelInt=-1;assert(!actions[id].stub(app,p));parcelInt=count;assert(!actions[id].stub(app,p));}
  parcelBool=false;assert(focusActions[41+kind].stub(app,p));assert(!actions[id].stub(app,p));
 }
 supra::MinimalPreferences currentPrefs;assert(supra::readMinimalPreferences((root+"/minimal").c_str(),currentPrefs));
 assert(currentPrefs.brightness==100&&currentPrefs.limitMph==150&&currentPrefs.halfMs==1000&&currentPrefs.pulses==3&&currentPrefs.cueColor==12&&currentPrefs.speedColor==12&&currentPrefs.alertColor==12);
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string held=root+"/minimal"+suffix;int fd=open(held.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);close(fd);
 parcelBool=true;assert(focusActions[42].stub(app,p));assert(!actions[9100].stub(app,p));assert(strings[10001].find("Not saved")!=std::string::npos);unlink(held.c_str());
 ((void(*)(bmw::PluginApp*))vt[23])(app);assert(!actions[9100].stub(app,p));pluginAppInfo.destroy(app);actions.clear();focusActions.clear();app=pluginAppInfo.create(d,"fixture",b,b);vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));assert(style==9&&supra::encodeMinimalPreferences(minimalPrefs)==supra::encodeMinimalPreferences(currentPrefs));
 supra::V22FramePreferences restarted;restarted.refresh(2000);assert(restarted.style==9&&supra::encodeMinimalPreferences(restarted.minimal)==supra::encodeMinimalPreferences(currentPrefs)&&restarted.display==saved);
 parcelBool=true;assert(focusActions[12].stub(app,p));assert(actions[110].stub(app,p));restarted.refresh(2100);assert(restarted.style==1&&restarted.acquisitionProfile()==saved);
 pluginAppInfo.destroy(app);for(unsigned i=0;i<8;++i)unlink((root+"/"+names[i]).c_str());assert(!rmdir(dir));puts("Minimal native callback fixture passed: nine layouts, seven settings, bounds, focus, failed atomic save, recreation, worker reader and preserved hidden metrics. Host framework boundary.");
}
