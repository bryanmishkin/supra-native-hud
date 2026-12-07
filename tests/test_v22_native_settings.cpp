#define SUPRA_TEST
#define SUPRA_V22_SETTINGS
#include "../tools/v2_native_settings.cpp"
#include <cassert>
#include <map>
static std::map<unsigned,bmw::ActionDelegate> actions;
static bmw::ActionDelegate focusHandler,rpmHandler;
static std::string rpmText;
static bool parcelValue=false,model=false,dashboardValue=true;
static void* fakeVtable[43];
namespace bmw {
class IDispatcher{};class Bundle{};
void Parcel::readBool(bool& b)const{b=parcelValue;}
template<class T>BasicString<T>::BasicString(const T* p){data=(T*)p;}
template<class T>BasicString<T>::BasicString(const BasicString& p){data=p.data;}
template<class T>BasicString<T>::~BasicString(){}
PluginApp::PluginApp(IDispatcher&,BasicString<char>,unsigned,unsigned,RHMIInterfaceVersion,const Bundle&,const Bundle&){*(void***)this=fakeVtable+2;}
void PluginApp::addHandler(unsigned id,const ActionDelegate& a){actions[id]=a;}
void PluginApp::addHandler(unsigned id,unsigned kind,const ActionDelegate& a){assert((id==10||id==11)&&kind==1);if(id==10)focusHandler=a;else rpmHandler=a;}
void PluginApp::updateModel(unsigned id,bool value){assert(id==34||id==36||id==42);if(id==34)model=value;else if(id==36)dashboardValue=value;}
void PluginApp::updateModel(unsigned id,const BasicString<char>& value){assert(id==38);rpmText=*(const char* const*)&value;}
bool PluginApp::onInit(){return true;}void PluginApp::onFinalize(){}
}
static void deleting(void* p){::operator delete(p);}
int main(){
 char dir[]="/tmp/supra-native-settings-test-XXXXXX";assert(mkdtemp(dir));std::string path=std::string(dir)+"/shift-mode";
 setenv("SUPRA_TEST_SETTINGS_PATH",path.c_str(),1);std::string dashboardPath=std::string(dir)+"/dashboard-mode";setenv("SUPRA_TEST_DASHBOARD_PATH",dashboardPath.c_str(),1);
 std::string rpmPath=std::string(dir)+"/shift-rpm";setenv("SUPRA_TEST_SHIFT_RPM_PATH",rpmPath.c_str(),1);
 std::string enablePath=std::string(dir)+"/shift-enabled";setenv("SUPRA_TEST_SHIFT_ENABLED_PATH",enablePath.c_str(),1);
 fakeVtable[3]=(void*)&deleting;fakeVtable[42]=(void*)&deleting;bmw::IDispatcher dispatcher;bmw::Bundle params,config;bmw::Parcel p;
 bmw::PluginApp* app=pluginAppInfo.create(dispatcher,"fixture",params,config);assert(app);
 void** vt=*(void***)app;assert(vt[40]==fakeVtable[42]);assert(((bool(*)(bmw::PluginApp*))vt[22])(app));
 assert(!actions[24].stub(app,p));assert(access(path.c_str(),F_OK)!=0);
 parcelValue=true;focusHandler.stub(app,p);assert(actions[24].stub(app,p));assert(model);
 assert(lightEnabled);assert(actions[29].stub(app,p));assert(!lightEnabled&&supra::dashboardPreference(enablePath.c_str())==0);assert(actions[29].stub(app,p)&&lightEnabled);
 assert(dashboardValue);assert(actions[25].stub(app,p));assert(!dashboardValue&&supra::dashboardPreference(dashboardPath.c_str())==0);
 parcelValue=false;focusHandler.stub(app,p);assert(!actions[25].stub(app,p));parcelValue=true;focusHandler.stub(app,p);assert(!dashboardValue);assert(actions[25].stub(app,p));assert(dashboardValue&&supra::dashboardPreference(dashboardPath.c_str())==1);
 assert(rpmText=="Shift light: 6500 RPM");assert(!actions[27].stub(app,p));
 parcelValue=true;rpmHandler.stub(app,p);assert(actions[27].stub(app,p));unsigned saved=0;assert(supra::readShiftRpmPreference(rpmPath.c_str(),saved)&&saved==6400);assert(rpmText=="Shift light: 6400 RPM");
 assert(actions[28].stub(app,p));assert(rpmText=="Shift light: 6500 RPM");
 for(int i=0;i<5;++i)assert(actions[28].stub(app,p));assert(!actions[28].stub(app,p));assert(rpmText=="Shift light: 7000 RPM");
 for(int i=0;i<60;++i)assert(actions[27].stub(app,p));assert(!actions[27].stub(app,p));assert(rpmText=="Shift light: 1000 RPM");
 parcelValue=false;rpmHandler.stub(app,p);assert(!actions[28].stub(app,p));
 bool flash=false;assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 parcelValue=false;focusHandler.stub(app,p);assert(!actions[24].stub(app,p));assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 // A delayed callback after finalization cannot write.
 ((void(*)(bmw::PluginApp*))vt[23])(app);parcelValue=true;assert(!focusHandler.stub(app,p));assert(!actions[24].stub(app,p));
 assert(!rpmHandler.stub(app,p));assert(!actions[28].stub(app,p));pluginAppInfo.destroy(app);assert(!current);
 app=pluginAppInfo.create(dispatcher,"fixture",params,config);vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));assert(model);assert(rpmText=="Shift light: 1000 RPM");
 parcelValue=true;focusHandler.stub(app,p);assert(actions[24].stub(app,p));assert(!model);
 // Atomic replacement failure preserves the last accepted mode.
 std::string tmp=path+".new.";char pid[30];snprintf(pid,sizeof(pid),"%ld",(long)getpid());tmp+=pid;
 int fd=open(tmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);close(fd);
 assert(!actions[24].stub(app,p)&&!model);unlink(tmp.c_str());
 assert(!supra::readShiftPreference(0,flash));
 unlink(path.c_str());assert(!symlink("/dev/null",path.c_str()));assert(!supra::readShiftPreference(path.c_str(),flash));unlink(path.c_str());
 fd=open(path.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);assert(write(fd,"garbage",7)==7);close(fd);assert(!supra::readShiftPreference(path.c_str(),flash));
 pluginAppInfo.destroy(app);unlink(path.c_str());unlink(dashboardPath.c_str());unlink(rpmPath.c_str());unlink(enablePath.c_str());rmdir(dir);
}
