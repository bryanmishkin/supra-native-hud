#define SUPRA_TEST
#define SUPRA_V22_SETTINGS
#include "../tools/v2_native_settings.cpp"
#include <cassert>
#include <map>
static std::map<unsigned,bmw::ActionDelegate> actions;
static bmw::ActionDelegate focusHandler,rpmHandler;
#ifdef SUPRA_V23_SETTINGS
static bmw::ActionDelegate styleHandler,colorHandler;
static std::map<unsigned,bool> choiceValues;
#endif
static std::string rpmText;
static int parcelInt=-1,sliderPosition=-1;
static bool parcelValue=false,model=false,dashboardValue=true;
static void* fakeVtable[43];
namespace bmw {
class IDispatcher{};class Bundle{};
void Parcel::readBool(bool& b)const{b=parcelValue;}
void Parcel::readInt32(int& v)const{v=parcelInt;}
template<class T>BasicString<T>::BasicString(const T* p){data=(T*)p;}
template<class T>BasicString<T>::BasicString(const BasicString& p){data=p.data;}
template<class T>BasicString<T>::~BasicString(){}
PluginApp::PluginApp(IDispatcher&,BasicString<char>,unsigned,unsigned,RHMIInterfaceVersion,const Bundle&,const Bundle&){*(void***)this=fakeVtable+2;}
void PluginApp::addHandler(unsigned id,const ActionDelegate& a){actions[id]=a;}
void PluginApp::addHandler(unsigned id,unsigned kind,const ActionDelegate& a){
#ifdef SUPRA_V23_SETTINGS
if(id==12||id==13){assert(kind==1);(id==12?styleHandler:colorHandler)=a;return;}
#endif
assert((id==10||id==11)&&kind==1);if(id==10)focusHandler=a;else rpmHandler=a;}
void PluginApp::updateModel(unsigned id,bool value){
#ifdef SUPRA_V23_SETTINGS
if((id>=160&&id<=162)||(id>=170&&id<=175)){choiceValues[id]=value;return;}
#endif
assert(id==34||id==36||id==42);if(id==34)model=value;else if(id==36)dashboardValue=value;}
void PluginApp::updateModel(unsigned id,int value){assert(id==44);sliderPosition=value;}
void PluginApp::updateModel(unsigned id,const BasicString<char>& value){
#ifdef SUPRA_V23_SETTINGS
if(id==150||id==151)return;
#endif
assert(id==38);rpmText=*(const char* const*)&value;}
bool PluginApp::onInit(){return true;}void PluginApp::onFinalize(){}
}
static void deleting(void* p){::operator delete(p);}
int main(){
 char dir[]="/tmp/supra-native-settings-test-XXXXXX";assert(mkdtemp(dir));std::string path=std::string(dir)+"/shift-mode";
 setenv("SUPRA_TEST_SETTINGS_PATH",path.c_str(),1);std::string dashboardPath=std::string(dir)+"/dashboard-mode";setenv("SUPRA_TEST_DASHBOARD_PATH",dashboardPath.c_str(),1);
 std::string rpmPath=std::string(dir)+"/shift-rpm";setenv("SUPRA_TEST_SHIFT_RPM_PATH",rpmPath.c_str(),1);
 std::string enablePath=std::string(dir)+"/shift-enabled";setenv("SUPRA_TEST_SHIFT_ENABLED_PATH",enablePath.c_str(),1);
 #ifdef SUPRA_V23_SETTINGS
std::string stylePath=std::string(dir)+"/dashboard-style",colorPath=std::string(dir)+"/tach-color";
setenv("SUPRA_TEST_STYLE_PATH",stylePath.c_str(),1);setenv("SUPRA_TEST_COLOR_PATH",colorPath.c_str(),1);
#endif
fakeVtable[3]=(void*)&deleting;fakeVtable[42]=(void*)&deleting;bmw::IDispatcher dispatcher;bmw::Bundle params,config;bmw::Parcel p;
 bmw::PluginApp* app=pluginAppInfo.create(dispatcher,"fixture",params,config);assert(app);
 void** vt=*(void***)app;assert(vt[40]==fakeVtable[42]);assert(((bool(*)(bmw::PluginApp*))vt[22])(app));
 assert(!actions[24].stub(app,p));assert(access(path.c_str(),F_OK)!=0);
#ifdef SUPRA_V23_SETTINGS
assert(!actions[111].stub(app,p));parcelValue=true;styleHandler.stub(app,p);
for(unsigned i=0;i<3;++i){assert(actions[110+i].stub(app,p));unsigned saved=0;assert(supra::readDashboardChoice(stylePath.c_str(),1,3,saved)&&saved==i+1);for(unsigned j=0;j<3;++j)assert(choiceValues[160+j]==(j==i));}
parcelValue=false;styleHandler.stub(app,p);assert(!actions[110].stub(app,p));parcelValue=true;colorHandler.stub(app,p);
for(unsigned i=0;i<6;++i){assert(actions[120+i].stub(app,p));unsigned saved=99;assert(supra::readDashboardChoice(colorPath.c_str(),0,5,saved)&&saved==i);for(unsigned j=0;j<6;++j)assert(choiceValues[170+j]==(j==i));}
char choiceSuffix[48];snprintf(choiceSuffix,sizeof(choiceSuffix),".new.%ld",(long)getpid());std::string colorTmp=colorPath+choiceSuffix;
int held=open(colorTmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(held>=0);close(held);
assert(actions[125].stub(app,p));assert(!actions[120].stub(app,p));assert(color==5);unlink(colorTmp.c_str());
parcelValue=false;colorHandler.stub(app,p);assert(!actions[120].stub(app,p));
#endif
 parcelValue=true;focusHandler.stub(app,p);assert(actions[24].stub(app,p));assert(model);
 assert(lightEnabled);assert(actions[29].stub(app,p));assert(!lightEnabled&&supra::dashboardPreference(enablePath.c_str())==0);assert(actions[29].stub(app,p)&&lightEnabled);
 assert(dashboardValue);assert(actions[25].stub(app,p));assert(!dashboardValue&&supra::dashboardPreference(dashboardPath.c_str())==0);
 parcelValue=false;focusHandler.stub(app,p);assert(!actions[25].stub(app,p));parcelValue=true;focusHandler.stub(app,p);assert(!dashboardValue);assert(actions[25].stub(app,p));assert(dashboardValue&&supra::dashboardPreference(dashboardPath.c_str())==1);
 assert(rpmText=="6500 RPM"&&sliderPosition==55);assert(!actions[30].stub(app,p));
 parcelValue=true;rpmHandler.stub(app,p);
 // Every turn applies and persists; the native control owns its edit position.
 parcelInt=54;assert(actions[30].stub(app,p));assert(rpmText=="6400 RPM"&&threshold==6400);
 unsigned saved=0;assert(supra::readShiftRpmPreference(rpmPath.c_str(),saved)&&saved==6400);
 parcelInt=57;assert(actions[30].stub(app,p));assert(rpmText=="6700 RPM");
 assert(supra::readShiftRpmPreference(rpmPath.c_str(),saved)&&saved==6700);
 // A duplicate confirm must not rewrite an already saved value. An occupied
 // atomic-replacement path proves that the duplicate does not attempt a write.
 char suffix[48];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());std::string rpmTmp=rpmPath+suffix;
 int failedFd=open(rpmTmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(failedFd>=0);close(failedFd);
 assert(actions[31].stub(app,p));assert(threshold==6700);
 // A failed write must keep the accepted setting and clearly report failure.
 parcelInt=60;assert(!actions[30].stub(app,p));assert(threshold==6700);
 assert(rpmText=="Not saved. Still 6700 RPM. Press to retry.");
 assert(supra::readShiftRpmPreference(rpmPath.c_str(),saved)&&saved==6700);
 unlink(rpmTmp.c_str());assert(actions[31].stub(app,p));assert(threshold==7000);
 // Back keeps the last successful turn; late teardown callbacks cannot write.
 parcelInt=56;assert(actions[30].stub(app,p));assert(threshold==6600);
 parcelValue=false;rpmHandler.stub(app,p);parcelInt=57;
 assert(!actions[30].stub(app,p)&&!actions[31].stub(app,p));
 parcelValue=true;rpmHandler.stub(app,p);assert(rpmText=="6600 RPM"&&sliderPosition==56);
 for(int i=0;i<=60;++i){parcelInt=i;assert(actions[30].stub(app,p));assert(threshold==1000u+100u*i);assert(supra::readShiftRpmPreference(rpmPath.c_str(),saved)&&saved==threshold);}
 for(int i=-1;i<=61;i+=62){parcelInt=i;assert(!actions[30].stub(app,p)&&!actions[31].stub(app,p));}
 assert(supra::readShiftRpmPreference(rpmPath.c_str(),saved)&&saved==7000);
 parcelInt=0;assert(actions[30].stub(app,p));assert(threshold==1000);
 parcelValue=false;rpmHandler.stub(app,p);assert(!actions[31].stub(app,p));

 bool flash=false;assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 parcelValue=false;focusHandler.stub(app,p);assert(!actions[24].stub(app,p));assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 // A delayed callback after finalization cannot write.
 ((void(*)(bmw::PluginApp*))vt[23])(app);parcelValue=true;assert(!focusHandler.stub(app,p));assert(!actions[24].stub(app,p));
 #ifdef SUPRA_V23_SETTINGS
assert(!styleHandler.stub(app,p)&&!colorHandler.stub(app,p));assert(!actions[110].stub(app,p));
#endif
assert(!rpmHandler.stub(app,p));assert(!actions[31].stub(app,p));pluginAppInfo.destroy(app);assert(!current);
 app=pluginAppInfo.create(dispatcher,"fixture",params,config);vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));assert(model);assert(rpmText=="1000 RPM");
