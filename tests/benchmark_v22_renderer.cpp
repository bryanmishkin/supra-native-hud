// Full-pixel digest plus wall-clock rendering measurement; deterministic inputs.
#include "tach_bitmap.hpp"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
using namespace supra;
static double ns(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return double(t.tv_sec)*1e9+t.tv_nsec;}
int main(int argc,char** argv){
 unsigned count=argc>1?atoi(argv[1]):20000;uint64_t hash=1469598103934665603ULL;double rendering=0;
 for(unsigned n=0;n<count;++n){Frame f;f.visible=n%97!=0;f.rpm=n%7701;f.boostVisible=n%5;f.boostPsi=int(n%600)/10.0-10;f.shiftLights=n%2?5:0;
 for(unsigned i=0;i<24;++i)f.tach[i].lit=i<(n%25);
 V2WideOptions o;o.nowMs=n*10;o.shiftMode=n%3?V2WideOptions::Flash:V2WideOptions::Steady;o.shiftEnabled=n%11;o.shiftOnsetMs=o.nowMs>500?o.nowMs-500:0;o.shiftPhaseValid=true;
 o.performanceValidated=o.gearValidated=true;o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
 o.gear.value=int(n%8)-1;o.horsepower.value=n%600;o.torqueLbFt.value=n%700;o.gear.at=o.horsepower.at=o.torqueLbFt.at=o.nowMs;o.menu=n%101==0;o.simulated=n%109==0;
 o.dashboardStyle=argc>2?atoi(argv[2]):0;o.tachColor=n%6;
 const double begin=ns();std::vector<unsigned char> p=tachBitmapV2Wide(f,o);rendering+=ns()-begin;
 for(unsigned i=0;i<p.size();++i){hash^=p[i];hash*=1099511628211ULL;}
 }
 printf("{\"frames\":%u,\"complete_pixel_fnv64\":\"%016llx\",\"mean_render_us\":%.3f}\n",count,(unsigned long long)hash,rendering/count/1000);
}
