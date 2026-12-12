#define SUPRA_DUAL_DISPLAY_SETTINGS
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
#include <fstream>
#include <iterator>
int main(){
 char dir[]="/tmp/dual-menu-XXXXXX";assert(mkdtemp(dir));std::string root=dir;
 const char* env[]={"SUPRA_TEST_SETTINGS_PATH","SUPRA_TEST_DASHBOARD_PATH","SUPRA_TEST_SHIFT_RPM_PATH","SUPRA_TEST_SHIFT_ENABLED_PATH","SUPRA_TEST_STYLE_PATH","SUPRA_TEST_COLOR_PATH","SUPRA_TEST_DISPLAY_PATH","SUPRA_MINIMAL_FILE","SUPRA_TEST_CLUSTER_PATH"};
 const char* names[]={"shift","dashboard","rpm","enabled","style","color","display","minimal","cluster"};
 for(unsigned i=0;i<9;++i)setenv(env[i],(root+"/"+names[i]).c_str(),1);
 for(unsigned i=0;i<6;++i){FILE*f=fopen((root+"/"+names[i]).c_str(),"wb");assert(f);fputs(i==2?"6700\n":"1\n",f);fclose(f);}
 supra::DisplayProfile hud;hud.color=12;hud.slots[0]=supra::MetricSpeed;assert(supra::writeDisplayProfile((root+"/display").c_str(),hud));supra::MinimalPreferences minimal;minimal.brightness=75;assert(supra::writeMinimalPreferences((root+"/minimal").c_str(),minimal));
 std::vector<std::string> before;for(unsigned i=0;i<8;++i){std::ifstream f((root+"/"+names[i]).c_str());before.push_back(std::string(std::istreambuf_iterator<char>(f),std::istreambuf_iterator<char>()));}
 baseTable[3]=(void*)&deleting;bmw::IDispatcher d;bmw::Bundle b;bmw::Parcel p;
 bmw::PluginApp* app=pluginAppInfo.create(d,"fixture",b,b);void** vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));
 assert(!actions[30001].stub(app,p));parcelBool=true;assert(focusActions[58].stub(app,p));assert(bools[20000]);assert(actions[30001].stub(app,p));
 assert(!actions.count(30002)); // unsupported Factory Only is not a misleading actionable option
 supra::ClusterDashboard saved;assert(supra::readClusterDashboard((root+"/cluster").c_str(),saved)&&saved.mode==1);
 parcelBool=false;assert(focusActions[58].stub(app,p));assert(!actions[30000].stub(app,p));
 for(unsigned page=1;page<6;++page){parcelBool=true;assert(focusActions[58+page].stub(app,p));
  for(unsigned v=0;v<(page==1?3:10);++v){unsigned action=page==1?30010+v:30200+(page-2)*10+v;assert(!actions[action].stub(0,p));assert(actions[action].stub(app,p));assert(supra::readClusterDashboard((root+"/cluster").c_str(),saved));assert(page==1?saved.layout==v:saved.slots[page-2]==v);}
  parcelBool=false;assert(focusActions[58+page].stub(app,p));unsigned action=page==1?30010:30200+(page-2)*10;assert(!actions[action].stub(app,p));
 }
 const std::string encoded=supra::encodeClusterDashboard(saved);
 ((void(*)(bmw::PluginApp*))vt[23])(app);assert(!actions[30000].stub(app,p));pluginAppInfo.destroy(app);actions.clear();focusActions.clear();
 app=pluginAppInfo.create(d,"fixture",b,b);vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));parcelBool=true;assert(focusActions[58].stub(app,p));assert(supra::encodeClusterDashboard(clusterPrefs)==encoded);
 for(unsigned i=0;i<8;++i){std::ifstream f((root+"/"+names[i]).c_str());assert(std::string(std::istreambuf_iterator<char>(f),std::istreambuf_iterator<char>())==before[i]);}
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string held=root+"/cluster"+suffix;int fd=open(held.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);close(fd);assert(!actions[30000].stub(app,p));assert(strings[20003].find("Not saved")!=std::string::npos);unlink(held.c_str());
 FILE*f=fopen((root+"/cluster").c_str(),"wb");fputs("invalid",f);fclose(f);assert(!actions[30000].stub(app,p));
 pluginAppInfo.destroy(app);for(unsigned i=0;i<9;++i)unlink((root+"/"+names[i]).c_str());assert(!rmdir(dir));puts("PASS: cluster mode/layout/40 metric selections, native callback focus ownership, persisted reconstruction, failed atomic save, malformed refusal, all eight HUD settings unchanged. Host framework fixture; not QNX menu execution.");
}
