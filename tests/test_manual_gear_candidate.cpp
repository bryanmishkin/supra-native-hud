#include "manual_gear_candidate.hpp"
#include "tach_bitmap.hpp"
#include <cassert>
#include <cstdio>
#include <fstream>
#include <set>
#include <string>
int main(int argc,char** argv){
    std::set<unsigned> valid={0x03,0x0c,0x30,0x81,0x82,0x84,0x88,0x90,0xa0,0xc0};
    supra::Frame f;f.visible=true;f.rpm=2000;
    for(unsigned i=0;i<24;++i)f.tach[i].lit=i<7;
    supra::V2WideOptions o;o.nowMs=1000;o.simulated=true;
    const auto blank=supra::tachBitmapV2Wide(f,o);
    std::set<std::vector<unsigned char> > distinct;
    unsigned checks=0;
    for(unsigned raw=0;raw<256;++raw){
        unsigned char reply[]={0x62,0x59,0x40,(unsigned char)raw};
        auto s=supra::decodeManualGear5940(reply,sizeof reply,1000);
        assert(s.raw==raw);
        assert(!supra::manualGearDisplay(s,1000).valid); // disabled by default
        auto value=supra::manualGearDisplay(s,1000,true);
        assert(value.valid==(valid.count(raw)!=0));
        assert(supra::verifiedManualGearDisplay(s,1000).valid==(valid.count(raw)!=0&&raw!=0x03&&raw!=0x30));
        if(value.valid){
            assert(supra::manualGearDisplay(s,1300,true).valid);
            assert(!supra::manualGearDisplay(s,1301,true).valid);
            assert(!supra::manualGearDisplay(s,999,true).valid);
        }
        o.gearValidated=true;o.gear=value;o.nowMs=1000;
        auto pixels=supra::tachBitmapV2Wide(f,o);
        assert((pixels!=blank)==value.valid);
        if(value.valid)distinct.insert(pixels);
        if(argc==2&&(valid.count(raw)||raw==1||raw==0x3f||raw==0xff)){
            char name[32];std::snprintf(name,sizeof name,"/raw-%02x.bgra",raw);
            std::ofstream file(std::string(argv[1])+name,std::ios::binary);
            file.write((const char*)pixels.data(),pixels.size());assert(file.good());
        }
        ++checks;
    }
    assert(distinct.size()==8); // N, R, 1..6; neutral gates draw identically
    for(unsigned bit=0;bit<6;++bit){
        auto s=supra::decodeManualLever(0x80|(1u<<bit),1000);
        assert(s.state==supra::LeverEngaged&&s.gear==int(bit)+1);
        assert(supra::decodeManualLever(1u<<bit,1000).state==supra::LeverSynchronizing);
    }
    assert(supra::decodeManualLever(0xc0,1000).gear==-1);
    assert(supra::decodeManualLever(256,1000).state==supra::LeverUnknown);
    unsigned char p[]={0x62,0x59,0x40,0x81,0};
    for(unsigned n=0;n<6;++n)if(n!=4)assert(!supra::manualGearDisplay(supra::decodeManualGear5940(p,n,1000),1000,true).valid);
    assert(supra::decodeManualGear5940(nullptr,4,1000).state==supra::LeverUnknown);
    for(unsigned i=0;i<3;++i){p[i]^=1;assert(supra::decodeManualGear5940(p,4,1000).state==supra::LeverUnknown);p[i]^=1;}
    // A rejected/new invalid response clears the previous value; no stale reuse.
    auto current=supra::decodeManualGear5940(p,4,1000);
    assert(supra::manualGearDisplay(current,1000,true).valid);
    unsigned char negative[]={0x7f,0x22,0x31};
    current=supra::decodeManualGear5940(negative,3,1001);
    assert(!supra::manualGearDisplay(current,1001,true).valid);
    std::printf("%u raw cases; 8 distinct rendered states; malformed, stale, future and disabled controls passed\n",checks);
}
