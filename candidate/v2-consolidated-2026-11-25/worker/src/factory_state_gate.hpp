#ifndef SUPRA_FACTORY_STATE_GATE_HPP
#define SUPRA_FACTORY_STATE_GATE_HPP
#include <stdint.h>
namespace supra {
// Normalized semantics only. These are NOT receiver record bytes or external IDs.
// The source adapter must prove availability, encoding and freshness independently.
// No source adapter is supplied. Do not activate on a vehicle with guessed values.
struct VerifiedFlag {
 bool sourceVerified, encodingVerified, valid, value;
 uint64_t at;
 VerifiedFlag():sourceVerified(false),encodingVerified(false),valid(false),value(false),at(0){}
 bool known(uint64_t now,uint64_t ttl) const {return sourceVerified&&encodingVerified&&valid&&at<=now&&now-at<=ttl;}
};
struct FactoryState {
 VerifiedFlag engineRunning, powertrainReady, busActive, stationary, predriveClear, warningClear, hudEnabled, speedValid;
};
enum StateDecision { StateUnknown, StateInhibit, StatePermit };
inline StateDecision factoryStateDecision(const FactoryState& state,uint64_t now,uint64_t ttl){
 if(!ttl||ttl>2000)return StateUnknown;
 const VerifiedFlag* flags[]={&state.engineRunning,&state.powertrainReady,&state.busActive,&state.stationary,&state.predriveClear,&state.warningClear,&state.hudEnabled,&state.speedValid};
 bool unknown=false;
 for(unsigned i=0;i<sizeof(flags)/sizeof(flags[0]);++i){
  if(!flags[i]->known(now,ttl))unknown=true;
  else if(!flags[i]->value)return StateInhibit;
 }
 return unknown?StateUnknown:StatePermit;
}
}
#endif
