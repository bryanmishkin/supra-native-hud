#ifdef SUPRA_MINIMAL_HUD
#include "minimal_hud.hpp"
#endif
#include "tach_bitmap.hpp"
#include <cstdio>
#include <cstring>
#include <cmath>
namespace supra {
namespace {
const unsigned W=150,H=36;
void pixel(std::vector<unsigned char>& p,int x,int y,unsigned char v) {
    if(x<0 || y<0 || x>=(int)W || y>=(int)H)return;
    unsigned n=4*(y*W+x);p[n]=p[n+1]=p[n+2]=v;
}
void rect(std::vector<unsigned char>& p,int x,int y,int w,int h,unsigned char v) {
    for(int j=y;j<y+h;++j)for(int i=x;i<x+w;++i)pixel(p,i,j,v);
}
const char* digits[]={"111101101101111","010110010010111","111001111100111",
 "111001111001111","101101111001001","111100111001111","111100111101111",
 "111001001001001","111101111101111","111101111001111"};
}
std::vector<unsigned char> tachBitmap(const Frame& f) {
    std::vector<unsigned char> p(W*H*4,0);
    for(unsigned i=3;i<p.size();i+=4)p[i]=255;
    if(!f.visible || !(f.rpm>=0 && f.rpm<=22000))return p;
    // The existing core owns thresholds, freshness, cadence and segment state.
    for(unsigned i=0;i<24;++i)rect(p,3+6*i,3,4,8,f.tach[i].lit?255:40);
    unsigned n=(unsigned)(f.rpm+0.5); unsigned d[5];
    for(int i=4;i>=0;--i){d[i]=n%10;n/=10;}
    bool started=false;
    for(unsigned i=0;i<5;++i){
        if(d[i] || i==4)started=true;
        if(!started)continue;
        for(unsigned y=0;y<5;++y)for(unsigned x=0;x<3;++x)
            if(digits[d[i]][y*3+x]=='1')rect(p,4+8*i+2*x,17+2*y,2,2,255);
    }
    for(unsigned i=0;i<5;++i)rect(p,83+12*i,19,8,6,i<f.shiftLights?255:40);
    return p;
}
std::vector<unsigned char> tachBitmapSport(const Frame& f) {
    std::vector<unsigned char> p(W*H*4,0);
    for(unsigned i=3;i<p.size();i+=4)p[i]=255;
    if(!f.visible || !(f.rpm>=0 && f.rpm<=22000))return p;
    // Rising shoulder followed by a level sweep, within negotiated 150x36.
    for(unsigned i=0;i<24;++i) {
        int y=i<6?6-(int)i:0;
        rect(p,3+6*i,y,5,8,f.tach[i].lit?255:24);
        if(f.tach[i].lit && i>=18) {
            for(int yy=y;yy<y+8;++yy)for(int xx=3+6*i;xx<8+6*(int)i;++xx) {
                unsigned n=4*(yy*W+xx);p[n]=0;p[n+1]=i>=22?40:150;p[n+2]=255;
            }
        }
    }
    unsigned n=(unsigned)(f.rpm+0.5), d[5];
    for(int i=4;i>=0;--i){d[i]=n%10;n/=10;}
    bool started=false;
    for(unsigned i=0;i<5;++i){
        if(d[i] || i==4)started=true;
        if(!started)continue;
        for(unsigned y=0;y<5;++y)for(unsigned x=0;x<3;++x)
            if(digits[d[i]][y*3+x]=='1')rect(p,2+15*i+4*x,15+4*y,4,4,255);
    }
    // Five steady progressive shift lights; no time-based flashing.
    for(unsigned i=0;i<5;++i) {
        bool lit=i<f.shiftLights;
        for(int y=19;y<32;++y)for(int x=82+14*i;x<93+14*(int)i;++x){
            unsigned n=4*(y*W+x);p[n]=lit?0:24;
            p[n+1]=lit?((f.shiftLights>=5 || i>=3)?40:150):24;
            p[n+2]=lit?255:24;
        }
    }
    return p;
}

namespace {
void colorRect(std::vector<unsigned char>& p,int x,int y,int w,int h,
               unsigned char r,unsigned char g,unsigned char b) {
    for(int yy=y;yy<y+h;++yy)for(int xx=x;xx<x+w;++xx) {
        if(xx<0||yy<0||xx>=(int)W||yy>=(int)H)continue;
        unsigned n=4*(yy*W+xx);p[n]=b;p[n+1]=g;p[n+2]=r;
    }
}
const char* glyph(char c) {
    if(c>='0'&&c<='9')return digits[c-'0'];
    switch(c) {
    case 'R':return "110101110101101";
    case 'P':return "110101110100100";
    case 'M':return "101111111101101";
    case 'S':return "111100111001111";
    case 'I':return "111010010010111";
    case '+':return "000010111010000";
    case '-':return "000000111000000";
    case '.':return "000000000000010";
    case ',':return "000000000010100";
    default:return "000000000000000";
    }
}
void textV2(std::vector<unsigned char>& p,const char* s,int center,int y,
            int sx,int sy,unsigned char value,bool italic) {
    unsigned len=0;while(s[len])++len;
    int width=len?int(len)*(3*sx+sx)-sx:0;
    int x=center-(width+(italic?2:0))/2;
    for(unsigned i=0;i<len;++i)for(int row=0;row<5;++row)for(int col=0;col<3;++col)
        if(glyph(s[i])[row*3+col]=='1')
            rect(p,x+int(i)*4*sx+col*sx+(italic?(4-row)/2:0),y+row*sy,sx,sy,value);
}
// Coverage sampling stays inside the native canvas; it adds edge shades, not
// output resolution. Opaque pixels preserve the existing RLE32 contract.
void roundedV2(std::vector<unsigned char>& p,double x,double y,double w,double h,
               double radius,unsigned char r,unsigned char g,unsigned char b) {
    for(int yy=int(y);yy<y+h&&yy<(int)H;++yy)for(int xx=int(x);xx<x+w&&xx<(int)W;++xx) {
        if(xx<0||yy<0)continue;
        unsigned hits=0;
        for(unsigned sy=0;sy<4;++sy)for(unsigned sx=0;sx<4;++sx) {
            double px=xx+(sx+0.5)/4,py=yy+(sy+0.5)/4;
            if(px<x||px>x+w||py<y||py>y+h)continue;
            double cx=px<x+radius?x+radius:(px>x+w-radius?x+w-radius:px);
            double cy=py<y+radius?y+radius:(py>y+h-radius?y+h-radius:py);
            double dx=px-cx,dy=py-cy;
            if(dx*dx+dy*dy<=radius*radius)++hits;
        }
        unsigned n=4*(yy*W+xx);
        const unsigned char c[]={b,g,r};
        for(unsigned k=0;k<3;++k)p[n+k]=(c[k]*hits+p[n+k]*(16-hits)+8)/16;
    }
}
void rpmV2(std::vector<unsigned char>& p,unsigned rpm) {
    // Upright rounded seven-segment digits, 14 px tall; narrow grouping comma.
    static const unsigned masks[]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f};
    char number[12];::snprintf(number,sizeof(number),"%u",rpm);
    unsigned len=0;while(number[len])++len;
    double width=len*11-1.9+(len>3?3:0),x=38-width/2;
    for(unsigned i=0;i<len;++i) {
        if(len>3&&i==len-3){roundedV2(p,x,32,1.5,3,0.6,210,210,210);x+=3;}
        unsigned m=masks[number[i]-'0'];
        const double segments[7][4]={{2,0,9,2.4},{10.6,1.5,2.4,8},
            {10.6,10.5,2.4,8},{2,17.6,9,2.4},{0,10.5,2.4,8},
            {0,1.5,2.4,8},{2,8.8,9,2.4}};
        for(unsigned s=0;s<7;++s)if(m&(1U<<s))
            roundedV2(p,x+0.7*segments[s][0],21+0.7*segments[s][1],0.7*segments[s][2],0.7*segments[s][3],0.7,255,255,255);
        x+=11;
    }
}
}
std::vector<unsigned char> tachBitmapV2(const Frame& f) {
    std::vector<unsigned char> p(W*H*4,0);
    for(unsigned i=3;i<p.size();i+=4)p[i]=255;
    if(!f.visible||!(f.rpm>=0&&f.rpm<=7700))return p;
    // Shallow arch: fit the reference's silhouette without claiming more pixels.
    for(unsigned i=0;i<24;++i) {
        double d=double(i)-11.5,y=0.25+d*d/56;
        unsigned char r=90,g=210,b=255;
        if(i>=18){r=255;g=i>=22?40:(i>=20?100:170);b=0;}
        if(!f.tach[i].lit){r/=7;g/=7;b/=7;}
        roundedV2(p,3+6*i,y,5,8,0.6,r,g,b);
    }
    unsigned lights=f.shiftLights>5?5:f.shiftLights;
    for(unsigned i=0;i<5;++i) {
        bool on=i<lights;
        roundedV2(p,20+23*i,13,18,5,0.9,on?255:28,
                  on?((lights==5||i>=3)?40:170):12,on?0:8);
    }
    char number[16];unsigned rpm=(unsigned)(f.rpm+0.5);
    rpmV2(p,rpm);
    colorRect(p,78,22,1,13,75,75,75);
    // boostVisible must come from a freshness-validated source. The standalone
    // V1 worker never sets it; only the offline demo supplies synthetic values.
    bool boost=f.boostVisible&&f.boostPsi>=-30&&f.boostPsi<=60;
    if(boost)::snprintf(number,sizeof(number),"%+.1f",f.boostPsi);
    else ::snprintf(number,sizeof(number),"--.-");
    textV2(p,number,113,23,2,2,boost?255:90,false);
    textV2(p,"RPM",70,29,1,1,110,false);
    textV2(p,"PSI",143,29,1,1,boost?110:70,false);
    return p;
}

}

