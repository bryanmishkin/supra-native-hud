#define SUPRA_TEST
#include "../tools/v2_native_settings.cpp"
#include <cassert>
#include <map>
static std::map<unsigned,bmw::ActionDelegate> actions;
static bmw::ActionDelegate focusHandler;
static bool parcelValue=false,model=false;
static void* fakeVtable[43];
namespace bmw {
class IDispatcher{};class Bundle{};
void Parcel::readBool(bool& b)const{b=parcelValue;}
template<class T>BasicString<T>::BasicString(const T*){}
template<class T>BasicString<T>::BasicString(const BasicString&){}
template<class T>BasicString<T>::~BasicString(){}
PluginApp::PluginApp(IDispatcher&,BasicString<char>,unsigned,unsigned,RHMIInterfaceVersion,const Bundle&,const Bundle&){*(void***)this=fakeVtable+2;}
void PluginApp::addHandler(unsigned id,const ActionDelegate& a){actions[id]=a;}
void PluginApp::addHandler(unsigned id,unsigned kind,const ActionDelegate& a){assert(id==10&&kind==1);focusHandler=a;}
void PluginApp::updateModel(unsigned id,bool value){assert(id==34);model=value;}
bool PluginApp::onInit(){return true;}void PluginApp::onFinalize(){}
}
static void deleting(void* p){::operator delete(p);}
int main(){
 char dir[]="/tmp/supra-native-settings-test-XXXXXX";assert(mkdtemp(dir));std::string path=std::string(dir)+"/shift-mode";
 setenv("SUPRA_TEST_SETTINGS_PATH",path.c_str(),1);
 fakeVtable[3]=(void*)&deleting;fakeVtable[42]=(void*)&deleting;bmw::IDispatcher dispatcher;bmw::Bundle params,config;bmw::Parcel p;
 bmw::PluginApp* app=pluginAppInfo.create(dispatcher,"fixture",params,config);assert(app);
 void** vt=*(void***)app;assert(vt[40]==fakeVtable[42]);assert(((bool(*)(bmw::PluginApp*))vt[22])(app));
 assert(!actions[24].stub(app,p));assert(access(path.c_str(),F_OK)!=0);
 parcelValue=true;focusHandler.stub(app,p);assert(actions[24].stub(app,p));assert(model);
 bool flash=false;assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 parcelValue=false;focusHandler.stub(app,p);assert(!actions[24].stub(app,p));assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 // A delayed callback after finalization cannot write.
 ((void(*)(bmw::PluginApp*))vt[23])(app);parcelValue=true;assert(!focusHandler.stub(app,p));assert(!actions[24].stub(app,p));
 pluginAppInfo.destroy(app);assert(!current);
 app=pluginAppInfo.create(dispatcher,"fixture",params,config);vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));assert(model);
 parcelValue=true;focusHandler.stub(app,p);assert(actions[24].stub(app,p));assert(!model);
 // Atomic replacement failure preserves the last accepted mode.
 std::string tmp=path+".new.";char pid[30];snprintf(pid,sizeof(pid),"%ld",(long)getpid());tmp+=pid;
 int fd=open(tmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);close(fd);
 assert(!actions[24].stub(app,p)&&!model);unlink(tmp.c_str());
 assert(!supra::readShiftPreference(0,flash));
 unlink(path.c_str());assert(!symlink("/dev/null",path.c_str()));assert(!supra::readShiftPreference(path.c_str(),flash));unlink(path.c_str());
 fd=open(path.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);assert(write(fd,"garbage",7)==7);close(fd);assert(!supra::readShiftPreference(path.c_str(),flash));
 pluginAppInfo.destroy(app);unlink(path.c_str());rmdir(dir);
}
