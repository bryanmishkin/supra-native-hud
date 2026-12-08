// Offline source-rendered controls. No transport or target connection.
#include "tach_bitmap.hpp"
#include "standalone_wire.hpp"
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <sys/stat.h>
#include <stdio.h>
using namespace supra;
static void save(const std::string& name,const Bytes& bytes) {
    std::ofstream f(name.c_str(),std::ios::binary);
    f.write(reinterpret_cast<const char*>(&bytes[0]),bytes.size());
    f.close();if(!f.good())throw std::runtime_error("Incomplete output");
}
int main(int argc,char** argv) {
    if(argc!=2){std::cerr<<"usage: render-routing-frames NEW_DIRECTORY\n";return 64;}
    if(mkdir(argv[1],0700)){std::cerr<<"Output must be new\n";return 65;}
    std::ofstream rows((std::string(argv[1])+"/frames.csv").c_str());
    rows<<"key,width,height,rpm,boost_psi,power,torque,gear,source\n";
    for(unsigned index=0;index<32;++index) {
        Config config;config.maxRpm=7000;config.shiftRpm=6500;
        config.thresholdsValidated=config.boostValidated=true;
        Input input;input.ownershipConfirmed=input.overlayStateKnown=input.connected=true;
        input.rpm.valid=input.manifoldKpa.valid=input.ambientKpa.valid=true;
        input.rpm.at=input.manifoldKpa.at=input.ambientKpa.at=1000;
        input.rpm.value=1800+143*index;input.ambientKpa.value=100;
        input.manifoldKpa.value=100+(1.0+.5*index)/0.1450377377;
        HudCore core(config);const Update update=core.update(input,1000);
        if(update.action!=Present)throw std::runtime_error("Fixture did not pass source gates");
        const Frame& f=update.frame;
        V2WideOptions o;o.dashboardStyle=1;o.shiftEnabled=false;
        o.nowMs=1000;o.performanceValidated=true;o.gearValidated=true;
        o.horsepower.valid=o.torqueLbFt.valid=o.gear.valid=true;
        o.horsepower.at=o.torqueLbFt.at=o.gear.at=1000;
        o.horsepower.value=150+7*index;o.torqueLbFt.value=180+8*index;
        o.gear.value=1+index%6;
        for(unsigned wide=0;wide<2;++wide) {
            const Bytes raw=wide?tachBitmapV2Wide(f,o):tachBitmapV2(f);
            const Bytes rle=encodeRle(raw,true);
            char key[40];snprintf(key,sizeof(key),"%s-%03u",wide?"wide":"narrow",index);
            const std::string stem=std::string(argv[1])+"/"+key;
            save(stem+".bgra",raw);save(stem+".rle",rle);
            rows<<key<<','<<(wide?230:150)<<",36,"<<f.rpm<<','<<f.boostPsi<<','
                <<o.horsepower.value<<','<<o.torqueLbFt.value<<','<<o.gear.value<<','
                <<(wide?"current_SUPRA_V22_Wave":"current_150px_V2_renderer")<<'\n';
        }
    }
    rows.close();if(!rows.good())return 66;
    std::cout<<"64 distinct source-rendered fixtures and production RLE payloads\n";
    return 0;
}
