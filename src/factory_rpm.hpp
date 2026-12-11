#ifndef SUPRA_FACTORY_RPM_HPP
#define SUPRA_FACTORY_RPM_HPP
#include "hud_core.hpp"
#include "factory_sport_readings.hpp"
#include "factory_gear.hpp"
#include "most/ids.hpp"
#include "most/msg.hpp"
namespace supra {
// Reference-car EngineSpeed2: unsigned big-endian quarter RPM, not a CAN ID.
inline bool decodeFactoryRpm(const nbt::most::View& m,unsigned self,uint64_t at,Sample& out){
 if(nbt::most::classify(m)!=nbt::most::kNormal||m.src!=0x5000||m.dst!=self||m.fblock!=5||m.inst||m.fkt!=0xcd0)return false;
 out.valid=false;
 if(m.op!=nbt::most::kOpStatus||m.len!=2||!m.data)return true;
 unsigned raw=(unsigned(m.data[0])<<8)|m.data[1];
 if(raw>30800)return true;
 out.value=raw/4.0;out.at=at;out.valid=true;return true;
}
struct FactoryRpmStatus {
 bool registered,registry,subscribed,pending,sendInFlight;uint64_t observedMs,lastRequestMs,lastCallbackMs,lastValidMs,pollMs,sendStartMs,sendEndMs;
 unsigned requests,replies,rejected,sendErrors,resets;
 bool sampleValid,pollSendWaiting,pollSendInFlight,pollSendOK;uint64_t sampleMs,pollSendWaitMs,pollSendStartMs,pollSendEndMs;
 unsigned pollSendFunction,pollSendFblock,pollSendErrors;
 FactoryRpmStatus():registered(false),registry(false),subscribed(false),pending(false),sendInFlight(false),observedMs(0),lastRequestMs(0),lastCallbackMs(0),lastValidMs(0),pollMs(0),sendStartMs(0),sendEndMs(0),requests(0),replies(0),rejected(0),sendErrors(0),resets(0),sampleValid(false),pollSendWaiting(false),pollSendInFlight(false),pollSendOK(false),sampleMs(0),pollSendWaitMs(0),pollSendStartMs(0),pollSendEndMs(0),pollSendFunction(0),pollSendFblock(0),pollSendErrors(0){}
};
FactoryRpmStatus factoryRpmStatus();
bool startFactoryRpm();
Sample latestFactoryRpm();
#ifdef SUPRA_FACTORY_RPM_FAST
// Bounded wait on source notification; caller keeps factory/STOP supervision.
bool waitFactoryRpm(uint64_t previous,unsigned timeoutMs);
#endif
// Explicit candidate opt-in; default RPM acquisition is unchanged.
bool startFactorySport(bool demanded=true);
void setFactorySportDemand(bool demanded);
// Nonzero property means an owned logical Get is still unanswered. Caller
// must use clean process recovery; this never cancels or retimes that request.
unsigned factorySportStalled(unsigned waitMs);
FactorySportReadings latestFactorySport();
Sample latestFactoryGear();
}
#endif
