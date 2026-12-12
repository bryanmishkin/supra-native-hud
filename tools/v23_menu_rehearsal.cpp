// Offline-only native HMI rehearsal. Never package this binary for installation.
// Uses PluginApp::post/triggerEvent to request our XML states through the native
// framework. It neither invokes action/focus callbacks nor draws menu pixels.
#define pluginAppInfo productionPluginAppInfo
#include "v2_native_settings.cpp"
#undef pluginAppInfo
#include <dlfcn.h>
#ifndef SUPRA_REHEARSAL_RESTART_STYLE
#define SUPRA_REHEARSAL_RESTART_STYLE 6
#endif

namespace {
typedef void (*Post)(bmw::PluginApp*,void*,unsigned);
typedef void (*Trigger)(bmw::PluginApp*,unsigned);
Post nativePost=0;Trigger nativeTrigger=0;
struct RehearsalRunnable {void** vptr;};
void* runnableTable[5];RehearsalRunnable rehearsal;unsigned phase=0;unsigned savedCount=0;
void noDestroy(void*){}
void runRehearsal(void*) {
 if(!active||!current)return;
 if(phase++ == 0){printf("SUPRA_NATIVE_REHEARSAL request_main\n");nativeTrigger(current,53);}
 printf("SUPRA_NATIVE_STATE seq=%u active=%u focused=%u rpmFocused=%u dashboard=%u enabled=%u flash=%u rpm=%u\n",phase,active,focused,rpmFocused,dashboard,lightEnabled,flash,threshold);
 const char* paths[]={dashboardPath(),enablePath(),preferencePath(),rpmPath(),choicePath(true),choicePath(false)};
 for(unsigned i=0;i<6;++i){char value[80]={0};FILE* f=fopen(paths[i],"rb");if(f){size_t n=fread(value,1,sizeof(value)-1,f);value[n]=0;fclose(f);printf("SUPRA_NATIVE_FILE %s %s\n",paths[i],value);}else printf("SUPRA_NATIVE_FILE %s absent\n",paths[i]);}
#ifdef SUPRA_V24_SETTINGS
 // Observe the original saved bytes. Hex preserves all newlines without
 // confusing multiline preferences with the six scalar-file observations.
 {unsigned char value[160];FILE* f=fopen(profilePath(),"rb");
  if(!f)printf("SUPRA_NATIVE_PROFILE_HEX absent\n");
  else{size_t n=fread(value,1,sizeof(value),f);bool complete=feof(f)&&!ferror(f);fclose(f);
   printf("SUPRA_NATIVE_PROFILE_HEX ");if(!complete)printf("invalid");else for(size_t i=0;i<n;++i)printf("%02x",value[i]);printf("\n");}}
#endif
#ifdef SUPRA_MINIMAL_SETTINGS
 {unsigned char value[192];FILE* f=fopen(supra::minimalPreferencePath(),"rb");
  if(!f)printf("SUPRA_NATIVE_MINIMAL_HEX absent\n");
  else{size_t n=fread(value,1,sizeof(value),f);bool complete=feof(f)&&!ferror(f);fclose(f);
   printf("SUPRA_NATIVE_MINIMAL_HEX ");if(!complete)printf("invalid");else for(size_t i=0;i<n;++i)printf("%02x",value[i]);printf("\n");}}
#endif
 // A separate guest supervisor restarts only this emulated HMI process.
#ifdef SUPRA_DUAL_DISPLAY_SETTINGS
 {unsigned char value[128];FILE* f=fopen(clusterPath(),"rb");
  if(!f)printf("SUPRA_NATIVE_CLUSTER_HEX absent\n");
  else{size_t n=fread(value,1,sizeof(value),f);bool complete=feof(f)&&!ferror(f);fclose(f);
   printf("SUPRA_NATIVE_CLUSTER_HEX ");if(!complete)printf("invalid");else for(size_t i=0;i<n;++i)printf("%02x",value[i]);printf("\n");}}
#endif
 // This condition reads settings that only native menu actions can write.
 if(
#ifdef SUPRA_DUAL_DISPLAY_SETTINGS
    clusterPrefs.mode==supra::ClusterDashboard::Independent&&clusterPrefs.layout==supra::ClusterDashboard::Custom&&clusterPrefs.slots[0]==supra::MetricSpeed&&
#elif defined(SUPRA_MINIMAL_SETTINGS)
    style==SUPRA_REHEARSAL_RESTART_STYLE &&
#else
    style==3 && color==
#ifdef SUPRA_V24_SETTINGS
    12
#else
    5
#endif
    &&
#endif
    !dashboard &&
    access("/var/opt/supra-hud/v1/emulator-restart-done",F_OK)!=0){
  if(++savedCount==7){int fd=open("/var/opt/supra-hud/v1/emulator-restart-request",O_WRONLY|O_CREAT|O_EXCL,0600);FILE* f=fd>=0?fdopen(fd,"w"):0;
   if(f){fputs("native-menu-persistence\n",f);fflush(f);fsync(fileno(f));fclose(f);printf("SUPRA_NATIVE_RESTART_REQUEST preferences_unchanged=1\n");}}
 }else savedCount=0;
 fflush(stdout);nativePost(current,&rehearsal,3000);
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
