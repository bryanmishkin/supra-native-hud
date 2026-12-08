#include "tach_bitmap.hpp"
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>
#include <unistd.h>
using namespace supra;

static Frame frame() {
 Frame f;f.visible=true;f.rpm=4250;f.boostVisible=true;f.boostPsi=12.4;return f;
}
static V2WideOptions options() {
 V2WideOptions o;o.nowMs=1000;o.performanceValidated=o.gearValidated=true;
 o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
 o.gear.value=4;o.horsepower.value=320;o.torqueLbFt.value=390;
 o.gear.at=o.horsepower.at=o.torqueLbFt.at=1000;return o;
}
static std::vector<std::vector<unsigned char> > legacyFrames() {
 std::vector<std::vector<unsigned char> > frames;
 for(unsigned style=1;style<=3;++style) {
  for(unsigned color=0;color<6;++color)for(int gear=-1;gear<=6;++gear) {
   Frame f=frame();V2WideOptions o=options();o.dashboardStyle=style;o.tachColor=color;o.gear.value=gear;
   frames.push_back(tachBitmapV2Wide(f,o));
  }
  for(unsigned state=0;state<6;++state) {
   Frame f=frame();V2WideOptions o=options();o.dashboardStyle=style;
   if(state==0)o.nowMs=1301;
   if(state==1)f.boostVisible=false;
   if(state==2){f.shiftLights=5;o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;}
   if(state==3){f.shiftLights=5;o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;o.nowMs=1125;}
   if(state==4)f.visible=false;
   if(state==5)f.rpm=8000;
   frames.push_back(tachBitmapV2Wide(f,o));
  }
 }
 return frames;
}
static void legacyCheck(const char* path,bool capture) {
 std::vector<std::vector<unsigned char> > frames=legacyFrames();
 assert(frames.size()==162);
 if(capture) {
  assert(access(path,F_OK)!=0);
  std::ofstream out(path,std::ios::binary);assert(out);
  for(unsigned i=0;i<frames.size();++i){assert(frames[i].size()==33120);out.write((const char*)&frames[i][0],frames[i].size());}
  out.close();assert(out);std::cout<<"Captured 162 complete legacy frames\n";
 }else {
  std::ifstream in(path,std::ios::binary);assert(in);
  for(unsigned i=0;i<frames.size();++i){std::vector<unsigned char> expected(33120);in.read((char*)&expected[0],expected.size());assert(in);assert(expected==frames[i]);}
  assert(in.get()==std::char_traits<char>::eof());
  std::cout<<"162 complete legacy frames remain byte-identical\n";
 }
}
struct Box {int x,y,w,h;bool contains(int px,int py)const{return px>=x&&px<x+w&&py>=y&&py<y+h;}};
struct Slot {Box value,label;int sx,sy;};
// Contract rectangles are disjoint from the tach/shift art. They deliberately
// include no access to the renderer's private geometry or drawing helpers.
static Slot slot(unsigned style,unsigned i) {
 if(style==1){Slot s={{int(46*i+1),13,44,15},{int(46*i+1),30,44,5},i==4?3:2,3};return s;}
 if(style==2){
  if(i==4){Slot s={{104,9,22,20},{96,31,38,5},5,4};return s;}
  int x=i%2?136:2,y=i>=2?25:10;Slot s={{x,y,56,10},{x+60,y+2,32,5},3,2};return s;
 }
 if(i==0){Slot s={{38,3,90,20},{38,29,90,5},4,4};return s;}
 if(i==1){Slot s={{134,1,60,15},{197,6,31,5},3,3};return s;}
 if(i==4){Slot s={{7,12,22,10},{9,29,19,5},3,2};return s;}
 int x=i==2?134:183;Slot s={{x,20,45,10},{x,31,45,5},2,2};return s;
}
static bool samePixel(const std::vector<unsigned char>& a,const std::vector<unsigned char>& b,unsigned i){return !memcmp(&a[4*i],&b[4*i],4);}
static unsigned intensity(const std::vector<unsigned char>& a,int x,int y){assert(x>=0&&x<230&&y>=0&&y<36);unsigned n=4*(y*230+x);return a[n]+a[n+1]+a[n+2];}
static void isolated(const std::vector<unsigned char>& empty,const std::vector<unsigned char>& p,const Slot& s) {
 assert(empty.size()==33120&&p.size()==33120);unsigned changes=0;
 for(unsigned i=0;i<230*36;++i){assert(p[4*i+3]==255);if(!samePixel(empty,p,i)){++changes;assert(s.value.contains(i%230,i/230)||s.label.contains(i%230,i/230));assert(intensity(empty,i%230,i/230)==0);}}
 assert(changes>0);
}
static void lettersVisible(const std::vector<unsigned char>& p,const char* text,const Box& box,int sx,int sy) {
 const unsigned length=strlen(text);assert(length>0);int width=int(4*length-1)*sx;
 assert(width<=box.w&&5*sy<=box.h);
 int x=box.x+box.w/2-width/2,y=box.y+(box.h-5*sy)/2;
 for(unsigned i=0;i<length;++i) {
  unsigned lit=0;
  const int characterX=x+static_cast<int>(i)*4*sx;
  for(int yy=y;yy<y+5*sy;++yy)for(int xx=characterX;xx<characterX+3*sx;++xx)if(intensity(p,xx,yy))++lit;
  if(text[i]==' ')assert(lit==0);else {if(!lit)fprintf(stderr,"Missing visible character %c at index %u in %s; box %d,%d,%d,%d scale %d,%d\n",text[i],i,text,box.x,box.y,box.w,box.h,sx,sy);assert(lit>0);}
 }
}
static void readable(const std::vector<unsigned char>& p,const MetricDisplayValue& m,const Slot& s) {
 lettersVisible(p,m.label,s.label,1,1);
 unsigned length=strlen(m.text);int sx=s.sx;
 if(int(4*length-1)*sx>s.value.w)sx=s.value.w/int(4*length-1);
 assert(sx>=1);lettersVisible(p,m.text,s.value,sx,s.sy);
}
static MetricDisplayValue metric(const char* label,const char* text,bool valid=true) {
 MetricDisplayValue m;m.enabled=true;m.valid=valid;
 assert(strlen(label)<sizeof(m.label)&&strlen(text)<sizeof(m.text));strcpy(m.label,label);strcpy(m.text,text);return m;
}
static void writePixels(const std::vector<unsigned char>& p,const char* directory,unsigned style,unsigned set) {
 if(!directory)return;char suffix[80];snprintf(suffix,sizeof(suffix),"/metrics-style%u-set%u.bgra",style,set);
 std::string path=std::string(directory)+suffix;assert(access(path.c_str(),F_OK)!=0);
 std::ofstream out(path.c_str(),std::ios::binary);assert(out);out.write((const char*)&p[0],p.size());out.close();assert(out);
}
static void metricChecks(const char* directory) {
 const char* labels[]={"RPM","B PSI","HP","TQ","GEAR","CLT C","KPH","OIL C","VOLT","A KPA"};
 const char* values[][2]={{"4250","7700"},{"12.4","-30.0"},{"320","2000"},{"390","2000"},{"N","R"},{"96","-40"},{"0","255"},{"103","215"},{"14.84","65.54"},{"99","255"}};
 unsigned combinations=0,errors=0,compositions=0;
 for(unsigned style=1;style<=3;++style) {
  Frame f=frame();V2WideOptions emptyOptions=options();emptyOptions.dashboardStyle=style;assert(!emptyOptions.metricSlotsEnabled);emptyOptions.metricSlotsEnabled=true;
  const std::vector<unsigned char> empty=tachBitmapV2Wide(f,emptyOptions);
  for(unsigned position=0;position<5;++position) {
   const Slot s=slot(style,position);
   for(unsigned kind=0;kind<10;++kind)for(unsigned extreme=0;extreme<2;++extreme) {
    V2WideOptions o=emptyOptions;o.metricSlots[position]=metric(labels[kind],values[kind][extreme]);
    std::vector<unsigned char> p=tachBitmapV2Wide(f,o);isolated(empty,p,s);readable(p,o.metricSlots[position],s);++combinations;
    o.metricSlots[position].enabled=false;assert(tachBitmapV2Wide(f,o)==empty);
   }
   V2WideOptions invalid=emptyOptions;invalid.metricSlots[position]=metric("OIL C","103",false);
   std::vector<unsigned char> unavailable=tachBitmapV2Wide(f,invalid);isolated(empty,unavailable,s);
   lettersVisible(unavailable,"OIL C",s.label,1,1);
   V2WideOptions error=invalid;error.metricSlots[position]=metric("OIL C","",true);assert(tachBitmapV2Wide(f,error)==unavailable);++errors;
   error.metricSlots[position]=metric("OIL C","   ",true);assert(tachBitmapV2Wide(f,error)==unavailable);++errors;
   error.metricSlots[position]=metric("OIL C","@",true);assert(tachBitmapV2Wide(f,error)==unavailable);++errors;
   memset(error.metricSlots[position].text,'1',sizeof(error.metricSlots[position].text));assert(tachBitmapV2Wide(f,error)==unavailable);++errors;
   error.metricSlots[position]=metric("OIL C","-123456789.1234",true);
   if(59>s.value.w){assert(tachBitmapV2Wide(f,error)==unavailable);++errors;}else readable(tachBitmapV2Wide(f,error),error.metricSlots[position],s);
   V2WideOptions badLabel=emptyOptions;badLabel.metricSlots[position]=metric("ERR","--",false);
   const std::vector<unsigned char> badLabelExpected=tachBitmapV2Wide(f,badLabel);
   error.metricSlots[position]=metric("BAD@","103");assert(tachBitmapV2Wide(f,error)==badLabelExpected);++errors;
   memset(error.metricSlots[position].label,'A',sizeof(error.metricSlots[position].label));assert(tachBitmapV2Wide(f,error)==badLabelExpected);++errors;
   error.metricSlots[position]=metric("OVERFLOW","103");
   if(31>s.label.w){assert(tachBitmapV2Wide(f,error)==badLabelExpected);++errors;}else readable(tachBitmapV2Wide(f,error),error.metricSlots[position],s);
   // Every current unit abbreviation is visible, including the newly added
   // B,C,K,O,V glyphs and explicit spaces in compact labels.
   const char* unitLabels[]={"B KPA","B BAR","CLT F","MPH","OIL F","A PSI","A BAR","VOLT","KM/H"};
   for(unsigned u=0;u<sizeof(unitLabels)/sizeof(*unitLabels);++u){error.metricSlots[position]=metric(unitLabels[u],"12.3");std::vector<unsigned char> p=tachBitmapV2Wide(f,error);isolated(empty,p,s);readable(p,error.metricSlots[position],s);}
  }
  for(unsigned set=0;set<2;++set) {
   V2WideOptions all=emptyOptions;std::vector<unsigned char> expected=empty;
   for(unsigned position=0;position<5;++position){unsigned kind=set*5+position;all.metricSlots[position]=metric(labels[kind],values[kind][0]);V2WideOptions one=emptyOptions;one.metricSlots[position]=all.metricSlots[position];std::vector<unsigned char> p=tachBitmapV2Wide(f,one);
    for(unsigned i=0;i<230*36;++i)if(!samePixel(empty,p,i)){assert(samePixel(expected,empty,i));memcpy(&expected[4*i],&p[4*i],4);}
   }
   const std::vector<unsigned char> together=tachBitmapV2Wide(f,all);assert(together==expected);++compositions;writePixels(together,directory,style,set);
   Frame shifted=f;shifted.shiftLights=5;std::vector<unsigned char> shiftedEmpty=tachBitmapV2Wide(shifted,emptyOptions),shiftedAll=tachBitmapV2Wide(shifted,all);
   for(unsigned i=0;i<230*36;++i)if(!samePixel(empty,shiftedEmpty,i)){assert(samePixel(together,empty,i));assert(samePixel(shiftedAll,shiftedEmpty,i));}
   Frame higher=f;higher.rpm=6500;std::vector<unsigned char> higherEmpty=tachBitmapV2Wide(higher,emptyOptions),higherAll=tachBitmapV2Wide(higher,all);
   for(unsigned i=0;i<230*36;++i)if(!samePixel(empty,higherEmpty,i)){assert(samePixel(together,empty,i));assert(samePixel(higherAll,higherEmpty,i));}
   all.metricSlotsEnabled=false;V2WideOptions legacy=options();legacy.dashboardStyle=style;assert(tachBitmapV2Wide(f,all)==tachBitmapV2Wide(f,legacy));
   all.metricSlotsEnabled=true;Frame hidden=f;hidden.visible=false;std::vector<unsigned char> p=tachBitmapV2Wide(hidden,all);for(unsigned i=0;i<p.size();++i)assert(p[i]==(i%4==3?255:0));
  }
 }
 assert(combinations==300&&compositions==6);
 std::cout<<combinations<<" metric/value/position/layout cases, 135 unit-label placements, "<<errors<<" invalid/overflow cases, "<<compositions<<" disjoint five-slot compositions passed; tach/shift and hidden-frame behavior preserved\n";
}
int main(int argc,char** argv) {
 assert(argc==3||argc==4);bool capture=!strcmp(argv[1],"--capture-baseline");assert(capture||!strcmp(argv[1],"--verify-baseline"));
 legacyCheck(argv[2],capture);if(!capture)metricChecks(argc==4?argv[3]:0);return 0;
}
