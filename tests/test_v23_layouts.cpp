#define SUPRA_V23
#include "tach_bitmap.hpp"
#include "v22_frame_preferences.hpp"
#include <cassert>
#include <set>
#include <string>
using namespace supra;
static void black(const std::vector<unsigned char>& p){assert(p.size()==230*36*4);for(unsigned i=0;i<p.size();++i)assert(p[i]==(i%4==3?255:0));}
int main(){
 Frame f;f.visible=true;f.rpm=4250;f.boostVisible=true;f.boostPsi=12.4;
 V2WideOptions o;o.nowMs=1000;o.performanceValidated=o.gearValidated=true;o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
 o.gear.value=4;o.horsepower.value=320;o.torqueLbFt.value=390;o.gear.at=o.horsepower.at=o.torqueLbFt.at=1000;
 std::set<std::vector<unsigned char> > layouts;
 for(unsigned style=1;style<=3;++style){o.dashboardStyle=style;std::set<std::vector<unsigned char> > colors;
  for(unsigned color=0;color<6;++color){o.tachColor=color;std::vector<unsigned char> p=tachBitmapV2Wide(f,o);assert(p.size()==33120);for(unsigned i=3;i<p.size();i+=4)assert(p[i]==255);colors.insert(p);if(!color)layouts.insert(p);}
  assert(colors.size()==6);o.tachColor=0;
  std::vector<unsigned char> good=tachBitmapV2Wide(f,o);o.nowMs=1301;
  std::vector<unsigned char> stale=tachBitmapV2Wide(f,o);assert(stale!=good);o.performanceValidated=o.gearValidated=false;assert(tachBitmapV2Wide(f,o)==stale);
  o.performanceValidated=o.gearValidated=true;o.nowMs=1000;
  std::set<std::vector<unsigned char> > gears;for(int gear=-1;gear<=6;++gear){o.gear.value=gear;gears.insert(tachBitmapV2Wide(f,o));}assert(gears.size()==8);o.gear.value=4;
  f.shiftLights=5;o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;o.nowMs=1000;
  std::vector<unsigned char> on=tachBitmapV2Wide(f,o);o.nowMs=1125;std::vector<unsigned char> off=tachBitmapV2Wide(f,o);assert(on!=off);
  o.shiftEnabled=false;assert(tachBitmapV2Wide(f,o)!=on);o.shiftEnabled=true;o.shiftMode=V2WideOptions::Steady;o.nowMs=1000;f.shiftLights=0;
  for(unsigned rpm=1000;rpm<=7000;rpm+=1000){o.shiftRpm=rpm;f.rpm=rpm;assert(tachBitmapV2Wide(f,o).size()==33120);}
  o.shiftRpm=6500;f.rpm=4250;
  f.visible=false;black(tachBitmapV2Wide(f,o));f.visible=true;f.rpm=8000;black(tachBitmapV2Wide(f,o));f.rpm=4250;
 }
 assert(layouts.size()==3);
 char dir[]="/tmp/v23-preferences-XXXXXX";assert(mkdtemp(dir));std::string root=dir,style=root+"/style",color=root+"/color";
 setenv("SUPRA_V23_STYLE_FILE",style.c_str(),1);setenv("SUPRA_V23_COLOR_FILE",color.c_str(),1);
 V22FramePreferences prefs;prefs.refresh(1000);assert(prefs.style==Wave&&prefs.color==Cyan);
 assert(writeDashboardChoice(style.c_str(),1,3,3));assert(writeDashboardChoice(color.c_str(),0,5,5));prefs.refresh(1099);assert(prefs.style==Wave);prefs.refresh(1100);assert(prefs.style==Orbit&&prefs.color==Violet);
 V22FramePreferences restarted;restarted.refresh(2000);assert(restarted.style==Orbit&&restarted.color==Violet);
 FILE* bad=fopen(style.c_str(),"w");assert(bad);fputs("9\n",bad);fclose(bad);prefs.refresh(1200);assert(prefs.style==Orbit);assert(!writeDashboardChoice(style.c_str(),1,3,1));
 unlink(style.c_str());assert(!symlink("/dev/null",style.c_str()));prefs.refresh(1300);assert(prefs.style==Orbit);assert(!writeDashboardChoice(style.c_str(),1,3,1));unlink(style.c_str());
 assert(!writeDashboardChoice(style.c_str(),1,3,4));assert(!writeDashboardChoice(color.c_str(),0,5,6));
 unlink(color.c_str());assert(!rmdir(dir));puts("Three layouts, six colors, eight gears, stale data, flash/disable, persisted choices and invalid-file controls passed");
}
