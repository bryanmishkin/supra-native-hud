#ifndef SUPRA_DIAGNOSTIC_STALL_RECOVERY_HPP
#define SUPRA_DIAGNOSTIC_STALL_RECOVERY_HPP
#include "factory_diagnostics.hpp"
namespace supra {
// Never cancel or reuse an unanswered transaction. This only asks the owning
// worker to perform its ordinary cleanup and exit; a supervisor may start a
// new process after observing successful cleanup and fresh factory admission.
inline unsigned diagnosticStallWait(unsigned attempt) {
 return attempt==0?3000U:attempt==1?10000U:attempt==2?30000U:60000U;
}
inline bool diagnosticStalled(const FactoryDiagnosticStatus& s) {
 return s.dispatchMs && (s.poisoned ||
   (s.abandoned && s.state==FactoryDiagnosticState::Waiting));
}
struct DiagnosticStallRecovery {
 uint64_t since,generation,dispatch;unsigned waitMs;bool pending;
 DiagnosticStallRecovery(unsigned wait=3000):since(0),generation(0),dispatch(0),waitMs(wait),pending(false){}
 void observe(const FactoryDiagnosticStatus& s,bool wanted,uint64_t at) {
  if(!wanted||!diagnosticStalled(s)){since=0;pending=false;return;}
  if(!since||generation!=s.generation||dispatch!=s.dispatchMs){since=at;generation=s.generation;dispatch=s.dispatchMs;}
  pending=at>=since&&at-since>=waitMs;
 }
 bool applies(const FactoryDiagnosticStatus& s)const {
  return pending&&diagnosticStalled(s)&&generation==s.generation&&dispatch==s.dispatchMs;
 }
};
}
#endif
