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
int main(){
 char dir[]="/tmp/v21-menu-XXXXXX";assert(mkdtemp(dir));std::string root=dir;
 const char* env[]={"SUPRA_TEST_SETTINGS_PATH","SUPRA_TEST_DASHBOARD_PATH","SUPRA_TEST_SHIFT_RPM_PATH","SUPRA_TEST_SHIFT_ENABLED_PATH","SUPRA_TEST_STYLE_PATH","SUPRA_TEST_COLOR_PATH","SUPRA_TEST_DISPLAY_PATH"};
 const char* names[]={"shift","dashboard","rpm","enabled","style","color","display"};
 for(unsigned i=0;i<7;++i)setenv(env[i],(root+"/"+names[i]).c_str(),1);
 assert(supra::writeDashboardChoice((root+"/color").c_str(),0,5,5));
 baseTable[3]=(void*)&deleting;bmw::IDispatcher d;bmw::Bundle b;bmw::Parcel p;
 bmw::PluginApp* app=pluginAppInfo.create(d,"fixture",b,b);assert(app);void** vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));
 assert(color==5);assert(actions.size()==111);assert(focusActions.size()==14);
 assert(!actions[113].stub(app,p));parcelBool=true;assert(focusActions[12].stub(app,p));
 assert(actions[113].stub(app,p));assert(style==supra::Ramp&&bools[163]&&!bools[160]&&!bools[161]&&!bools[162]);
 assert(strings[150]=="Dashboard style: Ramp");
 unsigned selected=0;assert(supra::readDashboardChoice((root+"/style").c_str(),1,4,selected)&&selected==4);
 parcelBool=false;assert(focusActions[12].stub(app,p));assert(!actions[110].stub(app,p));
 assert(displayProfile.warningColors[0]==4&&displayProfile.warningColors[1]==7&&displayProfile.warningColors[2]==6);
 assert(!actions[6000].stub(app,p));
 for(unsigned band=0;band<3;++band){parcelBool=true;assert(focusActions[30+band].stub(app,p));
  for(unsigned other=0;other<3;++other)if(other!=band)assert(!actions[6000+13*other].stub(app,p));
  for(unsigned c=0;c<13;++c){assert(actions[6000+13*band+c].stub(app,p));supra::DisplayProfile saved;assert(supra::readDisplayProfile((root+"/display").c_str(),saved));assert(saved.warningColors[band]==c&&saved.color==5);
   for(unsigned i=0;i<5;++i)assert(saved.slots[i]==i);
   for(unsigned j=0;j<13;++j)assert(bools[1200+13*band+j]==(j==c));}
  parcelBool=false;assert(focusActions[30+band].stub(app,p));assert(!actions[6000+13*band].stub(app,p));
 }
 assert(!actions[2005].stub(app,p));
 for(unsigned slot=0;slot<5;++slot){parcelBool=true;assert(focusActions[20+slot].stub(app,p));
  for(unsigned m=0;m<10;++m){assert(actions[2000+10*slot+m].stub(app,p));supra::DisplayProfile saved;assert(supra::readDisplayProfile((root+"/display").c_str(),saved)&&saved.slots[slot]==m);
   for(unsigned j=0;j<10;++j)assert(bools[1000+10*slot+j]==(j==m));assert(strings[900+slot].find(supra::metricDefinition(m).name)!=std::string::npos);}
  parcelBool=false;assert(focusActions[20+slot].stub(app,p));assert(!actions[2000+slot*10].stub(app,p));
 }
 parcelBool=true;assert(focusActions[13].stub(app,p));for(unsigned c=0;c<supra::DisplayColors;++c){assert(actions[120+c].stub(app,p));assert(color==c);}
 unsigned legacy=0;assert(supra::readDashboardChoice((root+"/color").c_str(),0,5,legacy)&&legacy==5);
 char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string held=root+"/display"+suffix;int fd=open(held.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);close(fd);
 assert(actions[132].stub(app,p));assert(!actions[120].stub(app,p)&&color==12);assert(strings[151].find("Not saved")!=std::string::npos);
 assert(focusActions[30].stub(app,p));assert(actions[6012].stub(app,p));assert(!actions[6000].stub(app,p));assert(displayProfile.warningColors[0]==12);assert(strings[950].find("Not saved")!=std::string::npos);unlink(held.c_str());
 ((void(*)(bmw::PluginApp*))vt[23])(app);assert(!actions[2000].stub(app,p)&&!focusActions[20].stub(app,p)&&!actions[120].stub(app,p)&&!actions[6000].stub(app,p)&&!focusActions[30].stub(app,p));pluginAppInfo.destroy(app);
 actions.clear();focusActions.clear();app=pluginAppInfo.create(d,"fixture",b,b);vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));assert(color==12);for(unsigned i=0;i<5;++i)assert(displayProfile.slots[i]==9);
 for(unsigned i=0;i<3;++i)assert(displayProfile.warningColors[i]==12);
 assert(style==supra::Ramp&&bools[163]&&strings[150]=="Dashboard style: Ramp");
 // Production menu callbacks feed the production renderer via persisted bytes.
 supra::Frame frame;frame.visible=true;frame.rpm=4250;supra::V2WideOptions opt;opt.dashboardStyle=1;opt.nowMs=1000;opt.extra.samples[4].valid=true;opt.extra.samples[4].at=1000;opt.extra.samples[4].value=99;
 for(unsigned i=0;i<5;++i)opt.metricSlots[i]=displayProfile.slots[i];std::vector<unsigned char> before=supra::tachBitmapV2Wide(frame,opt);
 parcelBool=true;assert(focusActions[20].stub(app,p));assert(actions[2000].stub(app,p));supra::DisplayProfile updated;assert(supra::readDisplayProfile((root+"/display").c_str(),updated));for(unsigned i=0;i<5;++i)opt.metricSlots[i]=updated.slots[i];assert(supra::tachBitmapV2Wide(frame,opt)!=before);
 // Use the worker's actual preference reader: changes arrive on its100ms
 // refresh, survive reader recreation, and alter all three renderers.
 setenv("SUPRA_V24_DISPLAY_FILE",(root+"/display").c_str(),1);
 supra::V22FramePreferences prefs;prefs.refresh(1000);assert(prefs.display==updated);
 frame.rpm=7000;opt.shiftEnabled=false;
 for(unsigned layout=1;layout<=3;++layout){opt.dashboardStyle=layout;
  for(unsigned band=0;band<3;++band){uint64_t t=2000+layout*1000+band*200;prefs.refresh(t);
   for(unsigned j=0;j<3;++j)opt.warningColors[j]=prefs.display.warningColors[j];before=supra::tachBitmapV2Wide(frame,opt);
   assert(focusActions[30+band].stub(app,p));unsigned next=(prefs.display.warningColors[band]+1)%13;
   assert(actions[6000+13*band+next].stub(app,p));prefs.refresh(t+99);assert(prefs.display.warningColors[band]!=next);
   prefs.refresh(t+100);assert(prefs.display.warningColors[band]==next);for(unsigned j=0;j<3;++j)opt.warningColors[j]=prefs.display.warningColors[j];assert(supra::tachBitmapV2Wide(frame,opt)!=before);
   supra::V22FramePreferences restarted;restarted.refresh(t+101);assert(restarted.display==prefs.display);
  }
 }
 pluginAppInfo.destroy(app);for(unsigned i=0;i<7;++i)unlink((root+"/"+names[i]).c_str());assert(!rmdir(dir));puts("50 metric,13 base color,39 warning color selections; guards, atomic failures, restart persistence and100ms production preference-to-renderer bridge passed (host framework boundary)");
}
