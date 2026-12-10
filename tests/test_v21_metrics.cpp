#include "tach_bitmap.hpp"
#include "v22_frame_preferences.hpp"
#include <cassert>
#include <cmath>
#include <set>
#include <fstream>
#include <limits>
using namespace supra;
int main(int argc,char** argv){
 assert(argc==2);char dir[]="/tmp/v21-metrics-XXXXXX";assert(mkdtemp(dir));std::string path=std::string(dir)+"/display",legacy=std::string(dir)+"/color";
 setenv("SUPRA_V24_DISPLAY_FILE",path.c_str(),1);setenv("SUPRA_V23_COLOR_FILE",legacy.c_str(),1);assert(writeDashboardChoice(legacy.c_str(),0,5,5));
 V22FramePreferences prefs;prefs.refresh(1000);assert(prefs.display.color==5&&prefs.display.slots[4]==MetricGear);
 DisplayProfile p;p.color=12;for(unsigned i=0;i<5;++i)p.slots[i]=i+5;
 assert(writeDisplayProfile(path.c_str(),p));prefs.refresh(1100);assert(prefs.display==p);
 V22FramePreferences restarted;restarted.refresh(2000);assert(restarted.display==p);
 unsigned saved=0;assert(readDashboardChoice(legacy.c_str(),0,5,saved)&&saved==5);
 std::string original=encodeDisplayProfile(p);FILE* file=fopen(path.c_str(),"w");assert(file);fputs("SUPRA-DISPLAY-21\ncolor=13\nslots=0,1,2,3,4\n",file);fclose(file);
 prefs.refresh(1200);assert(prefs.display==p);assert(!writeDisplayProfile(path.c_str(),p));unlink(path.c_str());assert(!symlink("/dev/null",path.c_str()));assert(!readDisplayProfile(path.c_str(),p));assert(!writeDisplayProfile(path.c_str(),p));unlink(path.c_str());
 const unsigned char pages[][6]={{0x41,0x00,0xbe,0x3e,0xa8,0x13},{0x41,0x20,0xa0,7,0xb0,0x11},{0x41,0x40,0xfe,0xd0,0x84,0x11}};
 StandardSupport support;assert(!support.accept(pages[1],6));for(unsigned i=0;i<3;++i)assert(support.accept(pages[i],6));assert(support.done());
 unsigned candidates[]={4,15,17,0x49,0x4a};for(unsigned i=0;i<5;++i)assert(support.supports(candidates[i]));assert(!support.supports(0x4b));
 StandardSupport stopped;unsigned char empty[]={0x41,0,0,0,0,0};assert(stopped.accept(empty,6)&&stopped.done()&&!stopped.accept(pages[1],6));
 const unsigned char replies[][4]={{0x41,0x5c,0x8f,0},{0x41,5,0x88,0},{0x41,0x42,0x39,0xf8},{0x41,0x0d,0,0},{0x41,0x33,0x63,0}};
 const double expected[]={217.4,204.8,14.840,0,99};
 Frame f;f.visible=true;f.rpm=4250;f.boostVisible=true;f.boostPsi=12.4;
 V2WideOptions o;o.nowMs=1000;o.performanceValidated=o.gearValidated=true;
 o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;o.gear.value=4;o.horsepower.value=320;o.torqueLbFt.value=390;o.gear.at=o.horsepower.at=o.torqueLbFt.at=1000;
 for(unsigned i=0;i<5;++i){Sample value;size_t n=i==2?4:3;assert(decodeStandardMetric(i+5,replies[i],n,1000,1025,value));assert(fabs(value.value-expected[i])<.0001);o.extra.samples[i]=value;
  assert(!decodeStandardMetric(i+5,replies[i],n-1,1000,1025,value)&&!value.valid);
  assert(!decodeStandardMetric(i+5,replies[i],n,1000,1101,value));assert(!decodeStandardMetric(i+5,replies[i],n,1000,999,value));}
 std::set<std::vector<unsigned char> > colors;
 for(unsigned layout=1;layout<=3;++layout){o.dashboardStyle=layout;
  for(unsigned i=0;i<5;++i)o.metricSlots[i]=i;
  std::vector<unsigned char> baseline=tachBitmapV2Wide(f,o);
  for(unsigned slot=0;slot<5;++slot)for(unsigned metric=0;metric<MetricCount;++metric){o.metricSlots[slot]=metric;std::vector<unsigned char> pixels=tachBitmapV2Wide(f,o);assert(pixels.size()==33120);
   if(metric!=slot)assert(pixels!=baseline);
   // Numeric choices do not alter the top tach/shift strip in Wave/Converge.
   if(layout<3)for(unsigned n=0;n<230*(layout==1?10:7)*4;++n)assert(pixels[n]==baseline[n]);
   for(unsigned n=3;n<pixels.size();n+=4)assert(pixels[n]==255);
   o.metricSlots[slot]=slot;
  }
  for(unsigned i=0;i<5;++i)o.metricSlots[i]=i+5;
  std::vector<unsigned char> pixels=tachBitmapV2Wide(f,o);std::ofstream out((std::string(argv[1])+"/layout-"+char('0'+layout)+".bgra").c_str(),std::ios::binary);out.write((const char*)&pixels[0],pixels.size());
  o.nowMs=3001;std::vector<unsigned char> stale=tachBitmapV2Wide(f,o);for(unsigned i=0;i<5;++i)o.extra.samples[i].valid=false;assert(tachBitmapV2Wide(f,o)==stale);
  for(unsigned i=0;i<5;++i)o.extra.samples[i].valid=true;o.nowMs=1000;
  f.visible=false;pixels=tachBitmapV2Wide(f,o);for(unsigned n=0;n<pixels.size();++n)assert(pixels[n]==(n%4==3?255:0));f.visible=true;
 }
 o.dashboardStyle=1;for(unsigned i=0;i<DisplayColors;++i){o.tachColor=i;colors.insert(tachBitmapV2Wide(f,o));}assert(colors.size()==DisplayColors);
 // Complete pixels: factory gear stays visible through400ms, expires at401,
 // and normal-transport gear retains300ms. No timestamp is advanced by hold.
 for(unsigned layout=1;layout<=3;++layout){o.dashboardStyle=layout;o.metricSlots[0]=MetricGear;o.gear.valid=true;o.gear.at=1000;o.nowMs=1301;o.factoryDiagnostics=true;o.gear.factoryDiagnostics=false;
  std::vector<unsigned char> unavailable=tachBitmapV2Wide(f,o);o.factoryDiagnostics=false;o.gear.factoryDiagnostics=true;
  assert(tachBitmapV2Wide(f,o)!=unavailable);o.nowMs=1400;assert(tachBitmapV2Wide(f,o)!=unavailable);
  o.nowMs=1401;assert(tachBitmapV2Wide(f,o)==unavailable);
 }
 o.nowMs=1000;o.factoryDiagnostics=false;o.dashboardStyle=1;
 o.metricSlots[0]=MetricSpeed;o.extra.samples[MetricSpeed-MetricOil].at=1000;o.extra.samples[MetricSpeed-MetricOil].valid=true;
 o.nowMs=1501;std::vector<unsigned char> noSpeed=tachBitmapV2Wide(f,o);o.extra.samples[MetricSpeed-MetricOil].factoryDiagnostics=true;
 assert(tachBitmapV2Wide(f,o)!=noSpeed);o.nowMs=1600;assert(tachBitmapV2Wide(f,o)!=noSpeed);
 o.nowMs=1601;assert(tachBitmapV2Wide(f,o)==noSpeed);o.nowMs=1000;o.factoryDiagnostics=false;
 f.shiftLights=5;std::vector<unsigned char> first=tachBitmapV2Wide(f,o);o.tachColor=0;std::vector<unsigned char> second=tachBitmapV2Wide(f,o);for(unsigned y=1;y<8;++y)for(unsigned x=215;x<230;++x)for(unsigned c=0;c<4;++c)assert(first[(y*230+x)*4+c]==second[(y*230+x)*4+c]);
 unlink(legacy.c_str());assert(!rmdir(dir));puts("150 slot/layout choices;13 colors; support pages; captured conversions; freshness; persistence; tach/shift independence passed");
}
