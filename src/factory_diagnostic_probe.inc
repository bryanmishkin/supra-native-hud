// Fixed, identity-gated read-only qualification. Never called by HUD mode.
// The longer observation deadline measures replies; it does not relax the
// worker's existing pressure/gear/optional freshness requirements.
static bool factoryProbeRead(const unsigned char* q,size_t n,Bytes& reply){
 uint64_t at=now();bool received=factoryDiagnosticRead(q,n,at+1000,reply);
 uint64_t elapsed=now()-at;FactoryDiagnosticStatus s=factoryDiagnosticStatus();
 printf("{\"transport\":\"factory_most_candidate\",\"request_hex\":\"");
 for(size_t i=0;i<n;++i)printf("%02x",q[i]);
 printf("\",\"received\":%s,\"requested_ms\":%llu,\"elapsed_ms\":%llu,\"provider\":%u,\"connected\":%u,\"self\":%u,\"route_generation\":%llu,\"poisoned\":%s,\"reply_hex\":\"",received?"true":"false",(unsigned long long)at,(unsigned long long)elapsed,s.provider,s.connected,s.self,(unsigned long long)s.generation,s.poisoned?"true":"false");
 for(size_t i=0;i<reply.size();++i)printf("%02x",reply[i]);
 puts("\",\"hud_writes\":0}");fflush(stdout);return received;
}
static int factoryDiagnosticProbe(const char* identityFile){
 signal(SIGPIPE,SIG_IGN);signal(SIGALRM,SIG_DFL);alarm(identityFile?20:8);
 try{
  Bytes expected;
  if(identityFile){struct stat st;if(lstat(identityFile,&st)||!S_ISREG(st.st_mode)||st.st_size<4||st.st_size>512)fail("expected identity must be a bounded regular file");
   std::ifstream f(identityFile,std::ios::binary);expected.resize(st.st_size);f.read((char*)&expected[0],expected.size());
   if(!f||expected[0]!=0x62||expected[1]!=0xf1||expected[2]!=1)fail("invalid expected identity");}
  bool started=startFactoryRpm();uint64_t until=now()+5000;
  while(started&&!factoryDiagnosticAvailable()&&now()<until)usleep(1000);
  FactoryDiagnosticStatus status=factoryDiagnosticStatus();
  printf("{\"provider_ready\":%s,\"provider\":%u,\"connected\":%u,\"self\":%u}\n",factoryDiagnosticAvailable()?"true":"false",status.provider,status.connected,status.self);fflush(stdout);
  const unsigned char identity[]={0x22,0xf1,1};Bytes reply;
  if(!started||!factoryProbeRead(identity,sizeof(identity),reply))fail("identity reply unavailable");
  if(!identityFile){puts("{\"identity_match_not_yet_verified\":true,\"probe_complete\":true}");alarm(0);return 0;}
  if(reply!=expected)fail("identity mismatch; no metric requests sent");
  puts("{\"identity_verified\":true}");fflush(stdout);
  const unsigned dids[]={0x4205,0x4201,0x5940};
  for(unsigned i=0;i<3;++i){const unsigned char q[]={0x22,(unsigned char)(dids[i]>>8),(unsigned char)dids[i]};if(!factoryProbeRead(q,3,reply))fail("metric reply unavailable; stopping without another request");}
  StandardSupport support;
  while(!support.done()){const unsigned char q[]={1,(unsigned char)support.next()};if(!factoryProbeRead(q,2,reply)||!support.accept(&reply[0],reply.size()))fail("support reply unavailable or invalid");}
  const unsigned pids[]={0x5c,5,0x42,0xd,0x33};
  for(unsigned i=0;i<5;++i){if(!support.supports(pids[i])){printf("{\"unsupported_pid\":%u}\n",pids[i]);continue;}
   const unsigned char q[]={1,(unsigned char)pids[i]};if(!factoryProbeRead(q,2,reply))fail("optional reply unavailable; stopping without another request");}
  puts("{\"probe_complete\":true,\"hud_writes\":0,\"physical_cold_start_qualified\":false}");fflush(stdout);alarm(0);return 0;
 }catch(const std::exception& e){fprintf(stderr,"Factory diagnostic probe: %s\n",e.what());alarm(0);return 2;}
}
