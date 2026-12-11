#ifndef SUPRA_FACTORY_NOTIFICATION_RESEARCH_HPP
#define SUPRA_FACTORY_NOTIFICATION_RESEARCH_HPP
#if !defined(SUPRA_TEST) || !defined(SUPRA_FACTORY_RPM_FAST)
#error "Notification research requires an offline test build with fast RPM"
#endif
namespace supra {
// Deliberately unimplemented in the target transport. Tests must supply these
// boundaries. The native builder's serialization, admission, provider readiness
// and reply routing are NOT established by this logical request.
bool researchNativePropertyOwnerReady();
bool researchRequestPropertyNotification(unsigned client,unsigned self,
                                        unsigned function,unsigned control,
                                        uint64_t localGeneration);
class FactoryNotificationResearch {
 uint64_t attempted_[4]; bool observed_[4];
public:
 FactoryNotificationResearch(){reset();}
 void reset(){for(unsigned i=0;i<4;++i){attempted_[i]=0;observed_[i]=false;}}
 unsigned take(uint64_t now,bool ready,bool sport,const bool valid[4]){
  // 250ms is an explicit offline policy, NOT recovered native timer units.
  // No Unsubscribe is invented: disabling demand only stops local renewals.
  for(unsigned i=0;i<4;++i){bool wanted=ready&&(i==0||sport);
   if(!wanted){observed_[i]=false;continue;}
   if(!observed_[i]||(!valid[i]&&(!attempted_[i]||(now>=attempted_[i]&&now-attempted_[i]>=250)))){
    observed_[i]=true;attempted_[i]=now;return i+1;
   }
  }
  return 0;
 }
};
}
#endif
