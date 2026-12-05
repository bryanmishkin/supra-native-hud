#ifndef SUPRA_MANUAL_GEAR_CANDIDATE_HPP
#define SUPRA_MANUAL_GEAR_CANDIDATE_HPP
#include "hud_core.hpp"
#include <stddef.h>
namespace supra {
// Offline candidate only; not included by the installed worker. DME8xx SGBD
// names DID5940 as GbxPos_numLvrPos. Exact Supra support remains unmeasured.
// This is a lever-position bit field, not Vehicle05/228 or an RPM estimate.
enum LeverState { LeverUnknown, LeverNeutral, LeverEngaged, LeverSynchronizing,
                  LeverUnlearned };
struct ManualLever {
    LeverState state; unsigned raw; int gear; uint64_t at;
    ManualLever():state(LeverUnknown),raw(0),gear(0),at(0){}
};
inline ManualLever decodeManualLever(unsigned raw,uint64_t at) {
    ManualLever s;s.raw=raw;s.at=at;
    if(raw>255)return s;
    if(raw==0x3f){s.state=LeverUnlearned;return s;}
    if(raw==0x03||raw==0x0c||raw==0x30){s.state=LeverNeutral;return s;}
    const unsigned position=raw&0x7f;
    if(!position||(position&(position-1)))return s;
    s.gear=-1;
    for(unsigned i=0;i<6;++i)if(position==(1u<<i))s.gear=int(i)+1;
    s.state=(raw&0x80)?LeverEngaged:LeverSynchronizing;
    return s;
}
inline ManualLever decodeManualGear5940(const unsigned char* p,size_t n,uint64_t at) {
    if(!p||n!=4||p[0]!=0x62||p[1]!=0x59||p[2]!=0x40)return ManualLever();
    return decodeManualLever(p[3],at);
}
inline Sample manualGearDisplay(const ManualLever& s,uint64_t now,
                                bool mappingValidated=false) {
    Sample out;out.at=s.at;
    if(!mappingValidated||now<s.at||now-s.at>300)return out;
    if(s.state==LeverEngaged||s.state==LeverNeutral){
        out.value=s.gear;out.valid=true;
    }
    return out;
}
}
#endif
