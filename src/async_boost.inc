// Included after the existing pressure reader. This thread owns only read-only
// pressure sockets and its separate journal; never the RIC monitor or display.
#ifdef SUPRA_FACTORY_DIAGNOSTICS
#include "diagnostic_stall_recovery.hpp"
#endif
class AsyncBoost {
 pthread_mutex_t lock_;pthread_t thread_;bool active_,stop_;BoostCandidate latest_;
 std::string local_,gateway_;FILE* log_;
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 DiagnosticStallRecovery recovery_;
#endif
 bool stopping(){pthread_mutex_lock(&lock_);bool s=stop_;pthread_mutex_unlock(&lock_);return s;}
 static void* run(void* ptr){
  AsyncBoost& a=*(AsyncBoost*)ptr;
#ifdef SUPRA_V22
  DiagnosticSession connection;BoostReader reader(&connection);ManualGearReader gear(&connection);
#else
  BoostReader reader;
#endif
#ifdef SUPRA_V24
  StandardMetricReader standard;V22FramePreferences preferences;
#endif
  Monitor pressureOnly;bool reportedBackgroundFailure=false;
#ifdef SUPRA_V22
  BoundedRamJournal journal;
#else
  bool reportedLogFailure=false;
#endif
  while(!a.stopping()){
   uint64_t started=now();BoostCandidate value;
   try{
#ifdef SUPRA_FACTORY_DIAGNOSTICS
    connection.observeFactory(started,a.log_);
#endif
#ifdef SUPRA_V24
    preferences.refresh(started);bool wantBoost=false,wantGear=false;
    DisplayProfile acquisition=preferences.acquisitionProfile();
#ifdef SUPRA_DUAL_DISPLAY
    DualDisplayConfiguration dual;dual.read();unsigned demand=dual.valid?(dual.hud?metricDemand(acquisition):0)|clusterMetricDemand(dual.cluster):0;
    wantBoost=(demand&(1U<<MetricBoost))!=0;wantGear=(demand&(1U<<MetricGear))!=0;
#else
    for(unsigned i=0;i<5;++i){wantBoost=wantBoost||acquisition.slots[i]==MetricBoost;wantGear=wantGear||acquisition.slots[i]==MetricGear;}
#endif
#ifdef SUPRA_FACTORY_DIAGNOSTICS
    bool wanted=wantBoost||wantGear;
#ifdef SUPRA_DUAL_DISPLAY
    wanted=wanted||(demand&(((1U<<MetricCount)-1)^((1U<<MetricOil)-1)));
#else
    for(unsigned i=0;i<5;++i)wanted=wanted||(acquisition.slots[i]>=MetricOil&&acquisition.slots[i]<MetricCount);
#endif
    FactoryDiagnosticStatus status=factoryDiagnosticStatus();
    pthread_mutex_lock(&a.lock_);a.recovery_.observe(status,wanted,started);pthread_mutex_unlock(&a.lock_);
#endif
#endif
#ifdef SUPRA_V22
    journal.service(a.log_,now());
#else
    if(a.log_){
     bool bad=ferror(a.log_)||ftell(a.log_)<0;
     if(!bad&&ftell(a.log_)>1048576){bad=fflush(a.log_)||ftruncate(fileno(a.log_),0);if(!bad)rewind(a.log_);}
     if(bad){if(!reportedLogFailure){reportedLogFailure=true;fprintf(stderr,"pressure RAM journal unavailable; acquisition continues; diagnostic coverage incomplete\n");}fclose(a.log_);a.log_=0;}
    }
#endif
#ifdef SUPRA_V24
    if(wantBoost)
#endif
    value=reader.sample(a.local_.c_str(),a.gateway_.c_str(),pressureOnly,a.log_);
#ifdef SUPRA_V22
#ifdef SUPRA_V24
    value.extra=standard.latest;
#endif
    // Publish a complete pressure pair before a slow gear read can delay it.
    value.gear=gear.latest;pthread_mutex_lock(&a.lock_);a.latest_=value;pthread_mutex_unlock(&a.lock_);
    if(!a.stopping()
#ifdef SUPRA_V24
       &&wantGear
#endif
    )value.gear=gear.sample(a.local_.c_str(),a.gateway_.c_str(),pressureOnly,a.log_);
#ifdef SUPRA_V24
    if(!wantGear){gear.latest=ManualLever();value.gear=ManualLever();}
#endif
#ifdef SUPRA_V24
    pthread_mutex_lock(&a.lock_);a.latest_=value;pthread_mutex_unlock(&a.lock_);
    if(!a.stopping()){preferences.refresh(now());
#ifdef SUPRA_DUAL_DISPLAY
     dual.read();demand=dual.valid?(dual.hud?metricDemand(preferences.acquisitionProfile()):0)|clusterMetricDemand(dual.cluster):0;
     standard.serviceMask(demand,a.local_.c_str(),a.gateway_.c_str(),started,pressureOnly,a.log_,connection);
#else
     standard.service(preferences.acquisitionProfile(),a.local_.c_str(),a.gateway_.c_str(),started,pressureOnly,a.log_,connection);
#endif
     value.extra=standard.latest;}
#endif
#endif
#ifdef SUPRA_V22
    journal.service(a.log_,now());
#else
    if(a.log_&&ferror(a.log_)&&!reportedLogFailure){reportedLogFailure=true;fprintf(stderr,"pressure RAM journal write failed; diagnostic coverage incomplete\n");}
#endif
   }catch(const std::exception& e){value=BoostCandidate();if(!reportedBackgroundFailure){reportedBackgroundFailure=true;fprintf(stderr,"pressure background error: %s\n",e.what());}}
   catch(...){value=BoostCandidate();if(!reportedBackgroundFailure){reportedBackgroundFailure=true;fprintf(stderr,"pressure background error: unknown exception\n");}}
   pthread_mutex_lock(&a.lock_);a.latest_=value;pthread_mutex_unlock(&a.lock_);
   while(!a.stopping()&&now()-started<100)usleep(5000);
  }
  reader.finish(a.log_);
#ifdef SUPRA_V22
  connection.finish(a.log_);
#endif
  return 0;
 }
public:
 AsyncBoost():active_(false),stop_(false),log_(0){pthread_mutex_init(&lock_,0);}
 ~AsyncBoost(){shutdown();pthread_mutex_destroy(&lock_);}
 void start(const char* local,const char* gateway,const char* journal){
#ifdef SUPRA_FACTORY_DIAGNOSTICS
  // Private supervisor policy only; malformed inherited values keep the
  // default. These are outage-recovery delays, not sample freshness limits.
  const char* attempt=getenv("SUPRA_DIAGNOSTIC_RECOVERY_ATTEMPT");
  if(attempt&&strlen(attempt)==1&&attempt[0]>='0'&&attempt[0]<='3')recovery_.waitMs=diagnosticStallWait(attempt[0]-'0');
#endif
  local_=local;gateway_=gateway;std::string path=std::string(journal)+".pressure.jsonl";
  int fd=::open(path.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)fail("new pressure journal required");
  log_=fdopen(fd,"w");if(!log_){close(fd);fail("pressure journal");}
  if(pthread_create(&thread_,0,run,this)){fclose(log_);log_=0;fail("pressure thread");}active_=true;
 }
 BoostCandidate snapshot(){pthread_mutex_lock(&lock_);BoostCandidate value=latest_;pthread_mutex_unlock(&lock_);return value;}
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 bool recoveryNeeded(){
  pthread_mutex_lock(&lock_);DiagnosticStallRecovery value=recovery_;pthread_mutex_unlock(&lock_);
  // Recheck after copying: a final late reply may already have drained it.
  return value.applies(factoryDiagnosticStatus());
 }
#endif
 void shutdown(){
  if(active_){pthread_mutex_lock(&lock_);stop_=true;pthread_mutex_unlock(&lock_);pthread_join(thread_,0);active_=false;}
  if(log_){fclose(log_);log_=0;}
 }
private:AsyncBoost(const AsyncBoost&);AsyncBoost& operator=(const AsyncBoost&);
};
