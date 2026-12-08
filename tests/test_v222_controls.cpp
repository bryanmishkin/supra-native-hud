#include "v22_shift_trigger.hpp"
#include "v22_frame_preferences.hpp"
#include <cassert>
#include <string>
#include <errno.h>
static bool failTruncate=false;
static int checkedTruncate(int fd,off_t n){if(failTruncate){errno=ENOSPC;return -1;}return ftruncate(fd,n);}
#define ftruncate checkedTruncate
#include "bounded_ram_journal.hpp"
#undef ftruncate
using namespace supra;
static Frame input(double rpm,uint64_t t){Frame f;f.visible=true;f.rpm=rpm;f.sampleAt=t;return f;}
int main(){
 V22ShiftTrigger trigger;uint64_t t=1000;Frame f=input(6499,t);trigger.apply(f,6500,true,t);assert(!f.shiftLights);
 f=input(6500,++t);trigger.apply(f,6500,true,t);assert(f.shiftLights==5);
 for(unsigned i=0;i<1000;++i){f=input(i%2?6499:6401,++t);trigger.apply(f,6500,true,t);assert(f.shiftLights==5);}
 f=input(6400,++t);trigger.apply(f,6500,true,t);assert(!f.shiftLights);
 f=input(6499,++t);trigger.apply(f,6500,true,t);assert(!f.shiftLights);
 f=input(6500,++t);trigger.apply(f,6500,true,t);assert(f.shiftLights);
 trigger.apply(f,6600,true,t);assert(!f.shiftLights); // new setting cancels old latch
 trigger.apply(f,6500,true,t);assert(f.shiftLights);trigger.apply(f,6500,false,t);assert(!f.shiftLights);
 f=input(6450,++t);trigger.apply(f,6500,true,t);assert(!f.shiftLights); // enabling below threshold
 f=input(6600,++t);trigger.apply(f,6500,true,t);assert(f.shiftLights);
 f=input(6450,t+301);trigger.apply(f,6500,true,t+301);assert(!f.shiftLights);
 f=input(6600,t);trigger.apply(f,6500,true,t+301);assert(!f.shiftLights); // expired source
 char dir[]="/tmp/v222-controls-XXXXXX";assert(mkdtemp(dir));std::string base=dir;
 std::string rpm=base+"/rpm",enabled=base+"/enabled",mode=base+"/mode";
 setenv("SUPRA_V22_SHIFT_RPM_FILE",rpm.c_str(),1);setenv("SUPRA_V22_SHIFT_ENABLED_FILE",enabled.c_str(),1);setenv("SUPRA_V2_SHIFT_MODE_FILE",mode.c_str(),1);
 assert(writeShiftRpmPreference(rpm.c_str(),6500));assert(writeDashboardPreference(enabled.c_str(),true));assert(writeShiftPreference(mode.c_str(),false));
 V22FramePreferences prefs;prefs.refresh(1000);assert(prefs.rpm==6500&&prefs.enabled&&!prefs.flash);
 // Same-inode update must be noticed; do not rely on mtime resolution.
 FILE* fset=fopen(rpm.c_str(),"w");assert(fset);fputs("6700\n",fset);fclose(fset);
 assert(writeDashboardPreference(enabled.c_str(),false));assert(writeShiftPreference(mode.c_str(),true));
 prefs.refresh(1099);assert(prefs.rpm==6500&&prefs.enabled&&!prefs.flash);
 prefs.refresh(1100);assert(prefs.rpm==6700&&!prefs.enabled&&prefs.flash);
 fset=fopen(rpm.c_str(),"w");assert(fset);fputs("oops\n",fset);fclose(fset);prefs.refresh(1200);assert(prefs.rpm==6700);
 unlink(enabled.c_str());assert(!symlink(rpm.c_str(),enabled.c_str()));prefs.refresh(1300);assert(!prefs.enabled);
 std::string journal=base+"/journal";FILE* file=fopen(journal.c_str(),"w");assert(file);assert(!setvbuf(file,0,_IOFBF,8192));BoundedRamJournal log;log.service(file,1000);
 fputs("bounded event\n",file);struct stat st;assert(!stat(journal.c_str(),&st)&&st.st_size==0);log.service(file,1099);assert(!stat(journal.c_str(),&st)&&st.st_size==0);
 log.service(file,1100);assert(!stat(journal.c_str(),&st)&&st.st_size==14);
 assert(!fseek(file,1048577,SEEK_SET));log.service(file,1101);assert(file&&!stat(journal.c_str(),&st)&&!st.st_size);
 assert(!fseek(file,1048577,SEEK_SET));failTruncate=true;log.service(file,1200);assert(!file);log.service(file,1300,true);
 unlink(rpm.c_str());unlink(enabled.c_str());unlink(mode.c_str());unlink(journal.c_str());assert(!rmdir(dir));
 puts("Immediate shift onset,1000 jitter samples,release/reset/expiry;100ms preferences including in-place/invalid/symlink;bounded flush/rotation/failure passed");
}
