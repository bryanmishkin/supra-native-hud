// One sequential reader owns this socket. No receiver/display calls use it.
// After any failed transaction discard the stream before another request.
#include "diagnostic_recovery.hpp"
#ifdef SUPRA_FACTORY_DIAGNOSTICS
#include "factory_diagnostics.hpp"
#endif
class DiagnosticSession {
 Fd socket_;unsigned generation_;DiagnosticRecovery recovery_;
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 unsigned connectionFailures_;bool factoryPreferred_;mutable bool factorySelected_;unsigned observedRoute_,routeSuppressed_;uint64_t nextRoute_;
#endif
#ifdef SUPRA_V22
 TripJournal trip_;uint64_t nextFailure_;unsigned failuresTotal_,suppressed_;
 void event(const std::string& fields,uint64_t at,FILE* log){
  if(log)fprintf(log,"{\"monotonic_ms\":%llu,%s}\n",(unsigned long long)at,fields.c_str());
  trip_.event(fields,at);trip_.critical(fields,at);
 }
#endif
public:
 DiagnosticSession():generation_(0)
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 ,connectionFailures_(0),factoryPreferred_(true),factorySelected_(false),observedRoute_(0),routeSuppressed_(0),nextRoute_(0)
#endif
#ifdef SUPRA_V22
 ,nextFailure_(0),failuresTotal_(0),suppressed_(0)
#endif
 {}
 bool available(uint64_t at)const{
#ifdef SUPRA_FACTORY_DIAGNOSTICS
  if(useFactory()&&!factoryDiagnosticAvailable())return false;
#endif
  return recovery_.ready(at);
 }
 void annotate(PressureTrace& trace)const{trace.recoveryFailures=recovery_.failures();trace.recoveryUntil=recovery_.until();}
 void reset(){if(socket_.fd>=0){close(socket_.fd);socket_.fd=-1;}}
 void failed(PressureTrace& trace,FILE* log,bool ambiguous=true){
#ifdef SUPRA_FACTORY_DIAGNOSTICS
  if(trace.reason=="connect"||trace.reason=="connect completion"||
     (trace.reason=="I/O deadline"&&!trace.connectionReused&&(!strcmp(trace.stage,"connect")||!strcmp(trace.stage,"standard_connect")))){if(connectionFailures_<3)++connectionFailures_;if(connectionFailures_==3)factoryPreferred_=true;}
#endif
  reset();if(!ambiguous)return;
  uint64_t t=now();recovery_.failed(t);annotate(trace);
#ifdef SUPRA_V22
  ++failuresTotal_;
  if(recovery_.failures()==1||t>=nextFailure_){
   event("\"diagnostic_session_event\":\"retry_wait\",\"failures_total\":"+boostUnsigned(failuresTotal_)+",\"coalesced_failures\":"+boostUnsigned(suppressed_)+",\"outage_start_ms\":"+boostUnsigned(recovery_.since())+",\"last_success_ms\":"+boostUnsigned(recovery_.lastSuccess())+","+trace.fields(t),t,log);
   suppressed_=0;nextFailure_=t+30000;
  }else ++suppressed_;
#else
  (void)log;
#endif
 }
 void accepted(PressureTrace& trace,FILE* log){
#ifdef SUPRA_FACTORY_DIAGNOSTICS
  if(strcmp(trace.stage,"factory_validate"))connectionFailures_=0;
#endif
  uint64_t t=now();annotate(trace);
#ifdef SUPRA_V22
  if(recovery_.failures())event("\"diagnostic_session_event\":\"reply_recovered\",\"outage_elapsed_ms\":"+boostUnsigned(t-recovery_.since())+",\"failures_total\":"+boostUnsigned(failuresTotal_)+",\"coalesced_failures\":"+boostUnsigned(suppressed_)+","+trace.fields(t),t,log);
  suppressed_=0;
#else
  (void)log;
#endif
  recovery_.accepted(t);
 }
 void finish(FILE* log){
#ifdef SUPRA_V22
  uint64_t t=now();
  event("\"diagnostic_session_event\":\"reader_stopped\",\"failures_total\":"+boostUnsigned(failuresTotal_)+",\"coalesced_failures\":"+boostUnsigned(suppressed_)+",\"recovery_pending\":"+(recovery_.failures()?"true":"false")+",\"shared_retry_at_ms\":"+boostUnsigned(recovery_.until())+",\"last_success_ms\":"+boostUnsigned(recovery_.lastSuccess()),t,log);
#else
  (void)log;
#endif
 }
 int acquire(const char* local,const char* gateway,uint64_t deadline,PressureTrace& trace){
  if(!available(now()))fail("diagnostic recovery pending");
  annotate(trace);trace.connectionGeneration=generation_;
  if(socket_.fd>=0){
   // An EOF or unsolicited/late byte must not become the next request's reply.
   unsigned char byte;ssize_t n=recv(socket_.fd,&byte,1,MSG_PEEK);
   if(n>0)fail("diagnostic unsolicited data");
   if(n==0||(n<0&&errno!=EAGAIN&&errno!=EWOULDBLOCK))reset();
  }
  trace.connectionReused=socket_.fd>=0;
  if(socket_.fd<0){
   connectTo(socket_,gateway,6801,local,deadline);
   int one=1;
   if(fcntl(socket_.fd,F_SETFD,FD_CLOEXEC)||setsockopt(socket_.fd,IPPROTO_TCP,TCP_NODELAY,&one,sizeof(one)))fail("diagnostic socket options");
   ++generation_;
  }
  trace.connectionGeneration=generation_;return socket_.fd;
 }
#ifdef SUPRA_FACTORY_DIAGNOSTICS
 // The reference-car9December probe qualified this existing service for all
 // selected reads. Prefer it without first depending on diagnostic Ethernet.
 bool useFactory()const{
#ifdef SUPRA_DIAGNOSTIC_ISOLATION
  // The helper owns the existing factory route exclusively. Missing admission
  // is unavailable data, never permission to open an alternative tester.
  return true;
#else
  FactoryDiagnosticStatus s=factoryDiagnosticStatus();
  if(s.provider||s.poisoned||factoryDiagnosticAvailable())factorySelected_=true;
  return factoryPreferred_&&factorySelected_;
#endif
 }
 void observeFactory(uint64_t at,FILE* log){
  if(!useFactory())return;
  FactoryDiagnosticStatus s=factoryDiagnosticStatus();
  unsigned state=s.poisoned?5:!s.provider?4:s.abandoned?3:factoryDiagnosticAvailable()?1:2;
  if(state==observedRoute_)return;
  if(at<nextRoute_){++routeSuppressed_;return;}
#ifdef SUPRA_V22
  event("\"diagnostic_route_state\":"+boostUnsigned(state)+",\"previous_state\":"+boostUnsigned(observedRoute_)+",\"provider\":"+boostUnsigned(s.provider)+",\"generation\":"+boostUnsigned(s.generation)+",\"native_state\":"+boostUnsigned(s.state)+",\"coalesced_observations\":"+boostUnsigned(routeSuppressed_),at,log);
#else
  (void)log;
#endif
  observedRoute_=state;routeSuppressed_=0;nextRoute_=at+1000;
 }
 unsigned pressurePairBudget()const{return useFactory()?200:100;}
 unsigned optionalBudget()const{return useFactory()?100:50;}
 Bytes readFactory(const unsigned char*p,size_t n,uint64_t deadline,PressureTrace& trace){
  if(!available(now()))fail("diagnostic recovery pending");
  reset();trace.stage="factory_wait";trace.transport="factory_most_candidate";trace.connectionReused=false;
  Bytes response;FactoryDiagnosticObservation o;bool ok=factoryDiagnosticRead(p,n,deadline,response,&o);
  trace.factoryQueuedMs=o.queuedMs;trace.factoryDispatchMs=o.dispatchMs;trace.receivedMs=o.receivedMs;trace.returnedMs=o.returnedMs;trace.factoryOutcome=o.outcome;trace.rejectedReplies=o.rejectedReplies;trace.connectionGeneration=(unsigned)o.generation;
  if(!ok)fail(o.outcome);
  // These are inner diagnostic bytes, not an ENET frame/header.
  trace.payload(response.empty()?0:&response[0],response.size());trace.frames=1;
  trace.stage="factory_validate";return response;
 }
#endif
private:DiagnosticSession(const DiagnosticSession&);DiagnosticSession& operator=(const DiagnosticSession&);
};

static const char* diagnosticGatewayError(unsigned kind){
 switch(kind){
 case 0x40:return "gateway_incorrect_tester_address";
 case 0x41:return "gateway_incorrect_control_word";
 case 0x42:return "gateway_incorrect_format";
 case 0x43:return "gateway_incorrect_destination";
 case 0x44:return "gateway_message_too_large";
 case 0x45:return "gateway_diagnostic_not_ready";
 case 0xff:return "gateway_negative_acknowledgment";
 default:return 0;
 }
}
// Keep a bounded recovery attempt after short interruptions; prolonged failure
// is limited to at most two retries per second per reader, never a busy loop.

#ifdef SUPRA_V22
static unsigned diagnosticRetryDelay(unsigned failures){
 return failures<3?0:failures==3?250:500;
}

#endif
