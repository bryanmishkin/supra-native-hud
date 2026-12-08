#define SUPRA_TEST
#define SUPRA_V22_SETTINGS
#include "../tools/v2_native_settings.cpp"
#include <cassert>
#include <map>
static std::map<unsigned,bmw::ActionDelegate> actions;
static bmw::ActionDelegate focusHandler,rpmHandler,styleHandler,colorHandler;
static std::string rpmText,styleText,colorText;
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
void PluginApp::addHandler(unsigned id,unsigned kind,const ActionDelegate& a){assert(id>=10&&id<=13&&kind==1);if(id==10)focusHandler=a;else if(id==11)rpmHandler=a;else if(id==12)styleHandler=a;else colorHandler=a;}
void PluginApp::updateModel(unsigned id,bool value){assert(id==34||id==36||id==42);if(id==34)model=value;else if(id==36)dashboardValue=value;}
void PluginApp::updateModel(unsigned id,int value){assert(id==44);sliderPosition=value;}
void PluginApp::updateModel(unsigned id,const BasicString<char>& value){assert(id==38||id==93||id==94);std::string text=*(const char* const*)&value;if(id==38)rpmText=text;else if(id==93)styleText=text;else colorText=text;}
bool PluginApp::onInit(){return true;}void PluginApp::onFinalize(){}
}
static void deleting(void* p){::operator delete(p);}
int main(){
 char dir[]="/tmp/supra-native-settings-test-XXXXXX";assert(mkdtemp(dir));std::string path=std::string(dir)+"/shift-mode";
 setenv("SUPRA_TEST_SETTINGS_PATH",path.c_str(),1);std::string dashboardPath=std::string(dir)+"/dashboard-mode";setenv("SUPRA_TEST_DASHBOARD_PATH",dashboardPath.c_str(),1);
 std::string rpmPath=std::string(dir)+"/shift-rpm";setenv("SUPRA_TEST_SHIFT_RPM_PATH",rpmPath.c_str(),1);
 std::string enablePath=std::string(dir)+"/shift-enabled";setenv("SUPRA_TEST_SHIFT_ENABLED_PATH",enablePath.c_str(),1);
 std::string styleFile=std::string(dir)+"/dashboard-style";setenv("SUPRA_TEST_DASHBOARD_STYLE_PATH",styleFile.c_str(),1);
 std::string colorFile=std::string(dir)+"/tach-color";setenv("SUPRA_TEST_TACH_COLOR_PATH",colorFile.c_str(),1);
 fakeVtable[3]=(void*)&deleting;fakeVtable[42]=(void*)&deleting;bmw::IDispatcher dispatcher;bmw::Bundle params,config;bmw::Parcel p;
 bmw::PluginApp* app=pluginAppInfo.create(dispatcher,"fixture",params,config);assert(app);
 void** vt=*(void***)app;assert(vt[40]==fakeVtable[42]);assert(((bool(*)(bmw::PluginApp*))vt[22])(app));
 assert(styleText=="Selected: Basic"&&colorText=="Selected: Cyan");
 for(unsigned id=82;id<=90;++id)assert(!actions[id].stub(app,p));
 assert(!actions[24].stub(app,p));assert(access(path.c_str(),F_OK)!=0);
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

 // Appearance subpages own their callbacks and persist every named choice.
 parcelValue=true;styleHandler.stub(app,p);assert(!focused&&!rpmFocused&&!colorFocused);
 assert(!actions[85].stub(app,p));assert(!actions[82].stub(0,p));
 unsigned appearanceSaved=99;
 for(unsigned i=0;i<3;++i){
  assert(actions[82+i].stub(app,p));
  assert(supra::readDashboardStylePreference(styleFile.c_str(),appearanceSaved)&&appearanceSaved==i);
  assert(styleText==std::string("Selected: ")+supra::dashboardStyleName(i));
 }
 assert(!chooseStyle(app,3));assert(!chooseStyle(app,~0u));
 std::string styleTmp=styleFile+suffix;
 failedFd=open(styleTmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(failedFd>=0);close(failedFd);
 // Re-selecting the accepted value does not write; a different choice fails
 // without changing the accepted selection or the existing saved file.
 assert(actions[84].stub(app,p));assert(!actions[83].stub(app,p));
 assert(selectedStyle==supra::V2StyleConverge&&styleText=="Not saved. Still Converge. Select to retry.");
 assert(supra::readDashboardStylePreference(styleFile.c_str(),appearanceSaved)&&appearanceSaved==supra::V2StyleConverge);
 unlink(styleTmp.c_str());assert(actions[83].stub(app,p));assert(selectedStyle==supra::V2StyleOrbit);
 parcelValue=false;styleHandler.stub(app,p);assert(!actions[82].stub(app,p));
 parcelValue=true;styleHandler.stub(app,p);assert(styleText=="Selected: Orbit");

 colorHandler.stub(app,p);assert(!styleFocused&&!focused&&!rpmFocused);
 assert(!actions[82].stub(app,p));assert(!actions[85].stub(0,p));
 for(unsigned i=0;i<6;++i){
  assert(actions[85+i].stub(app,p));
  assert(supra::readTachColorPreference(colorFile.c_str(),appearanceSaved)&&appearanceSaved==i);
  assert(colorText==std::string("Selected: ")+supra::tachColorName(i));
 }
 assert(!chooseColor(app,6));assert(!chooseColor(app,~0u));
 std::string colorTmp=colorFile+suffix;
 failedFd=open(colorTmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(failedFd>=0);close(failedFd);
 assert(actions[90].stub(app,p));assert(!actions[87].stub(app,p));
 assert(selectedColor==supra::V2ColorPurple&&colorText=="Not saved. Still Purple. Select to retry.");
 assert(supra::readTachColorPreference(colorFile.c_str(),appearanceSaved)&&appearanceSaved==supra::V2ColorPurple);
 unlink(colorTmp.c_str());assert(actions[87].stub(app,p));assert(selectedColor==supra::V2ColorGreen);
 parcelValue=false;colorHandler.stub(app,p);assert(!actions[85].stub(app,p));
 parcelValue=true;colorHandler.stub(app,p);assert(colorText=="Selected: Green");
 // Entering main/RPM pages also invalidates any previous appearance focus.
 focusHandler.stub(app,p);assert(!colorFocused&&!styleFocused);assert(!actions[85].stub(app,p));
 styleHandler.stub(app,p);rpmHandler.stub(app,p);assert(!styleFocused&&!colorFocused);assert(!actions[82].stub(app,p));

 bool flash=false;assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 parcelValue=false;focusHandler.stub(app,p);assert(!actions[24].stub(app,p));assert(supra::readShiftPreference(path.c_str(),flash)&&flash);
 // A delayed callback after finalization cannot write.
 ((void(*)(bmw::PluginApp*))vt[23])(app);parcelValue=true;assert(!focusHandler.stub(app,p));assert(!actions[24].stub(app,p));
 assert(!rpmHandler.stub(app,p));assert(!actions[31].stub(app,p));
 assert(!styleHandler.stub(app,p)&&!colorHandler.stub(app,p));
 for(unsigned id=82;id<=90;++id)assert(!actions[id].stub(app,p));
 pluginAppInfo.destroy(app);assert(!current);
 app=pluginAppInfo.create(dispatcher,"fixture",params,config);vt=*(void***)app;assert(((bool(*)(bmw::PluginApp*))vt[22])(app));assert(model);assert(rpmText=="1000 RPM");
 assert(styleText=="Selected: Orbit"&&colorText=="Selected: Green");
 assert(!styleFocused&&!colorFocused);
 parcelValue=true;focusHandler.stub(app,p);assert(actions[24].stub(app,p));assert(!model);
 // Atomic replacement failure preserves the last accepted mode.
 std::string tmp=path+".new.";char pid[30];snprintf(pid,sizeof(pid),"%ld",(long)getpid());tmp+=pid;
 int fd=open(tmp.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);close(fd);
 assert(!actions[24].stub(app,p)&&!model);unlink(tmp.c_str());
 assert(!supra::readShiftPreference(0,flash));
 unlink(path.c_str());assert(!symlink("/dev/null",path.c_str()));assert(!supra::readShiftPreference(path.c_str(),flash));unlink(path.c_str());
 fd=open(path.c_str(),O_CREAT|O_EXCL|O_WRONLY,0600);assert(fd>=0);assert(write(fd,"garbage",7)==7);close(fd);assert(!supra::readShiftPreference(path.c_str(),flash));
 pluginAppInfo.destroy(app);unlink(path.c_str());unlink(dashboardPath.c_str());unlink(rpmPath.c_str());unlink(enablePath.c_str());unlink(styleFile.c_str());unlink(colorFile.c_str());rmdir(dir);
}
