#ifndef SUPRA_EXPERIMENTAL_V3_APPLICATION_HPP
#define SUPRA_EXPERIMENTAL_V3_APPLICATION_HPP
// Offline candidate only: no network, installation, or receiver binding code.
#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include <vector>
namespace supra { namespace v3 {
struct Telemetry {
 Input driving; Sample horsepower,torque,rawGear,ethanol;
 bool sportVerified,gearVerified,ethanolVerified,shiftFlash;
 int gearMap[16];
 Telemetry():sportVerified(false),gearVerified(false),ethanolVerified(false),shiftFlash(false){for(unsigned i=0;i<16;++i)gearMap[i]=99;}
 static Sample checked(Sample s,uint64_t now,uint64_t ttl,double lo,double hi,bool verified){
  s.valid=verified&&s.valid&&s.at<=now&&now-s.at<=ttl&&s.value>=lo&&s.value<=hi;return s;
 }
 Sample gear(uint64_t now)const{
  Sample s=checked(rawGear,now,300,0,15,gearVerified);
  if(!s.valid||s.value!=int(s.value)){s.valid=false;return s;}
  const int mapped=gearMap[int(s.value)];s.valid=mapped>=-3&&mapped<=8;s.value=mapped;return s;
 }
 // Future capability only: owner confirmed no ethanol controller is installed.
 Sample fuel(uint64_t now)const{return checked(ethanol,now,1000,0,100,ethanolVerified);}
};
enum Operation { None,UploadInactive,BindInactive,ClearOwnedResources };
struct Command {
 Operation operation;uint64_t token;unsigned buffer;std::vector<unsigned char> pixels;
 Command():operation(None),token(0),buffer(0){}
};
class Application {
 enum State{Idle,Uploading,Binding,Visible,Clearing,Quarantine};
 State state_;Config config_;HudCore permission_;uint64_t token_,deadline_,lastFrame_,lastNow_,sampleAt_,pendingAt_;
 bool haveNow_,haveFrame_,haveSample_;unsigned active_;std::vector<unsigned char> pending_,displayed_;
 Command issue(Operation op,uint64_t now){Command c;c.operation=op;c.token=++token_;c.buffer=1-active_;deadline_=now+250;return c;}
 Command clear(uint64_t now){state_=Clearing;pending_.clear();return issue(ClearOwnedResources,now);}
public:
 Application(const Config& c):state_(Idle),config_(c),permission_(c),token_(0),deadline_(0),lastFrame_(0),lastNow_(0),sampleAt_(0),pendingAt_(0),haveNow_(false),haveFrame_(false),haveSample_(false),active_(0){}
 bool quarantined()const{return state_==Quarantine;}
 bool idle()const{return state_==Idle;}
 size_t bufferedBytes()const{return pending_.size()+displayed_.size();}
 Command tick(const Telemetry& t,uint64_t now,bool bindingAvailable){
  const bool timeOk=!haveNow_||now>=lastNow_;haveNow_=true;lastNow_=now;
  const bool ordered=!haveSample_||t.driving.rpm.at>=sampleAt_;
  const bool allowed=bindingAvailable&&timeOk&&ordered&&permission_.observe(t.driving,now);
  if(allowed){sampleAt_=t.driving.rpm.at;haveSample_=true;}
  if(state_==Quarantine)return Command();
  if(state_==Clearing){if(now>=deadline_){state_=Quarantine;displayed_.clear();}return Command();}
  if(!allowed){haveFrame_=false;if(state_!=Idle)return clear(now);return Command();}
  if(state_==Uploading||state_==Binding){if(now>=deadline_)return clear(now);return Command();}
  if(haveFrame_&&now-lastFrame_<config_.frameMs)return Command();
  lastFrame_=now;haveFrame_=true;
  // Reuse the accepted frame math and final 230x36 graphics without changing V1/V2.
  HudCore frame(config_);Update update=frame.update(t.driving,now);if(update.action!=Present)return Command();
  V2WideOptions options;options.nowMs=now;options.shiftMode=t.shiftFlash?V2WideOptions::Flash:V2WideOptions::Steady;options.performanceValidated=t.sportVerified;options.gearValidated=t.gearVerified;
  options.horsepower=t.horsepower;options.torqueLbFt=t.torque;options.gear=t.gear(now);
  pending_=tachBitmapV2Wide(update.frame,options);
  if(state_==Visible&&pending_==displayed_){pending_.clear();return Command();}
  pendingAt_=t.driving.rpm.at;state_=Uploading;Command c=issue(UploadInactive,now);c.pixels=pending_;return c;
 }
 // Caller must supply a current snapshot at every ACK, not the upload-time snapshot.
 Command acknowledge(uint64_t token,bool ok,const Telemetry& t,uint64_t now,bool bindingAvailable){
  if(token!=token_||state_==Idle||state_==Visible||state_==Quarantine)return Command();
  if(state_==Clearing){
   if(!ok||now>=deadline_)state_=Quarantine;
   else{state_=Idle;displayed_.clear();pending_.clear();haveFrame_=false;}
   return Command();
  }
  if(!ok||now>=deadline_||now<pendingAt_||now-pendingAt_>config_.staleMs)return clear(now);
  Command safety=tick(t,now,bindingAvailable);if(safety.operation!=None||state_==Quarantine||state_==Clearing)return safety;
  if(state_==Uploading){state_=Binding;return issue(BindInactive,now);}
  if(state_==Binding){active_=1-active_;displayed_.swap(pending_);pending_.clear();state_=Visible;}
  return Command();
 }
 // Only an independently verified reacquisition/cleanup may release quarantine.
 void resetAfterVerifiedCleanup(){state_=Idle;pending_.clear();displayed_.clear();haveFrame_=haveSample_=haveNow_=false;permission_=HudCore(config_);++token_;}
};
}}
#endif
