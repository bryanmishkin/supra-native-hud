// Offline only: canonical samples -> candidate formatter -> production renderer
// -> existing production RLE encoder. No transport, car access, or requests.
#include "metric_catalog.hpp"
#include "tach_bitmap.hpp"
#include "standalone_wire.hpp"
#include <fstream>
#include <sstream>
#include <iostream>
#include <stdexcept>
#include <sys/stat.h>

using namespace supra;
static void save(const std::string& path,const Bytes& bytes) {
    struct stat st;if(!lstat(path.c_str(),&st))throw std::runtime_error("Refusing existing output");
    std::ofstream f(path.c_str(),std::ios::binary);f.write(reinterpret_cast<const char*>(&bytes[0]),bytes.size());f.close();
    if(!f.good())throw std::runtime_error("Cannot save complete frame");
}
int main(int argc,char** argv){
    if(argc!=2){std::cerr<<"usage: render_metric_replay NEW_OUTPUT_DIRECTORY\n";return 64;}
    if(mkdir(argv[1],0700)){std::cerr<<"Output must be a new directory\n";return 65;}
    const double values[]={0,6500,14.5,400,450,6,96,0,103,14.840,99};
    Frame f;f.visible=true;f.rpm=6500;f.boostVisible=true;f.boostPsi=14.5;f.shiftLights=5;
    std::ofstream manifest((std::string(argv[1])+"/frames.csv").c_str());
    manifest<<"index,style,scenario,slot0,slot1,slot2,slot3,slot4\n";
    unsigned index=0;
    for(unsigned style=1;style<=3;++style){
        // Ten rotations cover each of ten metrics in each of five positions.
        for(unsigned scenario=0;scenario<13;++scenario){
            V2WideOptions options;options.dashboardStyle=style;options.metricSlotsEnabled=true;
            options.nowMs=1000;options.shiftMode=V2WideOptions::Steady;
            MetricSlot slots[5];
            for(unsigned i=0;i<5;++i){
                slots[i]=MetricSlot(static_cast<MetricId>(1+(scenario+i)%10));
                if(scenario>=10){
                    const MetricId ids[]={MetricBoost,MetricOil,MetricCoolant,MetricVoltage,MetricGear};
                    slots[i]=MetricSlot(ids[i]);
                    if(i==1||i==2)slots[i].unit=MetricFahrenheit;
                    if(i==0)slots[i].unit=MetricKpa;
                }
                Sample input;input.valid=true;input.at=1000;input.value=values[slots[i].metric];
                if(scenario==11&&i==1)input.at=600; // old source timestamp
                if(scenario==12&&i==3)slots[i]=MetricSlot(MetricOff);
                formatMetric(slots[i],input,true,1000,300,options.metricSlots[i]);
            }
            const Bytes pixels=tachBitmapV2Wide(f,options);
            const Bytes encoded=encodeRle(pixels,true); // existing Supra color correction
            char name[40];snprintf(name,sizeof(name),"frame-%03u",index);
            const std::string base=std::string(argv[1])+"/"+name;
            save(base+".bgra",pixels);save(base+".rle",encoded);
            manifest<<index<<','<<style<<','<<(scenario<10?"rotation":scenario==10?"units":scenario==11?"stale-oil":"off-voltage");
            for(unsigned i=0;i<5;++i)manifest<<','<<metricDefinition(slots[i].metric)->key;
            manifest<<'\n';++index;
        }
    }
    manifest.close();if(!manifest.good())return 66;
    std::cout<<"Generated "<<index<<" complete230x36 synthetic frames and production RLE payloads\n";
    return 0;
}
