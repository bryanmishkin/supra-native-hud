// Native230x36 implementations of the saved Wave/Converge/Orbit design brief.
// Included inside wide_v2; all data retain the production freshness gates.
namespace {
struct V23Values {
 char text[5][16];bool valid[5];
 V23Values(const Frame& f,const V2WideOptions& o){
  valid[0]=true;snprintf(text[0],16,"%.0f",f.rpm);
  valid[1]=f.boostVisible&&f.boostPsi>=-30&&f.boostPsi<=60;
  if(valid[1])snprintf(text[1],16,"%.1f",f.boostPsi);else strcpy(text[1],"--.-");
  const Sample a[]={o.horsepower,o.torqueLbFt};
  for(unsigned i=0;i<2;++i){valid[i+2]=o.performanceValidated&&a[i].valid&&o.nowMs>=a[i].at&&o.nowMs-a[i].at<=300&&a[i].value>=0&&a[i].value<=2000;
   if(valid[i+2])snprintf(text[i+2],16,"%.0f",a[i].value);else strcpy(text[i+2],"---");}
  const Sample& g=o.gear;
  valid[4]=o.gearValidated&&g.valid&&o.nowMs>=g.at&&o.nowMs-g.at<=300&&g.value>=-1&&g.value<=6&&g.value==int(g.value);
  text[4][0]=valid[4]?(g.value==-1?'R':g.value==0?'N':char('0'+int(g.value))):'-';text[4][1]=0;
 }
 void draw(std::vector<unsigned char>& p,unsigned i,int x,int y,int sx,int sy)const {textV2(p,text[i],x,y,sx,sy,valid[i]?255:90,false);}
};
// The optional metric path uses bounded strings and disjoint text rectangles.
// A minimum-size value that cannot fit becomes explicitly unavailable. The
// renderer never clips a convincing number or silently drops an unknown glyph.
struct V23MetricBox {int x,y,w,h,sx,sy,lx,ly,lw;};
const V23MetricBox v23MetricBoxes[3][5]={
 {{1,13,44,15,2,3,1,30,44},{47,13,44,15,2,3,47,30,44},
  {93,13,44,15,2,3,93,30,44},{139,13,44,15,2,3,139,30,44},
  {185,13,44,15,3,3,185,30,44}},
 {{2,10,56,10,3,2,62,12,32},{136,10,56,10,3,2,196,12,32},
  {2,25,56,10,3,2,62,27,32},{136,25,56,10,3,2,196,27,32},
  {104,9,22,20,5,4,96,31,38}},
 {{38,3,90,20,4,4,38,29,90},{134,1,60,15,3,3,197,6,31},
  {134,20,45,10,2,2,134,31,45},{183,20,45,10,2,2,183,31,45},
  {7,12,22,10,3,2,9,29,19}}
};
unsigned v23MetricLength(const char* s,unsigned capacity,bool& ok) {
 bool visible=false;ok=false;
 for(unsigned i=0;i<capacity;++i) {
  const char c=s[i];
  if(!c){ok=visible;return i;}
  if(c==' ')continue;
  if(!((c>='0'&&c<='9')||(c>='A'&&c<='Z')||c=='+'||c=='-'||c=='.'||c==','||c=='%'||c=='/'))return 0;
  visible=true;
 }
 return 0;
}
void v23DrawMetric(std::vector<unsigned char>& p,const MetricDisplayValue& value,const V23MetricBox& b) {
 if(!value.enabled)return;
 bool labelOk=false,textOk=false;
 unsigned labelLength=v23MetricLength(value.label,sizeof(value.label),labelOk);
 unsigned length=v23MetricLength(value.text,sizeof(value.text),textOk);
 const char* label=value.label;const char* text=value.text;
 bool valid=value.valid&&textOk;
 if(!labelOk||int(labelLength*4-1)>b.lw){label="ERR";valid=false;}
 if(!valid){text="--";length=2;}
 int sx=b.sx,sy=b.sy;
 if(int((length*4-1)*sx)>b.w)sx=b.w/int(length*4-1);
 if(5*sy>b.h)sy=b.h/5;
 if(sx<1||sy<1){text="--";length=2;valid=false;sx=b.w/7;if(sx>b.sx)sx=b.sx;sy=b.h/5;if(sy>b.sy)sy=b.sy;}
 textV2(p,text,b.x+b.w/2,b.y+(b.h-5*sy)/2,sx,sy,valid?255:90,false);
 textV2(p,label,b.lx+b.lw/2,b.ly,1,1,150,false);
}
void v23DrawMetrics(std::vector<unsigned char>& p,const V2WideOptions& o,unsigned style) {
 for(unsigned i=0;i<5;++i)v23DrawMetric(p,o.metricSlots[i],v23MetricBoxes[style-1][i]);
}
const unsigned char v23Colors[6][3]={{90,210,255},{235,240,255},{80,145,255},{70,245,150},{255,170,55},{205,120,255}};
void v23Bar(std::vector<unsigned char>& p,double x,double y,double w,double h,unsigned color,bool lit,bool shift){
 const unsigned char* c=v23Colors[color<6?color:0];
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
 void draw(std::vector<unsigned char>& p,unsigned count,unsigned color,bool shift)const{
  const unsigned char* c=v23Colors[color<6?color:0];
  for(unsigned y=0;y<36;++y)for(unsigned x=0;x<36;++x){
   unsigned hit=coverage[y][x];if(!hit)continue;bool lit=segment[y][x]<count;
   unsigned r=shift?255:c[0],g=shift?90:c[1],b=shift?0:c[2];if(!lit){r/=7;g/=7;b/=7;}
   unsigned n=4*(y*W+x);p[n]=(b*hit+8)/16;p[n+1]=(g*hit+8)/16;p[n+2]=(r*hit+8)/16;
  }
 }
};
std::vector<unsigned char> renderV23(const Frame& f,const V2WideOptions& o){
 std::vector<unsigned char> p(W*H*4,0);for(unsigned i=3;i<p.size();i+=4)p[i]=255;
 if(!f.visible||!(f.rpm>=0&&f.rpm<=7700))return p;
 const V23Values v(f,o);
 const unsigned threshold=o.shiftRpm>=1000&&o.shiftRpm<=7000?o.shiftRpm:6500;
 unsigned count=(unsigned)(f.rpm*24/threshold);if(count>24)count=24;
 bool on=o.shiftEnabled&&f.shiftLights>=5&&(o.shiftMode==V2WideOptions::Steady||!o.shiftPhaseValid||o.nowMs<o.shiftOnsetMs||((o.nowMs-o.shiftOnsetMs)/125)%2==0);
 if(o.dashboardStyle==2){
  for(unsigned i=0;i<12;++i){bool lit=i*2<count;double top=1+(11-i)*.35;
   v23Bar(p,2+i*7.8,top,6,7-top,o.tachColor,lit,false);
   v23Bar(p,222-i*7.8,top,6,7-top,o.tachColor,lit,false);}
  if(o.metricSlotsEnabled)v23DrawMetrics(p,o,2);
  else {
   v.draw(p,0,41,11,3,2);textV2(p,"RPM",83,14,1,1,150,false);
   v.draw(p,1,181,11,2,2);textV2(p,"PSI",219,14,1,1,150,false);
   v.draw(p,2,41,26,2,2);textV2(p,"HP",83,29,1,1,150,false);
   v.draw(p,3,181,26,2,2);textV2(p,"TQ",219,29,1,1,150,false);
   v.draw(p,4,115,9,5,4);textV2(p,"GEAR",115,31,1,1,150,false);
  }
  if(o.shiftEnabled){for(unsigned side=0;side<2;++side){int x=side?130:97;
   roundedV2(p,x,8,3,22,.8,on?255:30,on?90:12,0);
   roundedV2(p,side?126:97,8,7,2,.6,on?255:30,on?90:12,0);
   roundedV2(p,side?126:97,28,7,2,.6,on?255:30,on?90:12,0);}}
 }else if(o.dashboardStyle==3){
  static const V23Arc arc;arc.draw(p,count,o.tachColor,on);
  if(o.metricSlotsEnabled)v23DrawMetrics(p,o,3);
  else {
   v.draw(p,4,18,9,3,3);textV2(p,"GEAR",18,29,1,1,130,false);
   v.draw(p,0,85,4,4,4);textV2(p,"RPM",85,29,1,1,150,false);
   v.draw(p,1,169,1,3,3);textV2(p,"PSI",220,7,1,1,150,false);
   v.draw(p,2,151,21,2,2);textV2(p,"HP",151,32,1,1,150,false);
   v.draw(p,3,205,21,2,2);textV2(p,"TQ",205,32,1,1,150,false);
  }
 }else{
  for(unsigned i=0;i<24;++i){double t=i/23.0,top=7*(1-t*t*(3-2*t));
   v23Bar(p,2+8.6*i,top,7,10-top,o.tachColor,i<count,false);}
  if(o.shiftEnabled)roundedV2(p,215,1,14,7,1.5,on?255:30,on?90:12,0);
  const char* labels[]={"RPM","PSI","HP","TQ","GEAR"};const int centers[]={23,69,115,161,207};
  if(o.metricSlotsEnabled)v23DrawMetrics(p,o,1);
  for(unsigned i=0;i<5;++i){if(!o.metricSlotsEnabled){v.draw(p,i,centers[i],13,i==4?3:2,3);textV2(p,labels[i],centers[i],30,1,1,150,false);}if(i)colorRect(p,46*i,14,1,13,30,30,30);}
 }
 return p;
}
}
