// Native230x36 implementations of the saved Wave/Converge/Orbit design brief.
// Included inside wide_v2; all data retain the production freshness gates.
namespace {
bool v23Gear(const V2WideOptions& o,char* text){
 const Sample& g=o.gear;
 const bool valid=o.gearValidated&&g.valid&&o.nowMs>=g.at&&o.nowMs-g.at<=(o.gear.factoryDiagnostics?400U:300U)&&g.value>=-1&&g.value<=6&&g.value==int(g.value);
 text[0]=valid?(g.value==-1?'R':g.value==0?'N':char('0'+int(g.value))):'-';text[1]=0;
 return valid;
}
struct V23Values {
 char text[5][16];bool valid[5];const char* labels[5];
 V23Values(const Frame& f,const V2WideOptions& o){
  const char* names[]={"RPM","PSI","HP","TQ","GEAR"};for(unsigned i=0;i<5;++i)labels[i]=names[i];
  valid[0]=true;snprintf(text[0],16,"%.0f",f.rpm);
  valid[1]=f.boostVisible&&f.boostPsi>=-30&&f.boostPsi<=60;
  if(valid[1])snprintf(text[1],16,"%.1f",f.boostPsi);else strcpy(text[1],"--.-");
  const Sample a[]={o.horsepower,o.torqueLbFt};
  for(unsigned i=0;i<2;++i){valid[i+2]=o.performanceValidated&&a[i].valid&&o.nowMs>=a[i].at&&o.nowMs-a[i].at<=300&&a[i].value>=0&&a[i].value<=2000;
   if(valid[i+2])snprintf(text[i+2],16,"%.0f",a[i].value);else strcpy(text[i+2],"---");}
  valid[4]=v23Gear(o,text[4]);
#ifdef SUPRA_V24
  char original[5][16];bool accepted[5];memcpy(original,text,sizeof(text));memcpy(accepted,valid,sizeof(valid));
  for(unsigned i=0;i<5;++i){unsigned id=o.metricSlots[i];if(id>=MetricCount)id=i;
   labels[i]=metricDefinition(id).label;
   if(id<MetricOil){strcpy(text[i],original[id]);valid[i]=accepted[id];}
   else{const Sample& a=o.extra.samples[id-MetricOil];
    valid[i]=a.valid&&o.nowMs>=a.at&&o.nowMs-a.at<=metricFreshnessMs(id,id==MetricBoost?o.factoryDiagnostics:id==MetricGear?o.gear.factoryDiagnostics:o.extra.samples[id>=MetricOil&&id<MetricCount?id-MetricOil:0].factoryDiagnostics);
    double lo=0,hi=0;if(id==MetricOil||id==MetricCoolant){lo=-40;hi=419;}else if(id==MetricVoltage)hi=65.535;else if(id==MetricSpeed)hi=159;else hi=255;
    valid[i]=valid[i]&&a.value>=lo&&a.value<=hi;
    if(valid[i])snprintf(text[i],16,id==MetricVoltage?"%.1f":"%.0f",a.value);else strcpy(text[i],"---");
   }
  }
#endif
 }
 void draw(std::vector<unsigned char>& p,unsigned i,int x,int y,int sx,int sy)const {
#ifdef SUPRA_V24
  int width=(int)strlen(text[i])*4-1,available=42;
  if(x==18)available=20;else if(x==115&&y==9)available=27;else if(x==85)available=88;else if(x==41||x==181)available=58;else if(x==169)available=76;
  while(sx>1&&width*sx>available)--sx;
#endif
  textV2(p,text[i],x,y,sx,sy,valid[i]?255:90,false);}
};
const unsigned char v23Colors[][3]={{90,210,255},{235,240,255},{80,145,255},{70,245,150},{255,170,55},{205,120,255},{255,70,70},{255,115,40},{255,235,65},{255,150,200},{245,70,245},{40,220,190},{170,225,255}};
unsigned v23SegmentColor(const V2WideOptions& o,unsigned segment){
 // Last six of24 segments retain the original three two-segment warning
 // bands. Their location depends on tach maximum, never the shift setting.
 if(segment>=18){unsigned band=(segment-18)/2;if(band>2)band=2;
  static const unsigned defaults[]={4,7,6};unsigned c=o.warningColors[band];return c<13?c:defaults[band];}
#ifdef SUPRA_V24
 return o.tachColor<13?o.tachColor:0;
#else
 return o.tachColor<6?o.tachColor:0;
#endif
}
void v23Bar(std::vector<unsigned char>& p,double x,double y,double w,double h,unsigned color,bool lit,bool shift){
 const unsigned char* c=v23Colors[color<sizeof(v23Colors)/sizeof(v23Colors[0])?color:0];
 unsigned r=shift?255:c[0],g=shift?90:c[1],b=shift?0:c[2];
 if(!lit){r/=7;g/=7;b/=7;}
 roundedV2(p,x,y,w,h,.8,(unsigned char)r,(unsigned char)g,(unsigned char)b);
}
// Arc geometry is sampled only once. Each pixel stores the segment and coverage;
// changing RPM/color needs no trigonometry and adds only2592 bytes of cache.
struct V23Arc {
 unsigned char segment[36][36],coverage[36][36];
 V23Arc(){
  for(unsigned y=0;y<36;++y)for(unsigned x=0;x<36;++x){
   unsigned hits=0,chosen=0;
   for(unsigned sy=0;sy<4;++sy)for(unsigned sx=0;sx<4;++sx){
    double dx=x+(sx+.5)/4-18,dy=y+(sy+.5)/4-17;
    double radius=dx*dx+dy*dy,angle=atan2(dy,dx)*180/3.141592653589793;
    if(angle<135)angle+=360;
    double pos=(angle-135)/270*24;
    if(radius>=13*13&&radius<=16*16&&pos>=0&&pos<24&&pos-int(pos)<.78){++hits;chosen=(unsigned)pos;}
   }
   segment[y][x]=(unsigned char)chosen;coverage[y][x]=(unsigned char)hits;
  }
 }
 void draw(std::vector<unsigned char>& p,unsigned count,const V2WideOptions& o,bool shift)const{
  for(unsigned y=0;y<36;++y)for(unsigned x=0;x<36;++x){
   unsigned hit=coverage[y][x];if(!hit)continue;bool lit=segment[y][x]<count;
   const unsigned char* c=v23Colors[v23SegmentColor(o,segment[y][x])];
   unsigned r=shift?255:c[0],g=shift?90:c[1],b=shift?0:c[2];if(!lit){r/=7;g/=7;b/=7;}
   unsigned n=4*(y*W+x);p[n]=(b*hit+8)/16;p[n+1]=(g*hit+8)/16;p[n+2]=(r*hit+8)/16;
  }
 }
};
#ifdef SUPRA_V24
#include "ramp_bitmap.inc"
#endif
std::vector<unsigned char> renderV23(const Frame& f,const V2WideOptions& o){
 std::vector<unsigned char> p(W*H*4,0);for(unsigned i=3;i<p.size();i+=4)p[i]=255;
 if(!f.visible||!(f.rpm>=0&&f.rpm<=7700))return p;
 // Full-scale RPM comes from the same core configuration as the tach. Moving
 // the shift-light threshold must never stretch or truncate the RPM scale.
 if(o.tachMaxRpm<1000||o.tachMaxRpm>20000)return p;
 unsigned count=(unsigned)(f.rpm*24/o.tachMaxRpm);if(count>24)count=24;
 bool on=o.shiftEnabled&&f.shiftLights>=5&&(o.shiftMode==V2WideOptions::Steady||!o.shiftPhaseValid||o.nowMs<o.shiftOnsetMs||((o.nowMs-o.shiftOnsetMs)/125)%2==0);
#ifdef SUPRA_V24
 if(o.dashboardStyle==4){renderRamp(p,o,count,on);return p;}
#endif
 const V23Values v(f,o);
 if(o.dashboardStyle==2){
  for(unsigned i=0;i<12;++i){bool lit=(i+1)*2<=count;double top=1+(11-i)*.35;
   v23Bar(p,2+i*7.8,top,6,7-top,v23SegmentColor(o,2*i),lit,false);
   v23Bar(p,222-i*7.8,top,6,7-top,v23SegmentColor(o,2*i+1),lit,false);}
  v.draw(p,0,41,11,3,2);textV2(p,v.labels[0],83,14,1,1,150,false);
  v.draw(p,1,181,11,2,2);textV2(p,v.labels[1],219,14,1,1,150,false);
  v.draw(p,2,41,26,2,2);textV2(p,v.labels[2],83,29,1,1,150,false);
  v.draw(p,3,181,26,2,2);textV2(p,v.labels[3],219,29,1,1,150,false);
  v.draw(p,4,115,9,5,4);textV2(p,v.labels[4],115,31,1,1,150,false);
  if(o.shiftEnabled){for(unsigned side=0;side<2;++side){int x=side?130:97;
   roundedV2(p,x,8,3,22,.8,on?255:30,on?90:12,0);
   roundedV2(p,side?126:97,8,7,2,.6,on?255:30,on?90:12,0);
   roundedV2(p,side?126:97,28,7,2,.6,on?255:30,on?90:12,0);}}
 }else if(o.dashboardStyle==3){
  static const V23Arc arc;arc.draw(p,count,o,on);
  v.draw(p,4,18,9,3,3);textV2(p,v.labels[4],18,29,1,1,130,false);
  v.draw(p,0,85,4,4,4);textV2(p,v.labels[0],85,29,1,1,150,false);
  v.draw(p,1,169,1,3,3);textV2(p,v.labels[1],220,7,1,1,150,false);
#ifdef SUPRA_V24
  v.draw(p,2,151,19,2,2);textV2(p,v.labels[2],151,30,1,1,150,false);
  v.draw(p,3,205,19,2,2);textV2(p,v.labels[3],205,30,1,1,150,false);
#else
  v.draw(p,2,151,21,2,2);textV2(p,v.labels[2],151,32,1,1,150,false);
  v.draw(p,3,205,21,2,2);textV2(p,v.labels[3],205,32,1,1,150,false);
#endif
 }else{
  for(unsigned i=0;i<24;++i){double t=i/23.0,top=7*(1-t*t*(3-2*t));
   v23Bar(p,2+8.6*i,top,7,10-top,v23SegmentColor(o,i),i<count,false);}
  if(o.shiftEnabled)roundedV2(p,215,1,14,7,1.5,on?255:30,on?90:12,0);
  const int centers[]={23,69,115,161,207};
  for(unsigned i=0;i<5;++i){v.draw(p,i,centers[i],13,i==4?3:2,3);textV2(p,v.labels[i],centers[i],30,1,1,150,false);if(i)colorRect(p,46*i,14,1,13,30,30,30);}
 }
 return p;
}
}
