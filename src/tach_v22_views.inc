// Included inside wide_v2's anonymous namespace, only for SUPRA_V22.
// These application views share the existing opaque bitmap and validity contract.
struct V22Readouts {
    char values[4][16],gear[2]; bool valid[4],gearValid;
};
V22Readouts readoutsV22(const Frame& f,const V2WideOptions& o) {
    V22Readouts a;
    ::snprintf(a.values[0],16,"%.0f",f.rpm);a.valid[0]=true;
    a.valid[1]=f.boostVisible&&f.boostPsi>=-30&&f.boostPsi<=60;
    if(a.valid[1])::snprintf(a.values[1],16,"%.1f",f.boostPsi);
    else ::snprintf(a.values[1],16,"--.-");
    const Sample samples[]={o.horsepower,o.torqueLbFt};
    for(unsigned i=0;i<2;++i){
        const Sample& s=samples[i];
        a.valid[i+2]=o.performanceValidated&&s.valid&&o.nowMs>=s.at&&
            o.nowMs-s.at<=300&&s.value>=0&&s.value<=2000;
        if(a.valid[i+2])::snprintf(a.values[i+2],16,"%.0f",s.value);
        else ::snprintf(a.values[i+2],16,"---");
    }
    const Sample& g=o.gear;
    a.gearValid=o.gearValidated&&g.valid&&o.nowMs>=g.at&&o.nowMs-g.at<=300&&
        g.value>=-3&&g.value<=8&&g.value==int(g.value);
    a.gear[0]='-';a.gear[1]=0;
    if(a.gearValid)a.gear[0]=g.value==-3?'D':g.value==-2?'P':
        g.value==-1?'R':g.value==0?'N':char('0'+int(g.value));
    return a;
}
bool shiftOnV22(const Frame& f,const V2WideOptions& o) {
    return o.shiftEnabled&&f.shiftLights>=5&&
        (o.shiftMode==V2WideOptions::Steady||!o.shiftPhaseValid||
         o.nowMs<o.shiftOnsetMs||((o.nowMs-o.shiftOnsetMs)/125)%2==0);
}
V2TachRgb dimV22(V2TachRgb c) {
    return V2TachRgb(c.r/7,c.g/7,c.b/7);
}
void blendV22(std::vector<unsigned char>& p,int x,int y,unsigned coverage,V2TachRgb c) {
    if(x<0||y<0||x>=int(W)||y>=int(H)||!coverage)return;
    unsigned n=4*(y*W+x);const unsigned char rgb[]={c.b,c.g,c.r};
    for(unsigned k=0;k<3;++k)p[n+k]=(rgb[k]*coverage+p[n+k]*(255-coverage)+127)/255;
}
unsigned stringLengthV22(const char* s) { unsigned n=0;while(s[n])++n;return n; }
unsigned atlasIndexV22(char c) {
    for(unsigned i=0;tach_atlas::characters[i];++i)if(tach_atlas::characters[i]==c)return i;
    return 11; // Unrepresentable content is a dash, never an invented number.
}
// Alignment: 0 left, 1 center, 2 right. maxWidth only compresses long values.
void atlasTextV22(std::vector<unsigned char>& p,const char* s,int x,int y,
                  unsigned height,unsigned value,int align,unsigned maxWidth) {
    const tach_atlas::Font* font=0;
    for(unsigned i=0;i<sizeof(tach_atlas::fonts)/sizeof(tach_atlas::fonts[0]);++i)
        if(tach_atlas::fonts[i].height==height)font=&tach_atlas::fonts[i];
    if(!font)return;
    unsigned length=stringLengthV22(s),width=0;
    for(unsigned i=0;i<length;++i)width+=font->glyphs[atlasIndexV22(s[i])].advance;
    if(!width)return;
    unsigned outWidth=width>maxWidth?maxWidth:width;
    int left=x-(align==1?int(outWidth/2):align==2?int(outWidth):0);
    for(unsigned dx=0;dx<outWidth;++dx){
        unsigned sourceX=(2*dx+1)*width/(2*outWidth),offset=0,index=0;
        while(index+1<length&&sourceX>=offset+font->glyphs[atlasIndexV22(s[index])].advance)
            offset+=font->glyphs[atlasIndexV22(s[index++])].advance;
        const tach_atlas::Glyph& glyph=font->glyphs[atlasIndexV22(s[index])];
        const unsigned gx=sourceX-offset;
        if(gx>=glyph.width)continue;
        for(unsigned row=0;row<height;++row)
            blendV22(p,left+dx,y+row,glyph.alpha[row*glyph.width+gx],V2TachRgb(value,value,value));
    }
}
void labelV22(std::vector<unsigned char>& p,const char* s,int x,int y,int align=0) {
    const int width=int(stringLengthV22(s))*4-1;
    int left=x-(align==1?width/2:align==2?width:0);
    textV2(p,s,left+width/2,y,1,1,179,false);
}
void lineV22(std::vector<unsigned char>& p,double x0,double y0,double x1,double y1,
             double width,V2TachRgb c) {
    const double vx=x1-x0,vy=y1-y0,len=vx*vx+vy*vy,radius=width/2;
    const int left=int(x0<x1?x0:x1)-2,right=int(x0>x1?x0:x1)+3;
    const int top=int(y0<y1?y0:y1)-2,bottom=int(y0>y1?y0:y1)+3;
    for(int y=top;y<bottom;++y)for(int x=left;x<right;++x){
        unsigned hits=0;
        for(unsigned sy=0;sy<4;++sy)for(unsigned sx=0;sx<4;++sx){
            const double px=x+(sx+.5)/4,py=y+(sy+.5)/4;
            double t=len?((px-x0)*vx+(py-y0)*vy)/len:0;
            if(t<0)t=0;
            if(t>1)t=1;
            const double dx=px-x0-t*vx,dy=py-y0-t*vy;
            if(dx*dx+dy*dy<=radius*radius)++hits;
        }
        blendV22(p,x,y,(255*hits+8)/16,c);
    }
}
void dotV22(std::vector<unsigned char>& p,double cx,double cy,double radius,V2TachRgb c) {
    for(int y=int(cy-radius)-1;y<=int(cy+radius)+1;++y)
        for(int x=int(cx-radius)-1;x<=int(cx+radius)+1;++x){
            unsigned hits=0;
            for(unsigned sy=0;sy<4;++sy)for(unsigned sx=0;sx<4;++sx){
                const double dx=x+(sx+.5)/4-cx,dy=y+(sy+.5)/4-cy;
                if(dx*dx+dy*dy<=radius*radius)++hits;
            }
            blendV22(p,x,y,(255*hits+8)/16,c);
        }
}
double ratioV22(double rpm,double limit,double fallback) {
    if(!(limit>0&&limit<=7700))limit=fallback;
    const double ratio=rpm/limit;return ratio>1?1:ratio;
}
void basicV22(std::vector<unsigned char>& p,const Frame& f,const V2WideOptions& o,
              const V22Readouts& a,bool on) {
    for(unsigned i=0;i<24;++i){
        V2TachRgb c=tachBaseColor(o.tachColor);
        if(i>=18)c=V2TachRgb(255,i>=22?40:i>=20?100:170,0);
        if(!f.tach[i].lit)c=dimV22(c);
        const double t=i/23.0,top=7.0*(1.0-t*t*(3.0-2.0*t));
        roundedV2(p,2+8.5*i,top,6,10.0-top,.85,c.r,c.g,c.b);
    }
    if(o.shiftEnabled)roundedV2(p,215,1,14,7,1.5,on?255:30,on?45:12,on?0:8);
    const int centers[]={23,69,115,161,207};
    const char* labels[]={"RPM","PSI","HP","TQ","GEAR"};
    for(unsigned i=0;i<5;++i){
        const char* value=i<4?a.values[i]:a.gear;
        const bool valid=i<4?a.valid[i]:a.gearValid;
        textV2(p,value,centers[i],13,i==4?3:2,3,valid?255:90,false);
        textV2(p,labels[i],centers[i],30,1,1,150,false);
        if(i)colorRect(p,46*i,13,1,15,35,35,35);
    }
}
void convergeV22(std::vector<unsigned char>& p,const Frame& f,const V2WideOptions& o,
                 const V22Readouts& a,bool on) {
    atlasTextV22(p,a.values[0],3,1,16,246,0,62);labelV22(p,"RPM",73,10);
    labelV22(p,"HP",3,22);atlasTextV22(p,a.values[2],19,20,8,a.valid[2]?246:90,0,25);
    atlasTextV22(p,a.values[1],144,1,16,a.valid[1]?246:90,0,53);labelV22(p,"PSI",226,10,2);
    labelV22(p,"TQ",144,22);atlasTextV22(p,a.values[3],160,20,8,a.valid[3]?246:90,0,27);
    atlasTextV22(p,a.gear,115,2,22,a.gearValid?246:90,1,25);labelV22(p,"GEAR",115,28,1);
    if(o.shiftEnabled){
        const V2TachRgb cue=on?V2TachRgb(255,151,60):V2TachRgb(34,47,50);
        for(unsigned i=0;i<2;++i){
            const double x=i?131:99,direction=i?-1:1;
            lineV22(p,x,2,x,25,1.5,cue);lineV22(p,x,2,x+direction*4,2,1.5,cue);
            lineV22(p,x,25,x+direction*4,25,1.5,cue);
        }
    }
    const double ratio=ratioV22(f.rpm,o.shiftRpm,6500);
    for(unsigned i=0;i<12;++i){
        V2TachRgb c=i<10?tachBaseColor(o.tachColor):V2TachRgb(255,151,60);
        if(ratio<(i+1)/12.0)c=dimV22(c);
        colorRect(p,2+8*i,30,6,5,c.r,c.g,c.b);
        colorRect(p,222-8*i,30,6,5,c.r,c.g,c.b);
    }
}
void orbitV22(std::vector<unsigned char>& p,const Frame& f,const V2WideOptions& o,
              const V22Readouts& a,bool on) {
    const double ratio=ratioV22(f.rpm,o.maxRpm,7000);
    const V2TachRgb base=tachBaseColor(o.tachColor),off=dimV22(base);
    const V2TachRgb lit=on?V2TachRgb(255,151,60):base;
    for(unsigned i=0;i<sizeof(tach_arc::pixels)/sizeof(tach_arc::pixels[0]);++i){
        const tach_arc::Pixel& pixel=tach_arc::pixels[i];
        const V2TachRgb c=ratio>0&&pixel.position<=ratio*10000?lit:off;
        blendV22(p,pixel.offset%W,pixel.offset/W,pixel.coverage,c);
    }
    for(unsigned i=0;i<5;++i){
        const unsigned char* t=tach_arc::ticks[i];
        lineV22(p,t[0]/4.0,t[1]/4.0,t[2]/4.0,t[3]/4.0,.65,V2TachRgb(179,191,195));
    }
    const tach_arc::Point& point=tach_arc::endpoint[unsigned(ratio*128+.5)];
    dotV22(p,point.x4/4.0,point.y4/4.0,1.25,V2TachRgb(246,249,250));
    atlasTextV22(p,a.gear,18,9,15,a.gearValid?246:90,1,18);
    atlasTextV22(p,a.values[0],75,3,19,246,1,65);labelV22(p,"RPM",75,28,1);
    lineV22(p,112,3,112,33,.75,V2TachRgb(34,47,50));
    atlasTextV22(p,a.values[1],122,1,13,a.valid[1]?246:90,0,53);labelV22(p,"PSI",224,8,2);
    lineV22(p,121,17,228,17,.65,V2TachRgb(34,47,50));
    atlasTextV22(p,a.values[2],142,20,9,a.valid[2]?246:90,1,39);labelV22(p,"HP",142,31,1);
    atlasTextV22(p,a.values[3],205,20,9,a.valid[3]?246:90,1,39);labelV22(p,"TQ",205,31,1);
}
void renderSelectedV22(std::vector<unsigned char>& p,const Frame& f,const V2WideOptions& o) {
    const V22Readouts a=readoutsV22(f,o);const bool on=shiftOnV22(f,o);
    if(o.dashboardStyle==V2StyleOrbit)orbitV22(p,f,o,a,on);
    else if(o.dashboardStyle==V2StyleConverge)convergeV22(p,f,o,a,on);
    else basicV22(p,f,o,a,on);
    if(o.simulated){
        if(o.dashboardStyle==V2StyleOrbit)textV2(p,"SIM",100,28,1,1,180,false);
        else if(o.dashboardStyle==V2StyleConverge)textV2(p,"SIM",74,22,1,1,180,false);
        else textV2(p,"SIM",181,10,1,1,180,false);
    }
}
