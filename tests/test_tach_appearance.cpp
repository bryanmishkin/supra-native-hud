#include "tach_bitmap.hpp"
#include <cassert>
#include <limits>
#include <set>
using namespace supra;
typedef std::vector<unsigned char> Pixels;
static Frame fixture(double rpm=4250) {
    Config c;c.maxRpm=7000;c.shiftRpm=6700;c.thresholdsValidated=true;
    Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;
    in.rpm.valid=true;in.rpm.at=1000;in.rpm.value=rpm;
    HudCore core(c);Update u=core.update(in,1000);assert(u.action==Present);
    u.frame.boostVisible=true;u.frame.boostPsi=12.4;return u.frame;
}
static V2WideOptions options(unsigned style) {
    V2WideOptions o;o.dashboardStyle=style;o.shiftRpm=6700;o.nowMs=1000;
    o.gearValidated=o.performanceValidated=true;
    o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
    o.gear.at=o.horsepower.at=o.torqueLbFt.at=1000;
    o.gear.value=3;o.horsepower.value=259;o.torqueLbFt.value=320;return o;
}
static void opaque(const Pixels& p) {
    assert(p.size()==230*36*4);
    for(unsigned i=3;i<p.size();i+=4)assert(p[i]==255);
}
static bool sameRect(const Pixels& a,const Pixels& b,unsigned x0,unsigned y0,unsigned x1,unsigned y1) {
    for(unsigned y=y0;y<y1;++y)for(unsigned x=x0;x<x1;++x)for(unsigned c=0;c<4;++c)
        if(a[4*(y*230+x)+c]!=b[4*(y*230+x)+c])return false;
    return true;
}
static void black(const Pixels& p) {
    opaque(p);for(unsigned i=0;i<p.size();++i)assert(p[i]==(i%4==3?255:0));
}
int main() {
    Frame f=fixture();std::set<Pixels> styles;
    const double nan=std::numeric_limits<double>::quiet_NaN();
    for(unsigned style=0;style<3;++style){
        V2WideOptions o=options(style);Pixels base=tachBitmapV2Wide(f,o);opaque(base);styles.insert(base);
        // Color only affects the intended tach region, not the readings or cue.
        std::set<Pixels> colors;
        for(unsigned color=0;color<6;++color){
            o.tachColor=color;Pixels p=tachBitmapV2Wide(f,o);opaque(p);colors.insert(p);
            for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x){
                bool allowed=style==V2StyleBasic?y<10&&x<155:
                    style==V2StyleOrbit?x<36:y>=30&&y<35&&(x<80||x>=150);
                if(!allowed)assert(sameRect(base,p,x,y,x+1,y+1));
            }
        }
        assert(colors.size()==6);o.tachColor=999;assert(tachBitmapV2Wide(f,o)==base);o.tachColor=0;
        // Eight manual gear states render distinctly. Stale/future/invalid equals unavailable.
        std::set<Pixels> gears;
        for(int gear=-1;gear<=6;++gear){o.gear.value=gear;Pixels p=tachBitmapV2Wide(f,o);opaque(p);gears.insert(p);}
        assert(gears.size()==8);o.gear.value=3;o.gear.valid=false;
        const Pixels missingGear=tachBitmapV2Wide(f,o);o.gear.valid=true;
        o.gear.at=699;assert(tachBitmapV2Wide(f,o)==missingGear);
        o.gear.at=1001;assert(tachBitmapV2Wide(f,o)==missingGear);o.gear.at=1000;
        o.gear.value=nan;assert(tachBitmapV2Wide(f,o)==missingGear);
        o.gear.value=9;assert(tachBitmapV2Wide(f,o)==missingGear);o.gear.value=3;
        // Freshness remains per-field and never formats NaN as a number.
        o.horsepower.valid=false;Pixels missingHp=tachBitmapV2Wide(f,o);o.horsepower.valid=true;
        o.horsepower.at=699;assert(tachBitmapV2Wide(f,o)==missingHp);o.horsepower.at=1000;
        o.horsepower.value=nan;assert(tachBitmapV2Wide(f,o)==missingHp);o.horsepower.value=259;
        o.torqueLbFt.valid=false;Pixels missingTq=tachBitmapV2Wide(f,o);o.torqueLbFt.valid=true;
        o.torqueLbFt.at=1001;assert(tachBitmapV2Wide(f,o)==missingTq);o.torqueLbFt.at=1000;
        o.torqueLbFt.value=2001;assert(tachBitmapV2Wide(f,o)==missingTq);o.torqueLbFt.value=320;
        f.boostVisible=false;Pixels missingBoost=tachBitmapV2Wide(f,o);f.boostVisible=true;
        f.boostPsi=nan;assert(tachBitmapV2Wide(f,o)==missingBoost);
        f.boostPsi=-31;assert(tachBitmapV2Wide(f,o)==missingBoost);f.boostPsi=12.4;
        // Shift enable and phase apply in each view, independently of palette.
        Frame high=fixture(7000);o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;
        o.nowMs=1000;Pixels on=tachBitmapV2Wide(high,o);o.nowMs=1125;Pixels off=tachBitmapV2Wide(high,o);assert(on!=off);
        o.nowMs=1250;assert(tachBitmapV2Wide(high,o)==on);
        o.nowMs=1000;o.shiftEnabled=false;const Pixels disabled=tachBitmapV2Wide(high,o);
        o.nowMs=1125;assert(tachBitmapV2Wide(high,o)==disabled);o.nowMs=1000;o.shiftEnabled=true;
        for(unsigned color=1;color<6;++color){
            o.tachColor=color;const Pixels colored=tachBitmapV2Wide(high,o);
            if(style==V2StyleBasic)assert(sameRect(on,colored,215,0,230,10));
            else if(style==V2StyleOrbit)assert(on==colored); // Full arc is the fixed-color cue.
            else assert(sameRect(on,colored,97,0,134,28));
        }
        o=options(style);o.horsepower.value=o.torqueLbFt.value=2000;f.boostPsi=-30;
        for(int gear=-1;gear<=6;++gear){o.gear.value=gear;opaque(tachBitmapV2Wide(f,o));}
        f.boostPsi=12.4;
        Frame invalid=f;invalid.visible=false;black(tachBitmapV2Wide(invalid,o));
        invalid.visible=true;invalid.rpm=nan;black(tachBitmapV2Wide(invalid,o));
        invalid.rpm=7701;black(tachBitmapV2Wide(invalid,o));
        invalid.rpm=-1;black(tachBitmapV2Wide(invalid,o));
    }
    assert(styles.size()==3);
    // Basic: only the lower gear cell changes, with the cleared band preserved.
    V2WideOptions a=options(V2StyleBasic),b=a;b.gear.value=4;
    Pixels pa=tachBitmapV2Wide(f,a),pb=tachBitmapV2Wide(f,b);
    assert(pa!=pb);assert(sameRect(pa,pb,0,0,230,13));assert(sameRect(pa,pb,0,13,184,36));
    for(unsigned y=10;y<13;++y)for(unsigned x=0;x<230;++x)for(unsigned c=0;c<3;++c)assert(pa[4*(y*230+x)+c]==0);
    b=a;b.dashboardStyle=999;assert(tachBitmapV2Wide(f,b)==pa);
    // Configured Converge threshold affects fill; it does not invent a shift state.
    a=options(V2StyleConverge);b=a;b.shiftRpm=5000;
    assert(tachBitmapV2Wide(f,a)!=tachBitmapV2Wide(f,b));
    assert(sameRect(tachBitmapV2Wide(f,a),tachBitmapV2Wide(f,b),97,0,134,28));
    // Invalid scale options fall back rather than dividing by zero or indexing outside geometry.
    a=options(V2StyleOrbit);b=a;b.maxRpm=nan;assert(tachBitmapV2Wide(f,a)==tachBitmapV2Wide(f,b));
    b.maxRpm=0;assert(tachBitmapV2Wide(f,a)==tachBitmapV2Wide(f,b));
}
