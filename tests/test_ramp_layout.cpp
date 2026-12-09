#include "tach_bitmap.hpp"
#include "v22_frame_preferences.hpp"
#include "v22_shift_trigger.hpp"
#include <cassert>
#include <fstream>
#include <limits>
#include <set>
using namespace supra;
typedef std::vector<unsigned char> Pixels;
static void black(const Pixels& p){assert(p.size()==33120);for(unsigned n=0;n<p.size();++n)assert(p[n]==(n%4==3?255:0));}
static unsigned energy(const Pixels& p){unsigned sum=0;for(unsigned y=10;y<36;++y)for(unsigned x=40;x<230;++x)for(unsigned k=0;k<3;++k)sum+=p[4*(y*230+x)+k];return sum;}
static void onlyRegion(const Pixels& a,const Pixels& b,unsigned x0,unsigned y0,unsigned x1,unsigned y1){
 assert(a!=b);for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x)if(x<x0||x>=x1||y<y0||y>=y1)for(unsigned k=0;k<4;++k)assert(a[4*(y*230+x)+k]==b[4*(y*230+x)+k]);
}
static void save(const char* dir,const char* name,const Pixels& p){if(!dir)return;std::ofstream f((std::string(dir)+"/"+name+".bgra").c_str(),std::ios::binary);assert(f);f.write((const char*)&p[0],p.size());assert(f);}
int main(int argc,char** argv){
 assert(argc<=2);const char* out=argc==2?argv[1]:0;
 Frame f;f.visible=true;f.rpm=4250;V2WideOptions o;o.dashboardStyle=Ramp;o.tachColor=White;o.nowMs=1000;o.gearValidated=true;o.gear.valid=true;o.gear.value=3;o.gear.at=1000;o.factoryDiagnostics=true;
 Pixels reference=tachBitmapV2Wide(f,o);save(out,"ramp-cruise",reference);
 // Dedicated gear does not become the selected fifth numeric metric.
 for(unsigned slot=0;slot<5;++slot)for(unsigned metric=0;metric<MetricCount;++metric){o.metricSlots[slot]=metric;assert(tachBitmapV2Wide(f,o)==reference);}
 std::set<Pixels> gears;
 for(int value=-1;value<=6;++value){o.gear.value=value;Pixels p=tachBitmapV2Wide(f,o);gears.insert(p);if(value!=3)onlyRegion(reference,p,0,10,35,36);}
 assert(gears.size()==8);o.gear.value=3;
 o.gear.valid=false;Pixels unavailable=tachBitmapV2Wide(f,o);assert(!gears.count(unavailable));save(out,"ramp-unavailable",unavailable);
 o.gear.valid=true;o.nowMs=1400;assert(tachBitmapV2Wide(f,o)==reference);o.nowMs=1401;assert(tachBitmapV2Wide(f,o)==unavailable);
 o.nowMs=1301;o.factoryDiagnostics=false;assert(tachBitmapV2Wide(f,o)==unavailable);o.nowMs=1300;assert(tachBitmapV2Wide(f,o)==reference);
 o.nowMs=999;assert(tachBitmapV2Wide(f,o)==unavailable);o.nowMs=1000;o.factoryDiagnostics=true;
 const double bad[]={-2,7,1.5,std::numeric_limits<double>::quiet_NaN()};
 for(unsigned i=0;i<4;++i){o.gear.value=bad[i];assert(tachBitmapV2Wide(f,o)==unavailable);}o.gear.value=3;
 o.gearValidated=false;assert(tachBitmapV2Wide(f,o)==unavailable);o.gearValidated=true;
 // All24 segments span max RPM, independent of every saved shift threshold.
 o.shiftEnabled=false;
 for(unsigned rpm=0;rpm<=7000;rpm+=500){f.rpm=rpm;Pixels p=tachBitmapV2Wide(f,o);for(unsigned threshold=1000;threshold<=7000;threshold+=100){o.shiftRpm=threshold;assert(tachBitmapV2Wide(f,o)==p);}}
 f.rpm=7000;unsigned full=energy(tachBitmapV2Wide(f,o));f.rpm=6999;assert(energy(tachBitmapV2Wide(f,o))<full);f.rpm=7700;assert(energy(tachBitmapV2Wide(f,o))==full);
 o.tachMaxRpm=6000;f.rpm=6000;assert(energy(tachBitmapV2Wide(f,o))==full);o.tachMaxRpm=7000;f.rpm=7000;
 std::set<Pixels> colors;for(unsigned c=0;c<13;++c){o.tachColor=c;colors.insert(tachBitmapV2Wide(f,o));}assert(colors.size()==13);o.tachColor=White;
 Pixels bands=tachBitmapV2Wide(f,o);for(unsigned band=0;band<3;++band){unsigned original=o.warningColors[band];for(unsigned c=0;c<13;++c){o.warningColors[band]=c;Pixels p=tachBitmapV2Wide(f,o);if(c!=original)onlyRegion(bands,p,40,10,230,36);}o.warningColors[band]=original;}
 o.shiftEnabled=true;o.shiftRpm=6500;f.rpm=6500;f.sampleAt=1000;V22ShiftTrigger trigger;trigger.apply(f,6500,true,1000);assert(f.shiftLights==5);
 V2ShiftPhase phase;o.shiftMode=V2WideOptions::Flash;phase.apply(f,o);Pixels on=tachBitmapV2Wide(f,o);save(out,"ramp-shift-on",on);
 o.nowMs=1125;phase.apply(f,o);Pixels off=tachBitmapV2Wide(f,o);save(out,"ramp-shift-off",off);onlyRegion(on,off,110,0,120,14);
 o.shiftMode=V2WideOptions::Steady;phase.apply(f,o);assert(tachBitmapV2Wide(f,o)==on);
 o.shiftEnabled=false;Pixels disabled=tachBitmapV2Wide(f,o);onlyRegion(off,disabled,110,0,120,14);save(out,"ramp-light-disabled",disabled);
 for(unsigned y=0;y<10;++y)for(unsigned x=0;x<230;++x)for(unsigned k=0;k<3;++k)assert(!disabled[4*(y*230+x)+k]);
 f.rpm=7000;f.shiftLights=5;o.shiftEnabled=true;o.nowMs=1000;save(out,"ramp-full",tachBitmapV2Wide(f,o));
 f.visible=false;black(tachBitmapV2Wide(f,o));f.visible=true;f.rpm=8000;black(tachBitmapV2Wide(f,o));f.rpm=6500;o.tachMaxRpm=0;black(tachBitmapV2Wide(f,o));
 // Persistence and acquisition: saved hidden fields survive switching styles.
 char dir[]="/tmp/ramp-prefs-XXXXXX";assert(mkdtemp(dir));std::string root=dir,path=root+"/style",profile=root+"/profile";
 setenv("SUPRA_V23_STYLE_FILE",path.c_str(),1);setenv("SUPRA_V24_DISPLAY_FILE",profile.c_str(),1);
 DisplayProfile saved;for(unsigned i=0;i<5;++i)saved.slots[i]=i+5;saved.color=12;assert(writeDisplayProfile(profile.c_str(),saved));assert(writeDashboardChoice(path.c_str(),1,4,4));
 V22FramePreferences prefs;prefs.refresh(1000);assert(prefs.style==Ramp&&prefs.display==saved);for(unsigned i=0;i<5;++i)assert(prefs.acquisitionProfile().slots[i]==MetricGear);
 V22FramePreferences restarted;restarted.refresh(1000);assert(restarted.style==Ramp&&restarted.display==saved);
 assert(writeDashboardChoice(path.c_str(),1,4,3));prefs.refresh(1099);assert(prefs.style==Ramp);prefs.refresh(1100);assert(prefs.style==Orbit&&prefs.acquisitionProfile()==saved);
 DisplayProfile stillSaved;assert(readDisplayProfile(profile.c_str(),stillSaved)&&stillSaved==saved);
 unlink(path.c_str());unlink(profile.c_str());assert(!rmdir(dir));
 puts("Ramp: dedicated N/R/1-6, invalid/stale/future gear, all metric selections, max/threshold independence,13 colors/39 warning choices, flash/disable, hidden cleanup, restart and acquisition-profile preservation passed");
}
