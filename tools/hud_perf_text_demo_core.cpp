// Offline simulated-input adapter for the existing performance HUD core.
// No vehicle transport and no production telemetry-validation claim.
#include "../src/hud_core.hpp"
#include <iostream>
#include <iomanip>
int main() {
    supra::Config cfg;cfg.maxRpm=7000;cfg.shiftRpm=6500;cfg.thresholdsValidated=true;
    cfg.boostValidated=true;cfg.staleMs=300;cfg.frameMs=100;
    supra::HudCore core(cfg);
    unsigned long long now;double rpm,map,ambient;int rpmValid,boostValid,overlay;
    while(std::cin>>now>>rpm>>map>>ambient>>rpmValid>>boostValid>>overlay) {
        supra::Input in;in.connected=true;in.ownershipConfirmed=true;in.overlayStateKnown=true;
        in.factoryOverlay=overlay!=0;
        in.rpm.value=rpm;in.rpm.at=now;in.rpm.valid=rpmValid!=0;
        in.manifoldKpa.value=map;in.manifoldKpa.at=now;in.manifoldKpa.valid=boostValid!=0;
        in.ambientKpa.value=ambient;in.ambientKpa.at=now;in.ambientKpa.valid=boostValid!=0;
        supra::Update u=core.update(in,now);unsigned segments=0;
        for(unsigned i=0;i<24;++i)if(u.frame.visible && u.frame.tach[i].lit)++segments;
        std::cout<<"{\"action\":"<<u.action<<",\"visible\":"<<(u.frame.visible?"true":"false")
            <<",\"rpm\":"<<u.frame.rpm<<",\"segments\":"<<segments<<",\"shift_lights\":"<<u.frame.shiftLights
            <<",\"boost_visible\":"<<(u.frame.boostVisible?"true":"false")
            <<",\"boost_psi\":"<<std::fixed<<std::setprecision(2)<<u.frame.boostPsi<<"}"<<std::endl;
    }
}
