// Included in wide_v2's anonymous namespace. Original geometry for the owner's
// rising-bar reference, fitted to the proven230x36 canvas (not full-area HUD).
// Coverage is cached once; frames only select segments, colors and gear.
struct RampContour {
 double x[80],y[80];unsigned size;
 RampContour():size(0){}
 void line(double a,double b){x[size]=a;y[size]=b;++size;}
 void curve(double cx,double cy,double endX,double endY){
  const double startX=x[size-1],startY=y[size-1];
  for(unsigned i=1;i<=8;++i){double t=i/8.0,u=1-t;line(u*u*startX+2*u*t*cx+t*t*endX,u*u*startY+2*u*t*cy+t*t*endY);}
 }
 bool contains(double px,double py)const{
  bool inside=false;if(!size)return false;
  for(unsigned i=0,j=size-1;i<size;j=i++)if((y[i]>py)!=(y[j]>py)&&px<(x[j]-x[i])*(py-y[i])/(y[j]-y[i])+x[i])inside=!inside;
  return inside;
 }
};
// Original vector face: broad strokes, rounded bowls and continuous italic
// shear. These outlines replace the small bitmap font used in the first draft.
void rampGearContours(RampContour* p,RampContour* hole){
 p[0].line(3,10);p[0].line(23,10);p[0].line(23,16);p[0].line(3,16);
 p[1].line(0,0);p[1].line(7,0);p[1].line(20,16);p[1].line(20,0);p[1].line(26,0);p[1].line(26,25);p[1].line(19,25);p[1].line(6,9);p[1].line(6,25);p[1].line(0,25);
 p[2].line(0,0);p[2].line(18,0);p[2].curve(26,0,26,7);p[2].curve(26,12,21,13);p[2].line(27,25);p[2].line(20,25);p[2].line(14,14);p[2].line(6,14);p[2].line(6,25);p[2].line(0,25);
 hole[2].line(6,5.5);hole[2].line(18,5.5);hole[2].curve(20,5.5,20,7.5);hole[2].curve(20,9.5,18,9.5);hole[2].line(6,9.5);
 p[3].line(13,0);p[3].line(20,0);p[3].line(20,19);p[3].line(26,19);p[3].line(26,25);p[3].line(4,25);p[3].line(4,19);p[3].line(13,19);p[3].line(13,6);p[3].line(6,10);p[3].line(6,4);
 p[4].line(1,0);p[4].line(19,0);p[4].curve(26,0,26,6);p[4].line(26,8);p[4].curve(26,11,22,13);p[4].line(7,19);p[4].line(26,19);p[4].line(26,25);p[4].line(0,25);p[4].line(0,19);p[4].line(18,10);p[4].curve(20,9,20,7.5);p[4].curve(20,5.5,18,5.5);p[4].line(1,5.5);
 p[5].line(1,0);p[5].line(19,0);p[5].curve(26,0,26,6);p[5].curve(26,10,23,12);p[5].curve(26,14,26,18);p[5].curve(26,25,19,25);p[5].line(0,25);p[5].line(0,19);p[5].line(18,19);p[5].curve(20,19,20,17.5);p[5].curve(20,15.5,18,15.5);p[5].line(3,15.5);p[5].line(3,9.5);p[5].line(18,9.5);p[5].curve(20,9.5,20,7.5);p[5].curve(20,5.5,18,5.5);p[5].line(1,5.5);
 p[6].line(0,0);p[6].line(6,0);p[6].line(6,10);p[6].line(18,10);p[6].line(18,0);p[6].line(25,0);p[6].line(25,25);p[6].line(18,25);p[6].line(18,16);p[6].line(0,16);
 p[7].line(1,0);p[7].line(26,0);p[7].line(26,6);p[7].line(7,6);p[7].line(7,10);p[7].line(19,10);p[7].curve(26,10,26,17);p[7].curve(26,25,19,25);p[7].line(0,25);p[7].line(0,19);p[7].line(18,19);p[7].curve(20,19,20,17);p[7].curve(20,15.5,18,15.5);p[7].line(1,15.5);
 p[8].line(8,0);p[8].line(26,0);p[8].line(26,6);p[8].line(9,6);p[8].curve(6,6,6,10);p[8].line(18,10);p[8].curve(26,10,26,17);p[8].curve(26,25,18,25);p[8].line(8,25);p[8].curve(0,25,0,17);p[8].line(0,8);p[8].curve(0,0,8,0);
 hole[8].line(6,15.5);hole[8].line(18,15.5);hole[8].curve(20,15.5,20,17.5);hole[8].curve(20,19.5,18,19.5);hole[8].line(8,19.5);hole[8].curve(6,19.5,6,17.5);
}
struct RampShape {
 unsigned char segment[36][230],coverage[36][230],gear[9][26][35];unsigned samples;
 explicit RampShape(unsigned quality=4):samples(quality==8?8:4){
  memset(segment,0,sizeof(segment));memset(coverage,0,sizeof(coverage));
  for(unsigned y=10;y<35;++y)for(unsigned x=40;x<230;++x){
   unsigned hit=0,chosen=0;
   for(unsigned sy=0;sy<samples;++sy)for(unsigned sx=0;sx<samples;++sx){
    double px=x+(sx+.5)/samples,py=y+(sy+.5)/samples;
    double pos=(px-40-.24*(35-py))/7.55;
    if(pos<0||pos>=24)continue;
    unsigned i=(unsigned)pos;
    if((pos-i)*7.55<5.8&&py>=30-20*i/23.0){++hit;chosen=i;}
   }
   segment[y][x]=(unsigned char)chosen;coverage[y][x]=(unsigned char)hit;
  }
  RampContour outlines[9],holes[9];rampGearContours(outlines,holes);
  for(unsigned n=0;n<9;++n)for(unsigned y=0;y<26;++y)for(unsigned x=0;x<35;++x){
   unsigned hit=0;
   for(unsigned sy=0;sy<4;++sy)for(unsigned sx=0;sx<4;++sx){
    double py=y+(sy+.5)/4,px=x+(sx+.5)/4;
    double gx=px-1-.26*(25-py),gy=py-.5;
    if(outlines[n].contains(gx,gy)&&!holes[n].contains(gx,gy))++hit;
   }
   gear[n][y][x]=(unsigned char)hit;
  }
 }
 void draw(std::vector<unsigned char>& p,const V2WideOptions& o,unsigned count)const{
  for(unsigned y=10;y<35;++y)for(unsigned x=40;x<230;++x){
   unsigned hit=coverage[y][x];if(!hit)continue;
   const unsigned char* c=v23Colors[v23SegmentColor(o,segment[y][x])];
   unsigned n=4*(y*230+x);
   for(unsigned k=0;k<3;++k){unsigned value=c[2-k];if(segment[y][x]>=count)value/=7;p[n+k]=(value*hit+samples*samples/2)/(samples*samples);}
  }
  drawGear(p,o);
 }
 void drawGear(std::vector<unsigned char>& p,const V2WideOptions& o)const{
  char text[2];bool valid=v23Gear(o,text);
  unsigned index=text[0]=='N'?1:text[0]=='R'?2:text[0]>='1'&&text[0]<='6'?3+text[0]-'1':0;
  for(unsigned y=0;y<26;++y)for(unsigned x=0;x<35;++x){
   unsigned n=4*((y+10)*230+x),value=((valid?255:90)*gear[index][y][x]+8)/16;
   p[n]=p[n+1]=p[n+2]=(unsigned char)value;
  }
 }
};
void renderRamp(std::vector<unsigned char>& p,const V2WideOptions& o,unsigned count,bool shiftOn){
 static const RampShape shape;shape.draw(p,o,count);
 // Lamp centered on the complete canvas, separated vertically from the bars.
 // Its enabled/threshold/flash state is the same production shift state.
 if(o.shiftEnabled)roundedV2(p,110,5,10,9,1,shiftOn?255:30,shiftOn?64:8,0);
}
