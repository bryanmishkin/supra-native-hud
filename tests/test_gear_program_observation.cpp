#include "gear_program_observation.hpp"
#include <cassert>
#include <cstring>
using namespace nbt::most;
int main(){
    unsigned char bytes[]={1,6,0x12,0x34,0x56,0x78,0x12,0x34,0xab,0xcd,0xff,0xff};
    View m;std::memset(&m,0,sizeof(m));m.varTag=2;m.src=0x5000;m.dst=0x2021;m.fblock=0xc0;m.inst=3;m.fkt=0xd09;m.op=kOpStatus;m.data=bytes;m.len=12;
    supra::GearProgramRaw raw;
    for(unsigned a=0;a<256;++a)for(unsigned b=0;b<256;++b){
        bytes[0]=a;bytes[1]=b;
        assert(supra::decodeGearProgram(m,0x2021,0x5000,3,raw));
        assert(raw.valid==(a<=7&&b<=15));
        if(raw.valid)assert(raw.field[1]==b&&raw.field[6]==0x1234&&raw.field[7]==0xabcd&&raw.field[8]==0xffff);
    }
    bytes[0]=1;bytes[1]=6;
    for(unsigned length=0;length<20;++length){m.len=length;assert(supra::decodeGearProgram(m,0x2021,0x5000,3,raw));assert(raw.valid==(length==12));}
    m.len=12;m.data=0;assert(supra::decodeGearProgram(m,0x2021,0x5000,3,raw)&&!raw.valid);m.data=bytes;
    m.op=kOpError;assert(supra::decodeGearProgram(m,0x2021,0x5000,3,raw)&&!raw.valid);m.op=kOpStatus;
    assert(supra::decodeGearProgram(m,0x2021,0x5000,3,raw)&&raw.valid);
    assert(!supra::decodeGearProgram(m,0x2021,0x5000,1,raw)&&raw.valid);
    assert(!supra::decodeGearProgram(m,0x2022,0x5000,3,raw)&&raw.valid);
    assert(!supra::decodeGearProgram(m,0x2021,0x5001,3,raw)&&raw.valid);
    m.fkt=0x228;assert(!supra::decodeGearProgram(m,0x2021,0x5000,3,raw)&&raw.valid);m.fkt=0xd09;
    m.varTag=1;assert(!supra::decodeGearProgram(m,0x2021,0x5000,3,raw)&&raw.valid);
    std::vector<RegistryEntry> registry,targets;assert(!supra::gearObservationTargets(registry,targets));
    RegistryEntry e;e.key=0xc003;e.address=0x5000;registry.push_back(e);
    e.key=0x0500;registry.push_back(e);e.key=0x8100;registry.push_back(e);
    assert(supra::gearObservationTargets(registry,targets)&&targets.size()==2);
    registry.push_back(registry[0]);assert(!supra::gearObservationTargets(registry,targets)&&targets.empty());registry.pop_back();
    registry[0].address=0;assert(!supra::gearObservationTargets(registry,targets)&&targets.empty());
    registry.clear();for(unsigned i=0;i<17;++i){e.key=0xc000+i;e.address=0x5000;registry.push_back(e);}
    assert(!supra::gearObservationTargets(registry,targets)&&targets.empty());
}
