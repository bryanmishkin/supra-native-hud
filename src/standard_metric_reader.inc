// Optional service01 reads share the pressure/gear thread and connection.
// At most one bounded transaction follows primary publication. No extra DSI client.
struct StandardMetricReader {
 uint64_t responseMs,responseGeneration;bool responseFactory;
 StandardSupport support;ExtraReadings latest;uint64_t due[5],retryAt;unsigned cursor;
 StandardMetricReader():responseMs(0),responseGeneration(0),responseFactory(false),retryAt(0),cursor(0){for(unsigned i=0;i<5;++i)due[i]=0;}
 Bytes read(unsigned pid,const char* local,const char* gateway,uint64_t deadline,Monitor& monitor,FILE* log,DiagnosticSession& connection,uint64_t& requested){
  responseMs=responseGeneration=0;responseFactory=false;PressureTrace trace;trace.service=1;trace.pid=pid;trace.requested=requested=now();trace.stage="standard_connect";
  try{
#ifdef SUPRA_FACTORY_DIAGNOSTICS
   if(connection.useFactory()){
    const unsigned char query[]={1,(unsigned char)pid};Bytes p=connection.readFactory(query,sizeof(query),deadline,trace);
    if(p.size()<2||p[0]!=0x41||p[1]!=pid)fail("standard unexpected reply");
    if(p.size()!=((pid==0||pid==32||pid==64)?6U:pid==0x42?4U:3U))fail("standard payload length");
    if(log)fprintf(log,"{\"diagnostic_transport\":\"factory_most_candidate\",\"standard_pid\":%u,\"reply_hex\":\"%s\",\"requested_ms\":%llu,\"received_ms\":%llu}\n",pid,trace.hex.c_str(),(unsigned long long)requested,(unsigned long long)trace.receivedMs);
    responseMs=trace.receivedMs;responseGeneration=trace.connectionGeneration;responseFactory=true;connection.accepted(trace,log);return p;
   }
#endif
   int fd=connection.acquire(local,gateway,deadline,trace);Bytes q;put32(q,4);q.push_back(0);q.push_back(1);q.push_back(0xf4);q.push_back(0x12);q.push_back(1);q.push_back(pid);
   trace.stage="standard_send_request";sendBytes(fd,q,deadline,&monitor);
   for(unsigned i=0;i<24;++i){
    trace.stage="standard_read_header";Bytes h=receive(fd,6,deadline,&monitor);unsigned n=read32(h,0),kind=(h[4]<<8)|h[5];
    trace.kind=kind;trace.length=n;trace.frames=i+1;trace.payload(&h[0],h.size());trace.headerHex=trace.hex;trace.hex.clear();trace.source=trace.destination=0;
    if(n>8192)fail("standard frame length");
    const char* e=diagnosticGatewayError(kind);if(e)fail(e);
    if(n<2)fail("standard frame length");
    trace.stage="standard_read_body";Bytes b=receive(fd,n,deadline,&monitor);trace.source=b[0];trace.destination=b[1];trace.payload(&b[0]+2,n-2);
    if(kind==0x12){Bytes ack;put32(ack,2);ack.push_back(0);ack.push_back(0x13);ack.push_back(0);ack.push_back(0xf4);sendBytes(fd,ack,deadline,&monitor);continue;}
    if(kind!=1||b[0]!=0x12||b[1]!=0xf4)continue;
    Bytes p(b.begin()+2,b.end());
    if(p.size()==3&&p[0]==0x7f&&p[1]==1&&p[2]==0x78)continue;
    if(log){fprintf(log,"{\"standard_pid\":%u,\"requested_ms\":%llu,\"received_ms\":%llu,\"reply_hex\":\"",pid,(unsigned long long)requested,(unsigned long long)now());for(unsigned j=0;j<p.size()&&j<64;++j)fprintf(log,"%02x",p[j]);fprintf(log,"\",\"payload_bytes\":%u,\"truncated\":%s}\n",(unsigned)p.size(),p.size()>64?"true":"false");}
    trace.stage="standard_validate";
    if(p.size()<2||p[0]!=0x41||p[1]!=pid)fail("standard unexpected reply");
    if(p.size()!=((pid==0||pid==32||pid==64)?6U:pid==0x42?4U:3U))fail("standard payload length");
    responseMs=now();trace.stage="accepted";connection.accepted(trace,log);return p;
   }
   fail("standard frame limit");
  }catch(const std::exception& e){const int saved=errno;trace.reason=e.what();
   if(trace.reason=="socket"||trace.reason=="local bind"||trace.reason=="connect"||trace.reason=="connect completion"||trace.reason=="select"||trace.reason=="send"||trace.reason=="receive")trace.error=saved;
   connection.failed(trace,log);throw;}
  return Bytes();
 }
 void service(const DisplayProfile& profile,const char* local,const char* gateway,uint64_t cycleStart,Monitor& monitor,FILE* log,DiagnosticSession& connection){
  unsigned mask=0;for(unsigned i=0;i<5;++i)if(profile.slots[i]<MetricCount)mask|=1U<<profile.slots[i];
  serviceMask(mask,local,gateway,cycleStart,monitor,log,connection);
 }
 void serviceMask(unsigned mask,const char* local,const char* gateway,uint64_t cycleStart,Monitor& monitor,FILE* log,DiagnosticSession& connection){
  bool wanted[5]={false,false,false,false,false};bool any=false;
  for(unsigned i=0;i<5;++i)if(mask&(1U<<(i+MetricOil))){wanted[i]=true;any=true;}
  for(unsigned i=0;i<5;++i)if(!wanted[i])latest.samples[i]=Sample();
  // A healthy pressure pair plus gear can already cost50ms. An elapsed-time
  // admission gate here can starve every support/value request indefinitely.
  // The shared owner still serializes requests and honors recovery; grant one
  // optional transaction after publishing primaries. Measured factory replies
  // took54-66ms; allow100ms there, keeping TCP's50ms deadline.
  uint64_t t=now();if(!any||t<retryAt||!connection.available(t)||t<cycleStart)return;
  unsigned selected=5,pid=support.next();
  if(support.done()){
   for(unsigned j=0;j<5;++j){unsigned i=(cursor+j)%5;
    if(wanted[i]&&t>=due[i]&&support.supports(metricDefinition(i+MetricOil).pid)){selected=i;break;}}
   // Road speed has a shorter freshness window. Give it a bounded priority
   // after250ms; slower readings still get intervening cycles.
   const unsigned speed=MetricSpeed-MetricOil;
   if(wanted[speed]&&support.supports(metricDefinition(MetricSpeed).pid)&&t>=due[speed]&&
      (!latest.samples[speed].valid||t-latest.samples[speed].at>=250))selected=speed;
   if(selected==5)return;cursor=(selected+1)%5;pid=metricDefinition(selected+MetricOil).pid;
  }
  uint64_t requested=0;
  unsigned budget=50;
#ifdef SUPRA_FACTORY_DIAGNOSTICS
  budget=connection.optionalBudget();
#endif
  try{Bytes p=read(pid,local,gateway,t+budget,monitor,log,connection,requested);
   if(selected==5){if(!support.accept(&p[0],p.size()))fail("standard support rejected");}
   else{Sample value;if(!decodeStandardMetric(selected+MetricOil,&p[0],p.size(),requested,responseMs,value))fail("standard value rejected");value.factoryDiagnostics=responseFactory;value.transportGeneration=responseGeneration;latest.samples[selected]=value;due[selected]=now()+(selected+MetricOil==MetricSpeed?200:500);}
  }catch(const std::exception& e){
   connection.reset();
   if(selected<5){latest.samples[selected]=Sample();due[selected]=now()+1000;}
   else retryAt=now()+1000;
   if(log)fprintf(log,"{\"standard_error\":true,\"pid\":%u,\"requested_ms\":%llu,\"failed_ms\":%llu,\"reason\":%s}\n",pid,(unsigned long long)requested,(unsigned long long)now(),jsonString(e.what()).c_str());
  }
 }
};
