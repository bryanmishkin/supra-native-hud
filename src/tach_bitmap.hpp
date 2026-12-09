#ifndef SUPRA_TACH_BITMAP_HPP
#define SUPRA_TACH_BITMAP_HPP
#include "hud_core.hpp"
#include <vector>
#ifdef SUPRA_V24
#include "display_metrics.hpp"
#endif
namespace supra {
// Exact live-negotiated bitmap geometry. Opaque BGRA, ready for RLE32.
std::vector<unsigned char> tachBitmap(const Frame& frame);
// Optional S2000-inspired layout; color projection requires vehicle validation.
std::vector<unsigned char> tachBitmapSport(const Frame& frame);
// V2 offline candidate in the existing 150x36 canvas. No live source selection.
// Unavailable boost is rendered as dashes, never as a synthetic live value.
std::vector<unsigned char> tachBitmapV2(const Frame& frame);
// Externally rendered 230x36 candidate. Values require validated fresh inputs.
struct V2WideOptions {
    enum ShiftMode { Steady, Flash };
    ShiftMode shiftMode; bool shiftEnabled, menu, simulated, performanceValidated, gearValidated, factoryDiagnostics;
    unsigned dashboardStyle,tachColor,shiftRpm,tachMaxRpm,warningColors[3];
    uint64_t nowMs, shiftOnsetMs; bool shiftPhaseValid; Sample horsepower, torqueLbFt, gear;
#ifdef SUPRA_V24
    unsigned metricSlots[5]; ExtraReadings extra;
#endif
    V2WideOptions():shiftMode(Steady),shiftEnabled(true),menu(false),simulated(false),performanceValidated(false),gearValidated(false),factoryDiagnostics(false),dashboardStyle(0),tachColor(0),shiftRpm(6500),tachMaxRpm(7000),nowMs(0),shiftOnsetMs(0),shiftPhaseValid(false){
     warningColors[0]=4;warningColors[1]=7;warningColors[2]=6;
#ifdef SUPRA_V24
     for(unsigned i=0;i<5;++i)metricSlots[i]=i;
#endif
    }
};
// Owned by a sender session, not by the stateless pixel renderer. Threshold
// onset, changing mode, clock reversal and a stale gap all restart ON.
class V2ShiftPhase {
    bool active_; uint64_t onset_,last_; V2WideOptions::ShiftMode mode_;
public:
    V2ShiftPhase():active_(false),onset_(0),last_(0),mode_(V2WideOptions::Steady){}
    void apply(const Frame& f,V2WideOptions& o) {
        const bool active=o.shiftEnabled&&f.visible&&f.shiftLights>=5&&f.rpm>=0&&f.rpm<=7700;
        if(active&&(!active_||mode_!=o.shiftMode||o.nowMs<last_||o.nowMs-last_>300))onset_=o.nowMs;
        active_=active;last_=o.nowMs;mode_=o.shiftMode;
        o.shiftPhaseValid=active;o.shiftOnsetMs=onset_;
    }
};
std::vector<unsigned char> tachBitmapV2Wide(const Frame& frame,const V2WideOptions& options);
std::vector<unsigned char> tachBitmapV2Wide(const Frame& frame);
}
#endif
