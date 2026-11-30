#ifndef SUPRA_SINGLE_SHIFT_HPP
#define SUPRA_SINGLE_SHIFT_HPP
#include "composite.hpp"
namespace supra {
// No thresholds are presumed optimal. Enable only after explicit calibration.
// Fixed mode is a threshold lamp, not proof of optimal shift or available gear.
struct ShiftPolicy {
    bool validated, gearSpecific;
    double fixedRpm, gearRpm[5], hysteresisRpm;
    uint64_t halfPeriodMs;
    ShiftPolicy():validated(false),gearSpecific(true),fixedRpm(0),hysteresisRpm(100),halfPeriodMs(250){for(unsigned i=0;i<5;++i)gearRpm[i]=0;}
};
class SingleShift {
    ShiftPolicy policy_;
    bool armed_, haveTime_, haveSample_;
    uint64_t start_, last_, sampleAt_;
    int lastGear_;
    void reset(){armed_=false;lastGear_=0;}
public:
    explicit SingleShift(const ShiftPolicy& p):policy_(p),armed_(false),haveTime_(false),haveSample_(false),start_(0),last_(0),sampleAt_(0),lastGear_(0){}
    bool lit(const CompositeInput& a,uint64_t now);
    CompositeTiles render(const CompositeInput& a,uint64_t now){return composite(a,now,lit(a,now));}
};
}
#endif
