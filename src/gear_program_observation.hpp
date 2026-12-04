#ifndef SUPRA_GEAR_PROGRAM_OBSERVATION_HPP
#define SUPRA_GEAR_PROGRAM_OBSERVATION_HPP
#include "most/ids.hpp"
#include "most/registry.hpp"

namespace supra {
// Native CANDevicesHybrid::GearboxProgramDisplay, C0 / registry instance / D09.
// Field meaning and manual-car availability remain unverified. Never convert
// field1 into a displayed gear on the strength of its name or numeric range.
struct GearProgramRaw {
    bool valid;
    unsigned field[9];
    GearProgramRaw():valid(false) { for(unsigned i=0;i<9;++i)field[i]=0; }
};
inline bool decodeGearProgram(const nbt::most::View& m, unsigned self,
                             unsigned provider, unsigned instance, GearProgramRaw& out) {
    if(!self || !provider || nbt::most::classify(m)!=nbt::most::kNormal ||
       m.src!=provider || m.dst!=self || m.fblock!=0xc0 ||
       m.inst!=instance || m.fkt!=0xd09) return false;
    out=GearProgramRaw();
    if(m.op!=nbt::most::kOpStatus || m.len!=12 || !m.data ||
       m.data[0]>7 || m.data[1]>15) return true;
    for(unsigned i=0;i<6;++i)out.field[i]=m.data[i];
    for(unsigned i=0;i<3;++i)out.field[6+i]=(unsigned(m.data[6+i*2])<<8)|m.data[7+i*2];
    out.valid=true;
    return true;
}

// Only registry-resolved C0 instances and the established 05/00 control.
// Duplicate/ambiguous keys and excessive provider inventories fail closed.
inline bool gearObservationTargets(const std::vector<nbt::most::RegistryEntry>& registry,
                                   std::vector<nbt::most::RegistryEntry>& targets) {
    targets.clear();
    for(size_t i=0;i<registry.size();++i) {
        const nbt::most::RegistryEntry& e=registry[i];
        if((e.key>>8)!=0xc0 && e.key!=0x0500) continue;
        if(!e.address || e.address==0xffff || targets.size()>=16) {targets.clear();return false;}
        for(size_t j=0;j<targets.size();++j)if(targets[j].key==e.key){targets.clear();return false;}
        targets.push_back(e);
    }
    return !targets.empty();
}
}
#endif
