#ifndef SUPRA_BOOST_INPUT_HPP
#define SUPRA_BOOST_INPUT_HPP
#include "hud_core.hpp"
#include <stddef.h>
#ifdef SUPRA_DIAGNOSTIC_ISOLATION
#include "factory_sport_readings.hpp"
#endif
#ifdef SUPRA_V24
#include "display_metrics.hpp"
#endif
#ifdef SUPRA_V22
#include "manual_gear_candidate.hpp"
#endif
namespace supra {
inline const char* pressureRejection(unsigned did,const unsigned char* p,size_t n,
                                    uint64_t requested,uint64_t received,uint64_t previous=0) {
    if(!p)return "missing_payload";
    if(n==3&&p[0]==0x7f&&p[1]==0x22)return "uds_negative_response";
    if(n!=5)return "payload_length";
    if(p[0]!=0x62)return "response_service";
    if(p[1]!=(did>>8)||p[2]!=(did&255))return "response_did";
    if(received<requested)return "clock_order";
    if(received-requested>100)return "response_late";
    if(requested<previous)return "sample_order";
    unsigned raw=unsigned(p[3])*256+p[4];
    if(raw==0||raw==65535)return "raw_sentinel";
    if(did!=0x4201&&did!=0x4205)return "unsupported_did";
    double value=raw/(did==0x4201?256.0:128.0);
    if(did==0x4201?(value<50||value>120):(value<=0||value>400))return "pressure_range";
    return 0;
}
// Candidate conversions corroborated only at one near-ambient operating point.
// Exact UDS positive reply, original request timestamp and bounded latency.
inline bool pressureCandidate(Sample& out,unsigned did,const unsigned char* p,
                              size_t n,uint64_t requested,uint64_t received) {
    out.valid=false;
    if(pressureRejection(did,p,n,requested,received,out.at))return false;
    unsigned raw=unsigned(p[3])*256+p[4];
    if(raw==0||raw==65535||(did!=0x4201&&did!=0x4205))return false;
    double value=raw/(did==0x4201?256.0:128.0);
    if(did==0x4201?(value<50||value>120):(value<=0||value>400))return false;
    out.value=value;out.at=requested;out.valid=true;return true;
}
struct BoostCandidate {
    Sample absolute,ambient;
#ifdef SUPRA_DIAGNOSTIC_ISOLATION
    FactorySportReadings sport;
#endif
    bool factoryDiagnostics;
    BoostCandidate():factoryDiagnostics(false){}
#ifdef SUPRA_V24
    ExtraReadings extra;
#endif
#ifdef SUPRA_V22
    ManualLever gear;
#endif
    bool valid() const {return absolute.valid&&ambient.valid;}
    void apply(Input& in) const {in.manifoldKpa=absolute;in.ambientKpa=ambient;}
};
}
#endif
