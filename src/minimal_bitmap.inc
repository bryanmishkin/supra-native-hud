// Original Ramp vector face reused for digits1–6. Additional0/7/8/9
// follow its rounded strokes and italic shear;64 coverage samples per pixel.
struct MinimalDigits {
 unsigned char coverage[10][30][44];
 MinimalDigits(){
  RampContour original[9],originalHoles[9],shape[10],holes[10][2];rampGearContours(original,originalHoles);
  for(unsigned n=1;n<=6;++n){shape[n]=original[n+2];holes[n][0]=originalHoles[n+2];}
  shape[0].line(8,0);shape[0].line(19,0);shape[0].curve(27,0,27,8);shape[0].line(27,17);shape[0].curve(27,25,19,25);shape[0].line(8,25);shape[0].curve(0,25,0,17);shape[0].line(0,8);shape[0].curve(0,0,8,0);
  holes[0][0].line(9,6);holes[0][0].line(18,6);holes[0][0].curve(20,6,20,8);holes[0][0].line(20,17);holes[0][0].curve(20,19,18,19);holes[0][0].line(9,19);holes[0][0].curve(7,19,7,17);holes[0][0].line(7,8);holes[0][0].curve(7,6,9,6);
  shape[7].line(0,0);shape[7].line(27,0);shape[7].line(27,6);shape[7].line(13,25);shape[7].line(5,25);shape[7].line(19,6);shape[7].line(0,6);
  shape[8]=shape[0];
  for(unsigned h=0;h<2;++h){double y=h?15:5;holes[8][h].line(9,y);holes[8][h].line(18,y);holes[8][h].curve(20,y,20,y+2);holes[8][h].curve(20,y+4,18,y+4);holes[8][h].line(9,y+4);holes[8][h].curve(7,y+4,7,y+2);holes[8][h].curve(7,y,9,y);}
  for(unsigned n=0;n<10;++n)for(unsigned y=0;y<30;++y)for(unsigned x=0;x<44;++x){
   unsigned hit=0;
   for(unsigned sy=0;sy<8;++sy)for(unsigned sx=0;sx<8;++sx){
    double gy=(y+(sy+.5)/8)/1.2,gx=(x+(sx+.5)/8)/1.2-1-.26*(25-gy);
    unsigned digit=n;if(n==9){digit=6;gx=27-gx;gy=25-gy;}
    if(shape[digit].contains(gx,gy)&&!holes[digit][0].contains(gx,gy)&&!holes[digit][1].contains(gx,gy))++hit;
   }
   coverage[n][y][x]=(unsigned char)hit;
  }
 }
 void draw(std::vector<unsigned char>& p,const char* digits,const unsigned char* color)const{
  unsigned count=strlen(digits);int left=(230-int(count*44+(count-1)*3))/2;
  for(unsigned i=0;i<count;++i)for(unsigned y=0;y<30;++y)for(unsigned x=0;x<44;++x){
   unsigned at=4*((y+3)*230+left+i*47+x),hit=coverage[digits[i]-'0'][y][x];
   for(unsigned k=0;k<3;++k)p[at+k]=(color[2-k]*hit+32)/64;
  }
 }
};
// Flat tach shares the exact Ramp gear and palette. Sparse 1,000-RPM marks
// depend on tach maximum, never on the independently configured shift point.
static void horizontalTach(std::vector<unsigned char>& p,const Frame& f,const V2WideOptions& o){
 const unsigned left=40,width=184,top=21,height=10;
 unsigned fill=(unsigned)(f.rpm*width/o.tachMaxRpm);if(fill>width)fill=width;
 for(unsigned x=0;x<width;++x){
  const unsigned char* c=v23Colors[v23SegmentColor(o,x*24/width)];
  for(unsigned y=top;y<top+height;++y){unsigned n=4*(y*230+left+x);
   for(unsigned k=0;k<3;++k)p[n+k]=(unsigned char)(x<fill?c[2-k]:c[2-k]/7);
  }
 }
 for(unsigned tick=0;tick<=o.tachMaxRpm;tick+=1000){
  const unsigned x=left+(width-1)*tick/o.tachMaxRpm;
  for(unsigned y=33;y<36;++y){unsigned n=4*(y*230+x);p[n]=p[n+1]=p[n+2]=95;}
 }
 for(unsigned y=33;y<36;++y){unsigned n=4*(y*230+left+width-1);p[n]=p[n+1]=p[n+2]=95;}
 static const RampShape shape;shape.drawGear(p,o);
}
// Included inside wide_v2. Uses existing glyphs, palette and tach rasterization.
// No decorative frame, caption or secondary telemetry. Ramp keeps its
// dedicated gear, including the same freshness/validation and unavailable dash.
std::vector<unsigned char> renderMinimal(const Frame& f,const V2WideOptions& o,const Sample& speed,const MinimalOptions& m,MinimalSpeedAlert& alert){
 if(m.mode==FullDashboard){MinimalOptions off=m;off.mode=FullDashboard;alert.update(speed,off,o.nowMs);return render(f,o);}
 std::vector<unsigned char> p(W*H*4,0);for(unsigned n=3;n<p.size();n+=4)p[n]=255;
 MinimalOptions state=m;if(!f.visible)state.speedQualified=false;
 const bool pulse=alert.update(speed,state,o.nowMs);
 if(!f.visible||m.mode>SpeedAlert||m.brightness>100||m.shiftColor>=13||m.speedColor>=13)return p;
 if(m.mode==SpeedOnly||m.mode==SpeedAlert){
  if(!minimalSpeedFresh(speed,m,o.nowMs))return p;
  char digits[4];snprintf(digits,sizeof(digits),"%.0f",speed.value);
  const unsigned char* c=v23Colors[pulse?m.alertColor:m.speedColor];
  static const MinimalDigits font;font.draw(p,digits,c);
 }else{
  // Same freshness/threshold/phase contract as the performance renderer. An
  // expired RPM sample must never leave a standalone shift cue illuminated.
  if(!(f.rpm>=0&&f.rpm<=7700)||o.nowMs<f.sampleAt||o.nowMs-f.sampleAt>300)return p;
  if(m.mode==ShiftCueTach){
   if(m.tachStyle!=1&&m.tachStyle!=4&&m.tachStyle!=MinimalBar)return p;
   V2WideOptions tach=o;tach.dashboardStyle=m.tachStyle;tach.shiftEnabled=false;tach.menu=false;
   std::vector<unsigned char> original;
   if(m.tachStyle==4||m.tachStyle==MinimalBar){
    if(o.tachMaxRpm<1000||o.tachMaxRpm>20000)return p;
    original.assign(W*H*4,0);for(unsigned n=3;n<original.size();n+=4)original[n]=255;
    unsigned count=(unsigned)(f.rpm*24/o.tachMaxRpm);if(count>24)count=24;
    if(m.tachStyle==MinimalBar)horizontalTach(original,f,tach);
    else{static const RampShape smooth(8);smooth.draw(original,tach,count);}
   }else original=renderV23(f,tach);
   // Ramp retains its complete gear/bar geometry, without translation/scaling,
   // and denser bar-edge coverage. Wave remains a design-comparison control.
   const bool withGear=m.tachStyle==4||m.tachStyle==MinimalBar;
   const int x0=0,x1=withGear?230:210;
   const int y0=withGear?10:0,y1=withGear?36:10;
   const int dx=withGear?0:10,dy=withGear?0:26;
   for(int y=y0;y<y1;++y)for(int x=x0;x<x1;++x)
    memcpy(&p[4*((y+dy)*W+x+dx)],&original[4*(y*W+x)],4);
  }
  bool on=o.shiftEnabled&&f.shiftLights>=5&&(o.shiftMode==V2WideOptions::Steady||!o.shiftPhaseValid||o.nowMs<o.shiftOnsetMs||((o.nowMs-o.shiftOnsetMs)/125)%2==0);
  if(on){const unsigned char* c=v23Colors[m.shiftColor];colorRect(p,110,m.mode==ShiftCueOnly?13:3,10,10,c[0],c[1],c[2]);}
 }
 if(m.brightness!=100)for(unsigned n=0;n<p.size();n+=4)for(unsigned k=0;k<3;++k)p[n+k]=(p[n+k]*m.brightness+50)/100;
 return p;
}
