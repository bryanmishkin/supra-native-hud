#include "single_shift.hpp"
#include <cmath>
namespace supra {
bool SingleShift::lit(const CompositeInput& a,uint64_t now){
    const Frame& f=a.frame;
    bool monotonic=(!haveTime_||now>=last_)&&(!haveSample_||f.sampleAt>=sampleAt_);
    // Preserve high water marks on rollback; do not restart a stale clock.
    if(!haveTime_||now>last_)last_=now;
    haveTime_=true;
    if(!monotonic||!policy_.validated||!f.visible||!f.validForMs||f.validForMs>2000||f.sampleAt>now||now-f.sampleAt>f.validForMs||!(f.rpm>=0&&f.rpm<=7700)||!(policy_.hysteresisRpm>=0&&policy_.hysteresisRpm<=500)||policy_.halfPeriodMs<150||policy_.halfPeriodMs>1000){reset();return false;}
    haveSample_=true;sampleAt_=f.sampleAt;
    int gear=0;
    if(a.gearValidated&&a.gear.valid&&a.gear.at<=now&&now-a.gear.at<=f.validForMs&&a.gear.value>=1&&a.gear.value<=6&&std::floor(a.gear.value)==a.gear.value)gear=static_cast<int>(a.gear.value);
    if(gear==6||(policy_.gearSpecific&&!gear)){reset();return false;}
    double target=policy_.gearSpecific?policy_.gearRpm[gear-1]:policy_.fixedRpm;
    if(!(target>=1000&&target<=7700&&policy_.hysteresisRpm<target)){reset();return false;}
    if(gear!=lastGear_){reset();lastGear_=gear;}
    if(f.rpm<target-policy_.hysteresisRpm){armed_=false;return false;}
    if(!armed_&&f.rpm>=target){armed_=true;start_=now;}
    return armed_&&((now-start_)/policy_.halfPeriodMs)%2==0;
}
}
