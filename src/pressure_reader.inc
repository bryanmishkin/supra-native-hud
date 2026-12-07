// Read-only pressure acquisition. The request, shared 100 ms budget, native
// validation, three-failure backoff and unavailable display behavior are intact.
static Sample pressureRead(const char* local,const char* gateway,unsigned did,uint64_t deadline,Monitor& monitor,FILE* log,PressureTrace& trace){
 trace=PressureTrace();trace.did=did;trace.requested=now();trace.stage="connect";
 try{
  Fd socket;connectTo(socket,gateway,6801,local,deadline);
  Bytes q;put32(q,5);q.push_back(0);q.push_back(1);q.push_back(0xf4);q.push_back(0x12);q.push_back(0x22);q.push_back(did>>8);q.push_back(did&255);
  trace.stage="send_request";sendBytes(socket.fd,q,deadline,&monitor);
  for(unsigned i=0;i<24;++i){
   trace.stage="read_header";Bytes h=receive(socket.fd,6,deadline,&monitor);unsigned n=read32(h,0),kind=(h[4]<<8)|h[5];
   trace.kind=kind;trace.length=n;trace.frames=i+1;trace.hex.clear();trace.source=trace.destination=0;
   if(n<2||n>8192)fail("pressure frame length");
   trace.stage="read_body";Bytes b=receive(socket.fd,n,deadline,&monitor);trace.source=b[0];trace.destination=b[1];trace.payload(&b[0]+2,n-2);
   if(kind==0x12){trace.stage="send_alive";Bytes ack;put32(ack,2);ack.push_back(0);ack.push_back(0x13);ack.push_back(0);ack.push_back(0xf4);sendBytes(socket.fd,ack,deadline,&monitor);}
   if(kind!=1||b[0]!=0x12||b[1]!=0xf4)continue;
   if(log){fprintf(log,"{\"pressure_did\":\"%04x\",\"reply_hex\":\"%s\",\"truncated\":%s,\"requested_ms\":%llu,\"received_ms\":%llu}\n",did,trace.hex.c_str(),n>66?"true":"false",(unsigned long long)trace.requested,(unsigned long long)now());fflush(log);}
   if(n==5&&b[2]==0x7f&&b[3]==0x22&&b[4]==0x78){++trace.pending;continue;}
   trace.stage="validate";Sample sample;uint64_t received=now();
   #ifdef SUPRA_V22
   if(did==0x5940){if(n!=6||b[2]!=0x62||b[3]!=0x59||b[4]!=0x40||received<trace.requested||received-trace.requested>100)fail("gear reply rejected");sample.value=b[5];sample.at=trace.requested;sample.valid=true;trace.stage="accepted";return sample;}
#endif
   if(!pressureCandidate(sample,did,&b[0]+2,n-2,trace.requested,received)){const char* why=pressureRejection(did,&b[0]+2,n-2,trace.requested,received);fail(why?why:"pressure candidate rejected");}
   trace.stage="accepted";return sample;
  }
  fail("pressure frame limit");
 }catch(const std::exception& e){
  const int saved=errno;trace.reason=e.what();
  if(trace.reason=="socket"||trace.reason=="local bind"||trace.reason=="connect"||trace.reason=="connect completion"||trace.reason=="select"||trace.reason=="send"||trace.reason=="receive")trace.error=saved;
  throw;
 }
 return Sample();
}
struct BoostReader {
 unsigned failures;uint64_t retryAt,cycle,session;BoostErrorJournal errors;BoostCandidate lastGood;
#ifdef SUPRA_V22
 TripJournal trip;uint64_t nextSummary,nextFailure;unsigned totalFailures,suppressedFailures;bool failureReported;
#endif
 BoostReader():failures(0),retryAt(0),cycle(0),session(now())
#ifdef SUPRA_V22
 ,nextSummary(0),nextFailure(0),totalFailures(0),suppressedFailures(0),failureReported(false)
#endif
 {}
 BoostCandidate sample(const char* local,const char* gateway,Monitor& monitor,FILE* log){
  BoostCandidate result;errors.flush(now(),log);if(now()<retryAt){
#ifdef SUPRA_V22
 return lastGood;
#else
 return result;
#endif
 }
  uint64_t start=now(),deadline=start+100;++cycle;PressureTrace trace;unsigned previousFailures=failures;bool failed=false;
  try{result.absolute=pressureRead(local,gateway,0x4205,deadline,monitor,log,trace);result.ambient=pressureRead(local,gateway,0x4201,deadline,monitor,log,trace);failures=0;retryAt=0;}
  catch(const std::exception&){failed=true;if(failures<3)++failures;if(failures>=3)retryAt=now()+1000;monitor.guard();}
  uint64_t t=now();std::ostringstream fields;
  fields<<"\"boost_event\":"<<jsonString(failed?"failure":previousFailures?"recovered":"sample")<<",\"monotonic_ms\":"<<boostUnsigned(t)
   <<",\"wall_epoch\":"<<boostSigned(time(0))<<",\"worker_pid\":"<<boostSigned(getpid())<<",\"reader_start_ms\":"<<boostUnsigned(session)
   <<",\"cycle\":"<<boostUnsigned(cycle)<<",\"cycle_start_ms\":"<<boostUnsigned(start)<<",\"cycle_elapsed_ms\":"<<boostUnsigned(t-start)
   <<",\"consecutive_failures\":"<<boostUnsigned(failures)<<",\"previous_failures\":"<<boostUnsigned(previousFailures)<<",\"retry_at_ms\":"<<boostUnsigned(retryAt)
   <<",\"absolute_obtained\":"<<(result.absolute.valid?"true":"false")<<",\"ambient_obtained\":"<<(result.ambient.valid?"true":"false")
   <<",\"last_good_absolute_ms\":"<<boostUnsigned(lastGood.absolute.at)<<",\"last_good_ambient_ms\":"<<boostUnsigned(lastGood.ambient.at)
   <<",\"persistent_write_errors\":"<<boostUnsigned(errors.errors())<<","<<trace.fields(t);
  if(failed||previousFailures){if(log)fprintf(log,"{%s}\n",fields.str().c_str());errors.event(fields.str(),t,log);}
  #ifdef SUPRA_V22
  if(failed){++totalFailures;if(t>=nextFailure||totalFailures==1){failureReported=true;trip.event(fields.str()+",\"coalesced_failures\":"+boostUnsigned(suppressedFailures),t);suppressedFailures=0;nextFailure=t+30000;}else ++suppressedFailures;}
  if(!failed&&(failureReported||t>=nextSummary)){failureReported=false;trip.event(fields.str()+",\"coalesced_failures\":"+boostUnsigned(suppressedFailures)+",\"failures_total\":"+boostUnsigned(totalFailures),t);suppressedFailures=0;nextSummary=t+10000;}
  // Keep ONLY the previous complete accepted pair, with original timestamps.
  // HudCore still expires it at 300ms. Protocol/sentinel rejection clears it.
  if(failed){if(!strcmp(trace.stage,"validate")&&trace.reason!="response_late")lastGood=BoostCandidate();result=lastGood;}else lastGood=result;
#else
  if(failed)result=BoostCandidate();else lastGood=result;
#endif
  if(log){if(result.valid())fprintf(log,"{\"boost_candidate\":true,\"absolute_kpa\":%.6f,\"ambient_kpa\":%.6f,\"absolute_ms\":%llu,\"ambient_ms\":%llu,\"cycle\":%llu}\n",result.absolute.value,result.ambient.value,(unsigned long long)result.absolute.at,(unsigned long long)result.ambient.at,(unsigned long long)cycle);
   else fprintf(log,"{\"boost_candidate\":false,\"consecutive_failures\":%u,\"monotonic_ms\":%llu,\"cycle\":%llu}\n",failures,(unsigned long long)t,(unsigned long long)cycle);fflush(log);}
  return result;
 }
 void finish(FILE* log){errors.flush(now(),log,true);
#ifdef SUPRA_V22
 trip.event("\"diagnostic_reader_end\":true,\"cycles\":"+boostUnsigned(cycle)+",\"failures_total\":"+boostUnsigned(totalFailures)+",\"coalesced_failures\":"+boostUnsigned(suppressedFailures),now());
#endif
 }
};

