// Optional service01 reads share the pressure/gear thread and connection.
// At most one transaction uses otherwise idle cycle time. No extra DSI client.
struct StandardMetricReader {
 StandardSupport support;ExtraReadings latest;uint64_t due[5],retryAt;unsigned cursor;
 StandardMetricReader():retryAt(0),cursor(0){for(unsigned i=0;i<5;++i)due[i]=0;}
 Bytes read(unsigned pid,const char* local,const char* gateway,uint64_t deadline,Monitor& monitor,FILE* log,DiagnosticSession& connection,uint64_t& requested){
  PressureTrace trace;trace.requested=requested=now();trace.stage="standard_connect";
  try{
   int fd=connection.acquire(local,gateway,deadline,trace);Bytes q;put32(q,4);q.push_back(0);q.push_back(1);q.push_back(0xf4);q.push_back(0x12);q.push_back(1);q.push_back(pid);
   sendBytes(fd,q,deadline,&monitor);
   for(unsigned i=0;i<24;++i){
    Bytes h=receive(fd,6,deadline,&monitor);unsigned n=read32(h,0),kind=(h[4]<<8)|h[5];
    if(n<2||n>8192)fail("standard frame length");
    const char* e=diagnosticGatewayError(kind);if(e)fail(e);
    Bytes b=receive(fd,n,deadline,&monitor);
    if(kind==0x12){Bytes ack;put32(ack,2);ack.push_back(0);ack.push_back(0x13);ack.push_back(0);ack.push_back(0xf4);sendBytes(fd,ack,deadline,&monitor);continue;}
    if(kind!=1||b[0]!=0x12||b[1]!=0xf4)continue;
    Bytes p(b.begin()+2,b.end());
    if(p.size()==3&&p[0]==0x7f&&p[1]==1&&p[2]==0x78)continue;
    if(log){fprintf(log,"{\"standard_pid\":%u,\"requested_ms\":%llu,\"received_ms\":%llu,\"reply_hex\":\"",pid,(unsigned long long)requested,(unsigned long long)now());for(unsigned j=0;j<p.size()&&j<64;++j)fprintf(log,"%02x",p[j]);fprintf(log,"\",\"payload_bytes\":%u,\"truncated\":%s}\n",(unsigned)p.size(),p.size()>64?"true":"false");}
    if(p.size()<2||p[0]!=0x41||p[1]!=pid)fail("standard unexpected reply");
    return p;
   }
   fail("standard frame limit");
  }catch(...){connection.reset();throw;}
  return Bytes();
 }
 void service(const DisplayProfile& profile,const char* local,const char* gateway,uint64_t cycleStart,Monitor& monitor,FILE* log,DiagnosticSession& connection){
  bool wanted[5]={false,false,false,false,false};bool any=false;
  for(unsigned i=0;i<5;++i)if(profile.slots[i]>=MetricOil){wanted[profile.slots[i]-MetricOil]=true;any=true;}
  for(unsigned i=0;i<5;++i)if(!wanted[i])latest.samples[i]=Sample();
  uint64_t t=now();if(!any||t<retryAt||t<cycleStart||t-cycleStart>=50)return;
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
  try{Bytes p=read(pid,local,gateway,t+50,monitor,log,connection,requested);
   if(selected==5){if(!support.accept(&p[0],p.size()))fail("standard support rejected");}
   else{Sample value;if(!decodeStandardMetric(selected+MetricOil,&p[0],p.size(),requested,now(),value))fail("standard value rejected");latest.samples[selected]=value;due[selected]=now()+(selected+MetricOil==MetricSpeed?200:500);}
  }catch(const std::exception& e){
   connection.reset();
   if(selected<5){latest.samples[selected]=Sample();due[selected]=now()+1000;}
   else retryAt=now()+1000;
   if(log)fprintf(log,"{\"standard_error\":true,\"pid\":%u,\"requested_ms\":%llu,\"failed_ms\":%llu,\"reason\":%s}\n",pid,(unsigned long long)requested,(unsigned long long)now(),jsonString(e.what()).c_str());
  }
 }
};
