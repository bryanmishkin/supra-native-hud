// Actual feed callbacks/poll loop, with the inert recording DSI boundary.
#define main legacy_feed_main
#include "test_factory_sport_feed.cpp"
#undef main
int main(){
 supra::Feed rpm;supra::feed=&rpm;registerFeed(rpm);counts.clear();
 assert(!supra::startFactorySport());supra::setFactorySportDemand(true);
 run(rpm,40000);assert(counts[0xcd0]==1&&!counts[0xc7b]&&!rpm.diagnosticEnabled);
 properties(rpm);assert(!valid(rpm));
 supra::Feed optional(true);supra::feed=&optional;registerFeed(optional);counts.clear();
 assert(optional.diagnosticEnabled);supra::setFactorySportDemand(true);run(optional,150000);
 assert(!counts[0xcd0]&&counts[0xc1f]==1&&counts[0xc7a]==1&&counts[0xc7b]==1);
 unsigned char rpmBytes[]={0x60,0xe0};deliver(optional,0xcd0,rpmBytes,2);assert(!optional.sample.valid);
 supra::setFactorySportDemand(false);run(optional,150000);supra::setFactorySportDemand(true);run(optional,150000);
 assert(counts[0xc1f]==1&&counts[0xc7a]==1&&counts[0xc7b]==1);
 unsigned char pct[]={80,84};deliver(optional,0xc7b,pct,2,0x5001);run(optional,120000);assert(counts[0xc7b]==1);
 properties(optional);assert(valid(optional));run(optional,120000);assert(counts[0xc7b]==2);
 deliver(optional,0xc7b,pct,1);assert(!valid(optional));run(optional,120000);assert(counts[0xc7b]==3);
 // Hiding demand doesn't release pending ownership; a late matching final
 // response can drain it, but won't populate hidden cache or mint freshness.
 supra::setFactorySportDemand(false);deliver(optional,0xc7b,pct,2);assert(!optional.sportRequests.pending(2));assert(!valid(optional));
 run(optional,120000);assert(counts[0xc7b]==3);supra::setFactorySportDemand(true);run(optional,120000);assert(counts[0xc7b]==4);
 subscriptionAccepted=false;registerFeed(optional);counts.clear();run(optional,150000);properties(optional);assert(counts.empty()&&!valid(optional));
 subscriptionAccepted=true;registerFeed(optional);properties(optional);assert(valid(optional));
 supra::Feed::detached(0,&optional);counts.clear();run(optional,150000);assert(counts.empty()&&!valid(optional));
 supra::feed=0;puts("RPM/optional roles, admission refusal, no hidden demand, bounded pending, late drain, malformed/wrong-source Status and detach passed");
}
