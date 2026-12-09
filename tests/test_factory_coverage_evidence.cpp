#include "factory_lease.hpp"
#include <cassert>
#include <cstdio>
using supra::FactoryLease;
static FactoryLease::Packet request(unsigned seq){
 FactoryLease::Packet p(24,0);p[0]=0xb0;p[1]=6;p[3]=8;p[7]=16;
 p[9]=1;p[11]=seq;p[12]=p[13]=1;p[19]=200;return p;
}
int main(){
 FactoryLease missing;FactoryLease::Packet a=request(1),b=request(2);
 assert(!missing.outgoing(a));assert(missing.failed()&&!missing.available());
 assert(missing.reason()=="factory send without pre-send coverage");
 assert(missing.coverageFailure=="missing_registration");
 assert(missing.uncoveredObserved==a&&missing.uncoveredPresend.empty());
 assert(!missing.outgoing(b));assert(missing.uncoveredObserved==a);
 FactoryLease mismatch;assert(mismatch.before(a,0));b=a;b[23]=1;
 assert(!mismatch.outgoing(b));assert(mismatch.failed()&&!mismatch.available());
 assert(mismatch.coverageFailure=="packet_mismatch");
 assert(mismatch.uncoveredObserved==b&&mismatch.uncoveredPresend==a);
 FactoryLease matched;assert(matched.before(a,0));assert(matched.outgoing(a));
 assert(matched.coverageFailure.empty()&&matched.uncoveredObserved.empty());
 FactoryLease earlier;earlier.fault("earlier failure");assert(!earlier.outgoing(a));
 assert(earlier.coverageFailure.empty()&&earlier.uncoveredObserved.empty());
 FactoryLease invalid;a.resize(65553);assert(!invalid.outgoing(a));
 assert(invalid.uncoveredObserved.empty());
 puts("coverage evidence: missing/mismatch/first failure/unchanged guard/bounds passed");
}
