// Offline synthetic C++ rendering only. No vehicle connection or installation.
#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include <fstream>
#include <iostream>
#include <string>
int main(int argc,char** argv) {
    if(argc!=2){std::cerr<<"usage: tach-appearance-demo EXISTING_OUTPUT_DIRECTORY\n";return 2;}
    for(unsigned style=0;style<3;++style)for(unsigned color=0;color<6;++color)
        for(unsigned high=0;high<2;++high){
            supra::Config c;c.maxRpm=7000;c.shiftRpm=6700;c.thresholdsValidated=true;
            supra::Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;
            in.rpm.valid=true;in.rpm.value=high?6700:4250;in.rpm.at=1000;
            supra::HudCore core(c);supra::Update u=core.update(in,1000);
            if(u.action!=supra::Present)return 3;
            u.frame.boostVisible=true;u.frame.boostPsi=high?18.6:12.4;
            supra::V2WideOptions o;o.dashboardStyle=style;o.tachColor=color;
            o.maxRpm=c.maxRpm;o.shiftRpm=c.shiftRpm;o.nowMs=1000;
            o.gearValidated=o.performanceValidated=true;
            o.gear.valid=o.horsepower.valid=o.torqueLbFt.valid=true;
            o.gear.at=o.horsepower.at=o.torqueLbFt.at=1000;
            o.gear.value=3;o.horsepower.value=high?396:259;o.torqueLbFt.value=high?310:320;
            const std::vector<unsigned char> p=supra::tachBitmapV2Wide(u.frame,o);
            const std::string file=std::string(argv[1])+"/"+supra::dashboardStyleName(style)+"-"+
                supra::tachColorName(color)+(high?"-shift.bgra":"-normal.bgra");
            std::ofstream out(file.c_str(),std::ios::binary);
            out.write(reinterpret_cast<const char*>(&p[0]),p.size());out.close();
            if(!out){std::cerr<<"Cannot write "<<file<<"\n";return 4;}
        }
    std::cout<<"36 synthetic 230x36 opaque BGRA frames; 6700 RPM illustrative shift threshold.\n";
    return 0;
}
