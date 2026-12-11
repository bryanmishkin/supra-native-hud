#define main previous_main
#include "test_factory_sport_feed.cpp"
#undef main
#include "v22_frame_preferences.hpp"
int main(){
 supra::Feed f;supra::feed=&f;registerFeed(f);assert(supra::startFactorySport(false));
 counts.clear();run(f,150000);assert(counts[0xcd0]&&!counts[0xc7b]&&!counts[0xc1f]&&!counts[0xc7a]);
 supra::setFactorySportDemand(true);run(f,450000);assert(counts[0xc7b]==1&&counts[0xc1f]==1&&counts[0xc7a]==1);
 // Deselect/reselect and a second start do not cancel unanswered ownership.
 supra::setFactorySportDemand(false);run(f,1100000);assert(supra::startFactorySport(true));run(f,150000);
 assert(supra::factorySportStalled(1000)==0xc1f);
 supra::setFactorySportDemand(false);assert(!supra::factorySportStalled(1000));supra::setFactorySportDemand(true);
 assert(counts[0xc7b]==1&&counts[0xc1f]==1&&counts[0xc7a]==1);
 unsigned char v[]={80,84};deliver(f,0xc7b,v,2,0x5001);run(f,120000);assert(counts[0xc7b]==1);
 deliver(f,0xc7b,v,2);run(f,120000);assert(counts[0xc7b]==2&&f.sportRequests.pending(2));
 // A malformed matching Status drains that logical request, invalidates the
 // cache and is paced; it does not grant freshness or relax source validation.
 deliver(f,0xc7b,v,1);run(f,120000);assert(counts[0xc7b]==3&&!valid(f));
 supra::setFactorySportDemand(false);properties(f);assert(valid(f));
 // Updates already arriving can populate cache; no hidden-view Get is needed.
 run(f,120000);assert(counts[0xc7b]==3);assert(supra::startFactorySport(true));assert(valid(f));
 supra::V22FramePreferences pref;
 for(unsigned style=supra::Wave;style<=supra::MinimalSpeedFlash;++style){pref.style=style;assert(pref.needsFactorySport()==(style<4));}
 pref.style=supra::Wave;for(unsigned i=0;i<5;++i)pref.display.slots[i]=supra::MetricGear;
 assert(!pref.needsFactorySport());pref.display.slots[3]=supra::MetricTorque;assert(pref.needsFactorySport());
 pref.display.slots[3]=supra::MetricPower;assert(pref.needsFactorySport());
 supra::feed=0;puts("Sport demand, unanswered ownership, validation and all eight view scopes passed.");
}
