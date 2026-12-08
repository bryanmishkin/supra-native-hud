#include "diagnostic_recovery.hpp"
#include <cassert>
#include <cstdio>
int main(){
 supra::DiagnosticRecovery r;assert(r.ready(0));uint64_t t=100;
 const unsigned delays[]={100,250,500,1000,2000,2000};
 for(unsigned i=0;i<6;++i){
  r.failed(t);assert(r.until()==t+delays[i]);assert(!r.ready(r.until()-1));
  assert(r.ready(r.until()));assert(r.since()==100);assert(r.failures()==(i<5?i+1:5));
  t=r.until()+5;
 }
 // Deferred readers only inspect readiness; they cannot extend a retry wait.
 const uint64_t deadline=r.until();for(unsigned i=0;i<10000;++i)assert(!r.ready(deadline-1));assert(r.until()==deadline);
 r.accepted(t);assert(r.ready(t)&&r.failures()==0&&r.since()==0&&r.lastSuccess()==t);
 r.failed(t+1);assert(r.until()==t+101&&r.since()==t+1);
 puts("shared recovery deadline, cap, no deferred extension, and recovery reset passed");
}