#ifdef SUPRA_V23_SETTINGS
assert(style==3&&color==5&&choiceValues[162]&&choiceValues[175]);
#endif
 parcelValue=true;focusHandler.stub(app,p);assert(actions[24].stub(app,p));assert(!model);
 // Atomic replacement failure preserves the last accepted mode.
 std::string tmp=path+".new.";char pid[30];snprintf(pid,sizeof(pid),"%ld",(long)getpid());tmp+=pid;
 int fd=open(tmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);close(fd);
 assert(!actions[24].stub(app,p)&&!model);unlink(tmp.c_str());
 assert(!supra::readShiftPreference(0,flash));
 unlink(path.c_str());assert(!symlink("/dev/null",path.c_str()));assert(!supra::readShiftPreference(path.c_str(),flash));unlink(path.c_str());
 fd=open(path.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);assert(write(fd,"garbage",7)==7);close(fd);assert(!supra::readShiftPreference(path.c_str(),flash));
 pluginAppInfo.destroy(app);unlink(path.c_str());unlink(dashboardPath.c_str());unlink(rpmPath.c_str());unlink(enablePath.c_str());
#ifdef SUPRA_V23_SETTINGS
unlink(stylePath.c_str());unlink(colorPath.c_str());
#endif
rmdir(dir);
}