#ifdef SUPRA_V22
// Serialized after pressure reads by the same thread/tester owner. No separate
// polling process. Unknown, transitional, stale and failed reads are unavailable.
struct ManualGearReader {
 uint64_t retryAt,nextSummary;unsigned failures;ManualLever latest;TripJournal trip;
 ManualGearReader():retryAt(0),nextSummary(0),failures(0){}
 ManualLever sample(const char* local,const char* gateway,Monitor& monitor,FILE* log){
  if(now()<retryAt)return latest;
  PressureTrace trace;ManualLever value;bool failed=false;unsigned previous=failures;
  try{Sample raw=pressureRead(local,gateway,0x5940,now()+100,monitor,log,trace);value=decodeManualLever((unsigned)raw.value,raw.at);failures=0;retryAt=0;}
  catch(const std::exception&){failed=true;if(failures<3)++failures;if(failures>=3)retryAt=now()+1000;}
  uint64_t t=now();
  if(value.raw!=latest.raw||value.state!=latest.state||t>=nextSummary||(!failed&&previous)){
   std::string fields="\"gear_event\":true,\"read_failed\":"+std::string(failed?"true":"false")+",\"raw\":"+boostUnsigned(value.raw)+",\"display_valid\":"+(verifiedManualGearDisplay(value,t).valid?"true":"false")+","+trace.fields(t);
   trip.event(fields,t);if(log)fprintf(log,"{%s}\n",fields.c_str());nextSummary=t+10000;
  }
  latest=value;return value;
 }
};
#endif