// Separate wider candidate; original V1 and 150x36 renderers above are unchanged.
namespace supra { namespace wide_v2 {
namespace {
const unsigned W=230,H=36;
void pixel(std::vector<unsigned char>& p,int x,int y,unsigned char v) {
    if(x<0 || y<0 || x>=(int)W || y>=(int)H)return;
    unsigned n=4*(y*W+x);p[n]=p[n+1]=p[n+2]=v;
}
void rect(std::vector<unsigned char>& p,int x,int y,int w,int h,unsigned char v) {
    for(int j=y;j<y+h;++j)for(int i=x;i<x+w;++i)pixel(p,i,j,v);
}
const char* digits[]={"111101101101111","010110010010111","111001111100111",
 "111001111001111","101101111001001","111100111001111","111100111101111",
 "111001001001001","111101111101111","111101111001111"};
}
namespace {
void colorRect(std::vector<unsigned char>& p,int x,int y,int w,int h,
               unsigned char r,unsigned char g,unsigned char b) {
    for(int yy=y;yy<y+h;++yy)for(int xx=x;xx<x+w;++xx) {
        if(xx<0||yy<0||xx>=(int)W||yy>=(int)H)continue;
        unsigned n=4*(yy*W+xx);p[n]=b;p[n+1]=g;p[n+2]=r;
    }
}
const char* glyph(char c) {
    if(c>='0'&&c<='9')return digits[c-'0'];
    switch(c) {
    case 'N':return "101111111111101";
    case 'G':return "111100101101111";
#ifdef SUPRA_V24
    case 'C':return "111100100100111";
    case 'O':return "111101101101111";
    case 'V':return "101101101101010";
    case 'K':return "101101110101101";
#endif
    case 'H':return "101101111101101";
    case 'T':return "111010010010010";
    case 'Q':return "111101101111001";
    case 'F':return "111100110100100";
    case 'L':return "100100100100111";
    case 'A':return "010101111101101";
    case 'E':return "111100110100111";
    case 'D':return "110101101101110";
    case 'Y':return "101101010010010";
    case 'R':return "110101110101101";
    case 'P':return "110101110100100";
    case 'M':return "101111111101101";
    case 'S':return "111100111001111";
    case 'I':return "111010010010111";
    case '+':return "000010111010000";
    case '-':return "000000111000000";
    case '.':return "000000000000010";
    case ',':return "000000000010100";
    default:return "000000000000000";
    }
}
void textV2(std::vector<unsigned char>& p,const char* s,int center,int y,
            int sx,int sy,unsigned char value,bool italic) {
    unsigned len=0;while(s[len])++len;
    int width=len?int(len)*(3*sx+sx)-sx:0;
    int x=center-(width+(italic?2:0))/2;
    for(unsigned i=0;i<len;++i)for(int row=0;row<5;++row)for(int col=0;col<3;++col)
        if(glyph(s[i])[row*3+col]=='1') {
            const char* shape=glyph(s[i]);
            const int left=x+int(i)*4*sx+col*sx+(italic?(4-row)/2:0),top=y+row*sy;
            // Keep one-pixel labels crisp. Soften only exposed corners of the
            // larger strokes; joined cells stay solid, with no internal seams.
            if(sx<2||sy<2){rect(p,left,top,sx,sy,value);continue;}
            const bool up=row>0&&shape[(row-1)*3+col]=='1';
            const bool down=row<4&&shape[(row+1)*3+col]=='1';
            const bool before=col>0&&shape[row*3+col-1]=='1';
            const bool after=col<2&&shape[row*3+col+1]=='1';
            for(int yy=0;yy<sy;++yy)for(int xx=0;xx<sx;++xx) {
                const bool corner=((xx==0&&!before)||(xx==sx-1&&!after))&&
                                  ((yy==0&&!up)||(yy==sy-1&&!down));
                unsigned hits=16;
                if(corner){
                    hits=0;
                    for(unsigned ay=0;ay<4;++ay)for(unsigned ax=0;ax<4;++ax){
                        double px=xx+(ax+.5)/4,py=yy+(ay+.5)/4;
                        if(xx==sx-1)px=sx-px;
                        if(yy==sy-1)py=sy-py;
                        const double dx=.65-px,dy=.65-py;
                        if(dx<=0||dy<=0||dx*dx+dy*dy<=.65*.65)++hits;
                    }
                }
                pixel(p,left+xx,top+yy,(value*hits+8)/16);
            }
        }
}
// Coverage sampling stays inside the native canvas; it adds edge shades, not
// output resolution. Opaque pixels preserve the existing RLE32 contract.
void roundedV2(std::vector<unsigned char>& p,double x,double y,double w,double h,
               double radius,unsigned char r,unsigned char g,unsigned char b) {
    for(int yy=int(y);yy<y+h&&yy<(int)H;++yy)for(int xx=int(x);xx<x+w&&xx<(int)W;++xx) {
        if(xx<0||yy<0)continue;
        unsigned hits=0;
        for(unsigned sy=0;sy<4;++sy)for(unsigned sx=0;sx<4;++sx) {
            double px=xx+(sx+0.5)/4,py=yy+(sy+0.5)/4;
            if(px<x||px>x+w||py<y||py>y+h)continue;
            double cx=px<x+radius?x+radius:(px>x+w-radius?x+w-radius:px);
            double cy=py<y+radius?y+radius:(py>y+h-radius?y+h-radius:py);
            double dx=px-cx,dy=py-cy;
            if(dx*dx+dy*dy<=radius*radius)++hits;
        }
        unsigned n=4*(yy*W+xx);
        const unsigned char c[]={b,g,r};
        for(unsigned k=0;k<3;++k)p[n+k]=(c[k]*hits+p[n+k]*(16-hits)+8)/16;
    }
}
}
#ifdef SUPRA_V22
// One renderer thread owns initialization. Fixed tiles retain the exact coverage
// samples and opaque background of roundedV2, without resampling each frame.
struct TachTiles {
    unsigned char pixels[24][2][10][7][4];
    TachTiles() {
        for(unsigned i=0;i<24;++i)for(unsigned lit=0;lit<2;++lit){
            std::vector<unsigned char> p(W*H*4,0);
            for(unsigned a=3;a<p.size();a+=4)p[a]=255;
            unsigned char r=90,g=210,b=255;
            if(i>=18){r=255;g=i>=22?40:(i>=20?100:170);b=0;}
            if(!lit){r/=7;g/=7;b/=7;}
            const double t=i/23.0,top=7.0*(1.0-t*t*(3.0-2.0*t));
            roundedV2(p,2+7.75*i,top,6,10.0-top,0.85,r,g,b);
            for(unsigned y=0;y<10;++y)std::memcpy(pixels[i][lit][y],&p[4*(y*W+int(2+7.75*i))],28);
        }
    }
    void draw(std::vector<unsigned char>& p,const Frame& f)const {
        for(unsigned i=0;i<24;++i)for(unsigned y=0;y<10;++y)
            std::memcpy(&p[4*(y*W+int(2+7.75*i))],pixels[i][f.tach[i].lit?1:0][y],28);
    }
};
#endif
#include "v23_bitmap.inc"
std::vector<unsigned char> render(const Frame& f,const V2WideOptions& o) {
    if(o.dashboardStyle>=1&&o.dashboardStyle<=
#ifdef SUPRA_V24
       4
#else
       3
#endif
       &&!o.menu)return renderV23(f,o);
    std::vector<unsigned char> p(W*H*4,0);
    for(unsigned i=3;i<p.size();i+=4)p[i]=255;
    if(!f.visible||!(f.rpm>=0&&f.rpm<=7700))return p;
    if(o.menu){
        textV2(p,"SHIFT LIGHT",115,1,2,2,200,false);
        colorRect(p,o.shiftMode==V2WideOptions::Steady?4:120,17,106,18,25,45,60);
        textV2(p,"STEADY",57,21,2,2,255,false);
        textV2(p,"FLASH",173,21,2,2,255,false);
        return p;
    }
#ifdef SUPRA_V22
    static const TachTiles tiles;tiles.draw(p,f);
#else
    for(unsigned i=0;i<24;++i) {
        unsigned char r=90,g=210,b=255;
        if(i>=18){r=255;g=i>=22?40:(i>=20?100:170);b=0;}
        if(!f.tach[i].lit){r/=7;g/=7;b/=7;}
        // Rising S-wave envelope: preserve the segment count and RPM mapping.
        // It is fixed geometry; RPM sweeps the illuminated front, not a clock.
        const double t=i/23.0,curve=t*t*(3.0-2.0*t);
        const double top=7.0*(1.0-curve);
#ifdef SUPRA_V22
        // Reserve a clear gutter before the now-live gear; keep all24 bars.
        roundedV2(p,2+7.75*i,top,6,10.0-top,0.85,r,g,b);
#else
        roundedV2(p,2+8*i,top,6,10.0-top,0.85,r,g,b);
#endif
    }
#endif
    bool shift=f.shiftLights>=5;
    bool on=shift&&(o.shiftMode==V2WideOptions::Steady||!o.shiftPhaseValid||o.nowMs<o.shiftOnsetMs||((o.nowMs-o.shiftOnsetMs)/125)%2==0);
    if(o.shiftEnabled)roundedV2(p,215,1,14,7,1.5,on?255:30,on?45:12,on?0:8);
    const Sample& gear=o.gear;
    const bool gearValid=o.gearValidated&&gear.valid&&o.nowMs>=gear.at&&o.nowMs-gear.at<=(o.gear.factoryDiagnostics?400U:300U)&&gear.value>=-3&&gear.value<=8&&gear.value==int(gear.value);
    char gearText[2]={'-',0};
    if(gearValid)gearText[0]=gear.value==-3?'D':gear.value==-2?'P':gear.value==-1?'R':gear.value==0?'N':char('0'+int(gear.value));
#ifdef SUPRA_V22
    // N/R/1-6 is self-identifying. Dropping the tiny G avoids a cramped G1 pair.
    textV2(p,gearText,201,0,3,2,gearValid?255:90,false);
#else
    textV2(p,"G",196,3,1,1,150,false);
    textV2(p,gearText,205,0,3,2,gearValid?255:90,false);
#endif
    const char* labels[]={"RPM","PSI","HP","TQ"};
    const int centers[]={28,85,142,201};
    char values[4][16];::snprintf(values[0],16,"%.0f",f.rpm);
    bool boost=f.boostVisible&&f.boostPsi>=-30&&f.boostPsi<=60;
    if(boost)::snprintf(values[1],16,"%.1f",f.boostPsi);else ::snprintf(values[1],16,"--.-");
    const Sample samples[]={o.horsepower,o.torqueLbFt};
    bool valid[4]={true,boost,false,false};
    for(unsigned i=0;i<2;++i){
        const Sample& a=samples[i];valid[i+2]=o.performanceValidated&&a.valid&&o.nowMs>=a.at&&o.nowMs-a.at<=300&&a.value>=0&&a.value<=2000;
        if(valid[i+2])::snprintf(values[i+2],16,"%.0f",a.value);else ::snprintf(values[i+2],16,"---");
    }
    for(unsigned i=0;i<4;++i){
#ifdef SUPRA_V22
        // Three clear rows below tach/gear, then values, then their labels.
        // This keeps the top gear from looking like a torque value/label pair.
        textV2(p,values[i],centers[i],13,2,3,valid[i]?255:90,false);
        textV2(p,labels[i],centers[i],30,1,1,150,false);
        if(i)colorRect(p,57*i,13,1,15,35,35,35);
#else
        textV2(p,labels[i],centers[i],11,1,1,150,false);
        textV2(p,values[i],centers[i],19,2,3,valid[i]?255:90,false);
        if(i)colorRect(p,57*i,12,1,22,35,35,35);
#endif
    }
    if(o.simulated)textV2(p,"SIM",181,10,1,1,180,false);
    return p;
}
#ifdef SUPRA_MINIMAL_HUD
#include "minimal_bitmap.inc"
#endif
} // wide_v2
std::vector<unsigned char> tachBitmapV2Wide(const Frame& f,const V2WideOptions& o) { return wide_v2::render(f,o); }
#ifdef SUPRA_MINIMAL_HUD
std::vector<unsigned char> minimalHudBitmap(const Frame& f,const V2WideOptions& o,const Sample& speed,const MinimalOptions& m,MinimalSpeedAlert& alert){return wide_v2::renderMinimal(f,o,speed,m,alert);}
#endif
std::vector<unsigned char> tachBitmapV2Wide(const Frame& f) { return wide_v2::render(f,V2WideOptions()); }
}
