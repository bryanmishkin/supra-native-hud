// Offline-only native HMI rehearsal. Never package this binary for installation.
// Uses PluginApp::post/triggerEvent to request our XML states through the native
// framework. It neither invokes action/focus callbacks nor draws menu pixels.
#define pluginAppInfo productionPluginAppInfo
#include "v2_native_settings.cpp"
#undef pluginAppInfo
#include <dlfcn.h>

namespace {
typedef void (*Post)(bmw::PluginApp*,void*,unsigned);
typedef void (*Trigger)(bmw::PluginApp*,unsigned);
Post nativePost=0;Trigger nativeTrigger=0;
struct RehearsalRunnable {void** vptr;};
void* runnableTable[5];RehearsalRunnable rehearsal;unsigned phase=0;
void noDestroy(void*){}
void runRehearsal(void*) {
 if(!active||!current)return;
 unsigned event=phase++ == 0 ? 53 : 54;
 printf("SUPRA_NATIVE_REHEARSAL phase=%u focus_before=%u rpm_focus_before=%u event=%u\n",phase,focused,rpmFocused,event);fflush(stdout);
 nativeTrigger(current,event);
 if(phase<2)nativePost(current,&rehearsal,20000);
}
bool rehearsalInit(bmw::PluginApp* app){
 if(!init(app))return false;
 nativePost=(Post)dlsym(RTLD_DEFAULT,"_ZN3bmw9PluginApp4postEPNS_8RunnableEj");
 nativeTrigger=(Trigger)dlsym(RTLD_DEFAULT,"_ZN3bmw9PluginApp12triggerEventEj");
 void** base=(void**)dlsym(RTLD_DEFAULT,"_ZTVN3bmw8RunnableE");
 if(!nativePost||!nativeTrigger||!base){printf("SUPRA_NATIVE_REHEARSAL missing native framework entry\n");fflush(stdout);return true;}
 memcpy(runnableTable,base,sizeof(runnableTable));runnableTable[2]=(void*)noDestroy;runnableTable[3]=(void*)noDestroy;runnableTable[4]=(void*)runRehearsal;rehearsal.vptr=runnableTable+2;phase=0;
 nativePost(app,&rehearsal,12000);printf("SUPRA_NATIVE_REHEARSAL scheduled native focus requests only\n");fflush(stdout);return true;
}
bmw::PluginApp* rehearsalCreate(bmw::IDispatcher& d,const char* name,const bmw::Bundle& params,const bmw::Bundle& config){
 bmw::PluginApp* app=productionPluginAppInfo.create(d,name,params,config);if(app)table[24]=(void*)rehearsalInit;return app;
}
}
extern "C" { __attribute__((visibility("default"))) Info pluginAppInfo={1,0,"Performance HUD (offline rehearsal)","Supra HUD",1,rehearsalCreate,destroy}; }
