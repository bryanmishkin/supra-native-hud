#include "diagnostic_stall_recovery.hpp"
#include "worker_outcome.hpp"
#include <cassert>
#include <cstdio>
using namespace supra;
int main(){
 FactoryDiagnosticStatus s;DiagnosticStallRecovery r;
 r.observe(s,true,10);assert(!r.pending&&!r.applies(s));
 s.generation=2;s.dispatchMs=100;s.state=FactoryDiagnosticState::Waiting;
 r.observe(s,true,120);assert(!r.pending); // An in-deadline request is not stuck.
 s.abandoned=true;r.observe(s,true,200);r.observe(s,true,3199);assert(!r.pending);
 r.observe(s,true,3200);assert(r.applies(s));
 s.state=FactoryDiagnosticState::Expired;assert(!r.applies(s)); // Late reply drained.
 r.observe(s,true,3201);assert(!r.pending);
 s.state=FactoryDiagnosticState::Waiting;s.dispatchMs=3300;
 r.observe(s,true,3400);r.observe(s,false,6500);assert(!r.pending); // Hidden reading.
 r.observe(s,true,6600);r.observe(s,true,9600);assert(r.applies(s));
 ++s.generation;assert(!r.applies(s));r.observe(s,true,9601);assert(!r.pending);
 s.poisoned=true;s.state=FactoryDiagnosticState::Lost;r.observe(s,true,12601);assert(r.applies(s));
 s.dispatchMs=0;r.observe(s,true,12602);assert(!r.pending); // Never fabricate a send.
 assert(diagnosticStallWait(0)==3000&&diagnosticStallWait(1)==10000&&diagnosticStallWait(2)==30000&&diagnosticStallWait(3)==60000&&diagnosticStallWait(999)==60000);
 WorkerOutcome o;o.valid=o.clean=true;o.frames=1;o.reason="diagnostic_transport:reply stuck";assert(diagnosticRecovery(o));
 o.frames=0;assert(!diagnosticRecovery(o));o.frames=1;o.clean=false;assert(!diagnosticRecovery(o));o.clean=true;o.foreign=true;assert(!diagnosticRecovery(o));o.foreign=false;o.unknown=true;assert(!diagnosticRecovery(o));o.unknown=false;o.valid=false;assert(!diagnosticRecovery(o));
 puts("diagnostic stall identity, late drain, hidden source, bounded waits and clean-exit admission passed");
}
