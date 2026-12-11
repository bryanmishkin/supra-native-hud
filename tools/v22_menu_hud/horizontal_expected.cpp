// Offline reference pixels only; the evidence image must come from the receiver.
#include "minimal_hud.hpp"
#include <cassert>
#include <cstdlib>
#include <fstream>
using namespace supra;
int main(int argc,char** argv){
 assert(argc==12);
 Frame f;f.visible=true;f.rpm=atoi(argv[2]);f.sampleAt=1000;f.shiftLights=atoi(argv[4])?5:0;
 V2WideOptions o;o.nowMs=1000;o.gearValidated=true;o.gear.factoryDiagnostics=true;
 o.gear.value=atoi(argv[3]);o.gear.valid=o.gear.value!=-999;o.gear.at=1000;
 o.tachColor=atoi(argv[7]);for(unsigned i=0;i<3;++i)o.warningColors[i]=atoi(argv[8+i]);o.shiftRpm=atoi(argv[11]);
 MinimalOptions m;m.mode=ShiftCueTach;m.tachStyle=MinimalBar;m.brightness=atoi(argv[5]);m.shiftColor=atoi(argv[6]);
 MinimalSpeedAlert alert;std::vector<unsigned char> p=minimalHudBitmap(f,o,Sample(),m,alert);
 std::ofstream out(argv[1],std::ios::binary);assert(out);
 // Renderer output is BGRA; compare with RGB PNG scanout after the existing
 // wire encoder's red/blue conversion.
 for(unsigned i=0;i<p.size();i+=4){out.put(p[i+2]);out.put(p[i+1]);out.put(p[i]);}
 assert(out);
}
