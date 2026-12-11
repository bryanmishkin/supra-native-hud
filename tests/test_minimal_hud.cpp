#include "minimal_hud.hpp"
#include "dashboard_style_preference.hpp"
#include "v22_shift_trigger.hpp"
#include <cassert>
#include <cstdio>
#include <fstream>
#include <limits>
#include <set>
using namespace supra;
typedef std::vector<unsigned char> Pixels;
static bool black(const Pixels& p){assert(p.size()==230*36*4);for(unsigned n=0;n<p.size();++n){if(n%4==3)assert(p[n]==255);else if(p[n])return false;}return true;}
static bool lit(const Pixels& p,unsigned x,unsigned y){unsigned n=4*(y*230+x);return p[n]||p[n+1]||p[n+2];}
static void save(const char* root,const char* name,const Pixels& p){if(!root)return;std::ofstream f((std::string(root)+"/"+name+".bgra").c_str(),std::ios::binary);assert(f);f.write((const char*)&p[0],p.size());assert(f);}
static Pixels render(const Frame& f,const V2WideOptions& o,const Sample& s,const MinimalOptions& m){MinimalSpeedAlert alert;return minimalHudBitmap(f,o,s,m,alert);}
static void equalExceptLamp(const Pixels& a,const Pixels& b,int top){for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x)if(x<110||x>=120||int(y)<top||int(y)>=top+10)for(unsigned k=0;k<4;++k)assert(a[4*(y*230+x)+k]==b[4*(y*230+x)+k]);}
int main(int argc,char** argv){
 assert(argc<=2);const char* out=argc==2?argv[1]:0;
 Frame f;f.visible=true;f.rpm=6500;f.sampleAt=1000;V2WideOptions o;o.nowMs=1000;o.tachColor=White;o.dashboardStyle=Wave;
 Sample speed;speed.valid=true;speed.at=1000;speed.value=72;speed.factoryDiagnostics=true;
 MinimalOptions m;assert(m.mode==FullDashboard&&!m.speedQualified&&!m.speedAlertEnabled);
 // Default optional feature has no effect on existing layouts or colors.
 for(unsigned style=1;style<=4;++style)for(unsigned color=0;color<13;++color){o.dashboardStyle=style;o.tachColor=color;assert(render(f,o,speed,m)==tachBitmapV2Wide(f,o));}
 o.dashboardStyle=Wave;o.tachColor=White;V22ShiftTrigger trigger;trigger.apply(f,6500,true,o.nowMs);assert(f.shiftLights==5);
 m.mode=ShiftCueOnly;Pixels cue=render(f,o,speed,m);unsigned count=0;
 for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x)if(lit(cue,x,y)){++count;assert(x>=110&&x<120&&y>=13&&y<23);}assert(count==100);save(out,"shift-cue-on",cue);
 f.shiftLights=0;assert(black(render(f,o,speed,m)));save(out,"shift-cue-off",render(f,o,speed,m));f.shiftLights=5;
 o.shiftEnabled=false;assert(black(render(f,o,speed,m)));o.shiftEnabled=true;
 o.nowMs=1301;assert(black(render(f,o,speed,m)));o.nowMs=999;assert(black(render(f,o,speed,m)));o.nowMs=1000;
 o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;
 o.nowMs=1125;assert(black(render(f,o,speed,m)));o.nowMs=1250;assert(render(f,o,speed,m)==cue);o.nowMs=1000;o.shiftMode=V2WideOptions::Steady;
 m.mode=ShiftCueTach;std::set<Pixels> layouts;
 for(unsigned style=1;style<=4;style+=3){m.tachStyle=style;
  for(unsigned rpm=0;rpm<=7000;rpm+=500){f.rpm=rpm;
   V2WideOptions base=o;base.dashboardStyle=style;base.shiftEnabled=false;
   Pixels native=tachBitmapV2Wide(f,base);o.shiftEnabled=false;Pixels minimal=render(f,o,speed,m);
   int x0=0,x1=style==4?230:210,y0=style==4?10:0,y1=style==4?36:10,dx=style==4?0:10,dy=style==4?0:26;
   Pixels expected(230*36*4,0);for(unsigned n=3;n<expected.size();n+=4)expected[n]=255;
   for(int y=y0;y<y1;++y)for(int x=x0;x<x1;++x)for(unsigned k=0;k<4;++k)expected[4*((y+dy)*230+x+dx)+k]=native[4*(y*230+x)+k];
   if(style==1)assert(minimal==expected);
   else {
    // Extra coverage samples change only edge shades. A pixel surrounded by
    // one flat color must retain that color; footprint/shape are not redesigned.
    unsigned long oldEnergy=0,newEnergy=0;
    for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x){
     unsigned at=4*(y*230+x);for(unsigned k=0;k<3;++k){oldEnergy+=expected[at+k];newEnergy+=minimal[at+k];}
     if(x==0||x==229||y==0||y==35)continue;
     bool flat=true;for(int dy=-1;dy<=1;++dy)for(int dx=-1;dx<=1;++dx)for(unsigned k=0;k<3;++k)if(expected[4*((y+dy)*230+x+dx)+k]!=expected[at+k])flat=false;
     if(flat)for(unsigned k=0;k<3;++k)assert(minimal[at+k]==expected[at+k]);
    }
    assert(oldEnergy&&newEnergy*100>=oldEnergy*98&&newEnergy*100<=oldEnergy*102);
   }
   o.shiftEnabled=true;Pixels on=render(f,o,speed,m);equalExceptLamp(minimal,on,3);
   for(unsigned y=13;y<18;++y)for(unsigned x=110;x<120;++x)assert(!lit(on,x,y));
   for(unsigned y=0;y<3;++y)for(unsigned x=0;x<230;++x)assert(!lit(on,x,y));
   // Shifting at a different threshold never rescales the existing bars.
   o.shiftEnabled=false;for(unsigned threshold=1000;threshold<=7000;threshold+=100){o.shiftRpm=threshold;assert(render(f,o,speed,m)==minimal);}o.shiftEnabled=true;
  }
  f.rpm=6500;Pixels p=render(f,o,speed,m);layouts.insert(p);save(out,style==4?"shift-tach-ramp":"shift-tach-wave",p);
  f.shiftLights=0;save(out,style==4?"tach-ramp-no-cue":"tach-wave-no-cue",render(f,o,speed,m));f.shiftLights=5;
 }
 assert(layouts.size()==2);
 // Use the exact validated Ramp gear artwork, without moving/scaling the tach.
 // Neutral, reverse and all six gears differ; expired/unqualified/invalid
 // values return the ordinary Ramp dash, never a retained old gear.
 m.mode=ShiftCueTach;m.tachStyle=4;o.gearValidated=true;o.gear.valid=true;o.gear.at=1000;o.gear.factoryDiagnostics=true;
 std::set<Pixels> gears;
 for(int gear=-1;gear<=6;++gear){o.gear.value=gear;Pixels p=render(f,o,speed,m);gears.insert(p);
  V2WideOptions reference=o;reference.dashboardStyle=Ramp;Pixels full=tachBitmapV2Wide(f,reference);
  for(unsigned y=10;y<36;++y)for(unsigned x=0;x<35;++x)for(unsigned k=0;k<4;++k)assert(p[4*(y*230+x)+k]==full[4*(y*230+x)+k]);
  if(gear==3)save(out,"shift-tach-ramp-gear-3",p);
 }
 assert(gears.size()==8);o.gear.valid=false;Pixels unavailable=render(f,o,speed,m);o.gear.valid=true;
 o.gear.at=599;assert(render(f,o,speed,m)==unavailable);o.gear.at=1001;assert(render(f,o,speed,m)==unavailable);o.gear.at=1000;
 o.gear.value=7;assert(render(f,o,speed,m)==unavailable);o.gear.value=3.5;assert(render(f,o,speed,m)==unavailable);o.gear.value=3;
 o.gearValidated=false;assert(render(f,o,speed,m)==unavailable);o.gearValidated=true;
 m.mode=ShiftCueOnly;assert(render(f,o,speed,m)==cue);m.mode=SpeedOnly;
 assert(black(render(f,o,speed,m)));m.speedQualified=true;
 Pixels number=render(f,o,speed,m);assert(!black(number));save(out,"speed-only",number);
 std::set<Pixels> speeds;
 for(unsigned value=0;value<=159;++value){
  speed.value=value;Pixels p=render(f,o,speed,m);assert(!black(p));speeds.insert(p);
  for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x)if(lit(p,x,y))assert(y>=3&&y<33);
  if(value<10||value==159){char name[24];snprintf(name,sizeof(name),"speed-glyph-%u",value);save(out,name,p);}
 }
 assert(speeds.size()==160);speed.value=72;
 o.nowMs=1600;assert(render(f,o,speed,m)==number);o.nowMs=1601;assert(black(render(f,o,speed,m)));o.nowMs=999;assert(black(render(f,o,speed,m)));o.nowMs=1000;
 speed.valid=false;assert(black(render(f,o,speed,m)));speed.valid=true;
 const double invalid[]={-1,160,std::numeric_limits<double>::quiet_NaN(),std::numeric_limits<double>::infinity()};for(unsigned i=0;i<4;++i){speed.value=invalid[i];assert(black(render(f,o,speed,m)));}speed.value=72;
 for(unsigned color=0;color<13;++color){m.speedColor=color;assert(!black(render(f,o,speed,m)));}m.speedColor=1;
 m.brightness=0;assert(black(render(f,o,speed,m)));m.brightness=101;assert(black(render(f,o,speed,m)));m.brightness=100;
 // Opt-in and true crossing. Starting already above threshold never flashes.
 m.mode=SpeedAlert;MinimalSpeedAlert alert;
 assert(!alert.update(speed,m,1000));m.speedAlertEnabled=true;assert(!alert.update(speed,m,1000));
 speed.value=65;speed.at=1100;assert(!alert.update(speed,m,1100));speed.value=72;speed.at=1200;assert(alert.update(speed,m,1200));
 o.nowMs=1200;Pixels amber=minimalHudBitmap(f,o,speed,m,alert);assert(amber!=number);save(out,"speed-alert-amber",amber);
 // Alert changes only color; the same digits remain visible in every phase.
 for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x)assert(lit(amber,x,y)==lit(number,x,y));
 unsigned transitions=0;bool prior=true;
 for(unsigned dt=50;dt<=2500;dt+=50){speed.at=1200+dt;bool on=alert.update(speed,m,speed.at);if(on!=prior)++transitions;prior=on;if(dt>=2000)assert(!on);}
 assert(transitions==3);assert(!prior);
 // Jitter between69 and71 never rearms;67 does. Repeated draws do not refresh a sample.
 for(unsigned i=0;i<10;++i){speed.value=i%2?71:69;speed.at+=50;assert(!alert.update(speed,m,speed.at));}
 speed.value=67;speed.at+=50;assert(!alert.update(speed,m,speed.at));speed.value=72;speed.at+=50;assert(alert.update(speed,m,speed.at));
 assert(!alert.update(speed,m,speed.at+601));speed.at+=700;assert(!alert.update(speed,m,speed.at));
 speed.value=65;speed.at+=50;assert(!alert.update(speed,m,speed.at));speed.value=72;speed.at+=50;assert(alert.update(speed,m,speed.at));assert(!alert.update(speed,m,speed.at-1));
 m.flashHalfMs=100;assert(!alert.update(speed,m,speed.at));m.flashHalfMs=500;
 m.speedAlertEnabled=false;assert(!alert.update(speed,m,speed.at));m.speedAlertEnabled=true;
 speed.value=65;speed.at+=50;assert(!alert.update(speed,m,speed.at));speed.value=72;speed.at+=50;assert(alert.update(speed,m,speed.at));
 m.thresholdMph=60;assert(!alert.update(speed,m,speed.at));m.thresholdMph=70;m.alertColor=6;speed.value=65;speed.at+=50;alert.update(speed,m,speed.at);speed.value=72;speed.at+=50;o.nowMs=speed.at;
 save(out,"speed-alert-red",minimalHudBitmap(f,o,speed,m,alert));
 for(unsigned mode=1;mode<=4;++mode){m.mode=mode;f.visible=false;assert(black(render(f,o,speed,m)));}f.visible=true;
 puts("Minimal prototype: unchanged default layouts;100-pixel detached cue; preserved tach contour with refined edge coverage; hidden stale/unqualified values; bounded opt-in speed crossing/hysteresis/cadence; colors/brightness; factory visibility suppression passed. Host pixels and simulated telemetry only.");
}
