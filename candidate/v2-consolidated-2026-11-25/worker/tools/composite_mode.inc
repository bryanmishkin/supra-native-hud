// Separate, bounded composite experiment. Does NOT alter V1 startup or worker.
// Only the two existing reserved slots. Full graph withdrawal for each changed
// frame; optional unchanged-tile retention; no occupied-ID overwrite or claim of uninterrupted visibility.
// Host build can connect only to loopback. QNX candidate remains unaudited.
static Bytes twoRoad(const Profile& p){
 Bytes b=p.setup[4].body;
 if(b.size()!=38 || read32(b,32)!=0x01000009 || b[36]||b[37])fail("unexpected road template");
 set32(b,32,0x01000008); Bytes tail(b.begin()+28,b.end());
 set32(tail,4,0x01000009);b.insert(b.end(),tail.begin(),tail.end());
 set32(b,9,(unsigned)b.size()-17);set32(b,24,(unsigned)b.size()-28);
 return b;
}
static void withdrawGraph(Ric& ric,const Profile& profile,bool& graph){
 ric.monitor.guard();if(ric.uncertain)fail("uncertain transport");
 if(graph){for(unsigned i=0;i<profile.cleanup.size();++i)ric.empty(profile.cleanup[i].method,profile.cleanup[i].body,2000);graph=false;}
}
static void disposeSlot(Ric& ric,bool* owned,unsigned i){
 if(owned[i]){unsigned id=0x01000008+i;ric.empty(8,removeBody(id),2000);if(ric.check(id,2000)){ric.uncertain=true;fail("resource retained");}owned[i]=false;}
}
static void detachPair(Ric& ric,const Profile& profile,bool& graph,bool* owned){
 withdrawGraph(ric,profile,graph);for(unsigned i=0;i<2;++i)disposeSlot(ric,owned,i);
}
static void compositeFresh(HudCore& core,const Input& in){
 const uint64_t t=now();if(t<in.rpm.at||t-in.rpm.at>300)fail("RPM stale");if(!core.observe(in,t))fail("invalid or nonmonotonic telemetry");
}
static int compositeMain(int argc,char** argv){
 const bool retain=argc==10&&!strcmp(argv[9],"--retain-unchanged");
 if(argc!=9&&!retain)return 64;
 bool demo=!strcmp(argv[1],"--parked-composite-demo");
 bool extent=!strcmp(argv[1],"--parked-composite-extent");
 if(!demo&&!extent&&strcmp(argv[1],"--parked-composite-rpm"))return 64;
 #if defined(__QNXNTO__) && !defined(SUPRA_COMPOSITE_TARGET_APPROVED)
 return 64; // explicit external ARM audit and parked admission required
 #endif
 #if !defined(__QNXNTO__) || defined(SUPRA_TEST)
 if(strcmp(argv[3],"127.0.0.1")||strcmp(argv[4],"127.0.0.1")||strcmp(argv[5],"127.0.0.1")||strcmp(argv[6],"test-only"))return 64;
 #endif
 char* end=0;long seconds=strtol(argv[7],&end,10);if(!end||*end||seconds<1||seconds>30)return 64;
 signal(SIGINT,stop);signal(SIGTERM,stop);signal(SIGPIPE,SIG_IGN);
 Ric ric;Profile profile;bool graph=false,owned[2]={false,false};unsigned frames=0,missed=0,flashChanges=0;bool lastLamp=false,haveLamp=false;uint64_t longest=0,visibleAt=0,runStart=0,lastSample=0,maxGap=0,maxAge=0,maxPoll=0;bool haveSample=false;unsigned uploadedTiles=0,retainedTiles=0;std::string reason="duration_complete";
 ShiftPolicy policy;policy.validated=demo;policy.gearSpecific=false;policy.fixedRpm=6500;SingleShift shift(policy);
 try{
  if(disabled())fail("disabled");profile=readProfile(argv[2]);profile.setup[4].body=twoRoad(profile);
  int fd=::open(argv[8],O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)fail("new journal required");ric.log=fdopen(fd,"w");if(!ric.log){close(fd);fail("journal");}
  ric.monitor.listenControl(argv[8]);connectTo(ric.connection,argv[5],30502,0,now()+2000);sockaddr_in address;socklen_t len=sizeof(address);if(getsockname(ric.connection.fd,(sockaddr*)&address,&len))fail("local port");
  ric.monitor.open(argv[6],argv[5],ntohs(address.sin_port),ntohl(address.sin_addr.s_addr));acquireAdmission(ric.monitor);checkpoint(ric);
  for(unsigned id=0x01000008;id<=0x01000009;++id)if(ric.check(id,2000))fail("bitmap pool in use");
  runStart=now();uint64_t deadline=runStart+seconds*1000,next=runStart;
  Bytes priorPrimary,priorTail;
  Config cfg;cfg.maxRpm=7000;cfg.shiftRpm=6500;cfg.thresholdsValidated=true;cfg.boostValidated=demo;HudCore core(cfg);
  while(now()<deadline){
   checkpoint(ric);uint64_t stamp=0,cycle=now();double rpm=0;
   if(demo||extent){stamp=cycle;uint64_t elapsed=cycle-runStart;rpm=extent?0:((elapsed<500||elapsed>=2000)?4200:6500);}
   else rpm=rpmSample(argv[3],argv[4],stamp,ric.monitor);
   fresh(stamp);uint64_t sampledAt=now();
   if(sampledAt<stamp||sampledAt<cycle)fail("invalid or nonmonotonic telemetry");
   if(haveSample&&stamp<lastSample)fail("invalid or nonmonotonic telemetry");
   uint64_t gap=haveSample?stamp-lastSample:0;lastSample=stamp;haveSample=true;if(gap>maxGap)maxGap=gap;
   uint64_t age=sampledAt-stamp;if(age>maxAge)maxAge=age;uint64_t poll=sampledAt-cycle;if(poll>maxPoll)maxPoll=poll;
   Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;in.rpm.valid=true;in.rpm.value=rpm;in.rpm.at=stamp;
   // Only synthetic demo has validated synthetic gear and pressures. Live mode
   // deliberately uses dashes and no shift cue until real calibration exists.
   if(demo){in.ambientKpa.valid=in.manifoldKpa.valid=true;in.ambientKpa.at=in.manifoldKpa.at=stamp;in.ambientKpa.value=100;in.manifoldKpa.value=200;}
   CompositeInput ci;if(!core.snapshot(in,now(),ci.frame))fail("invalid or nonmonotonic telemetry");
   if(demo){ci.gearValidated=ci.gear.valid=ci.pressureValidated=true;ci.gear.value=3;ci.gear.at=stamp;ci.ambientKpa=in.ambientKpa;ci.manifoldKpa=in.manifoldKpa;}
   bool lamp=shift.lit(ci,now());CompositeTiles tiles=composite(ci,now(),lamp);if(!tiles.draw)fail("invalid frame");
   if(extent){
    // Distinct end-marked reference tiles, matching established extent geometry.
    // All four new 68px tail columns are green, not an extrapolation of the old rail.
    for(unsigned t=0;t<2;++t){unsigned w=t?SUPRA_TAIL_WIDTH:150;Bytes& pix=t?tiles.tail:tiles.primary;
     for(unsigned y=0;y<36;++y)for(unsigned x=0;x<w;++x){unsigned pos=(y*w+x)*4;bool edge=x==0||x==w-1||y==0||y==35;bool rail=t&&x>=w-4;bool tick=t&&(x==8||x==32||x==55)&&y>=8&&y<=27;pix[pos]=rail?0:tick?255:edge?(t?0:255):0;pix[pos+1]=rail?255:tick?255:edge?(t?180:200):0;pix[pos+2]=rail?0:tick?255:edge?(t?255:0):0;pix[pos+3]=255;}
    }
   }
   // Redraw only when pixels changed. Even if identical, check freshness and
   // cooperative revocation every cycle; never queue/replay a missed frame.
   if(tiles.primary!=priorPrimary||tiles.tail!=priorTail){
    const bool changed[2]={tiles.primary!=priorPrimary,tiles.tail!=priorTail};
    bool keep[2]={retain&&graph&&owned[0]&&!changed[0],retain&&graph&&owned[1]&&!changed[1]};
    unsigned frameUploads=0,frameRetained=0;
    if(graph||owned[0]||owned[1]){
     withdrawGraph(ric,profile,graph);
     // Check retained ownership before any new write. A vanished bitmap after
     // withdrawal is not a successful rebind; stop on the ambiguous state.
     for(unsigned i=0;i<2;++i)if(keep[i]){checkpoint(ric);compositeFresh(core,in);if(!ric.check(0x01000008+i,DRAW_ACK_MS)){ric.uncertain=true;fail("retained resource absent");}}
     for(unsigned i=0;i<2;++i)if(!keep[i])disposeSlot(ric,owned,i);
    }
    checkpoint(ric);compositeFresh(core,in);
    Bytes imgs[2];if(!keep[0])imgs[0]=encodeRleTile(tiles.primary,150);if(!keep[1])imgs[1]=encodeRleTile(tiles.tail,SUPRA_TAIL_WIDTH);
    const unsigned widths[]={150,SUPRA_TAIL_WIDTH};
    for(unsigned i=0;i<2;++i){if(keep[i]){++frameRetained;continue;}checkpoint(ric);compositeFresh(core,in);unsigned id=0x01000008+i;if(ric.check(id,DRAW_ACK_MS))fail("slot occupied");checkpoint(ric);compositeFresh(core,in);owned[i]=true;ric.empty(3,bitmapBodyTile(id,imgs[i],widths[i]),DRAW_ACK_MS);if(!ric.check(id,DRAW_ACK_MS)){ric.uncertain=true;fail("upload absent");}++frameUploads;}
    for(unsigned i=0;i<profile.setup.size();++i){checkpoint(ric);compositeFresh(core,in);graph=true;ric.empty(profile.setup[i].method,profile.setup[i].body,DRAW_ACK_MS);}
    compositeFresh(core,in);visibleAt=now();if(visibleAt<stamp||visibleAt<cycle)fail("invalid or nonmonotonic telemetry");if(visibleAt-stamp>maxAge)maxAge=visibleAt-stamp;uploadedTiles+=frameUploads;retainedTiles+=frameRetained;uint64_t cost=visibleAt-cycle;if(cost>longest)longest=cost;
    ++frames;if(haveLamp&&lamp!=lastLamp)++flashChanges;haveLamp=true;lastLamp=lamp;priorPrimary=tiles.primary;priorTail=tiles.tail;
    if(fprintf(ric.log,"{\"composite_frame\":%u,\"rpm\":%.2f,\"sample_ms\":%llu,\"ack_ms\":%llu,\"cycle_ms\":%llu,\"lamp\":%s,\"synthetic\":%s,\"sample_gap_ms\":%llu,\"sample_age_at_ack_ms\":%llu,\"poll_ms\":%llu,\"uploaded_tiles\":%u,\"retained_tiles\":%u}\n",frames,rpm,(unsigned long long)stamp,(unsigned long long)visibleAt,(unsigned long long)cost,lamp?"true":"false",(demo||extent)?"true":"false",(unsigned long long)gap,(unsigned long long)(visibleAt-stamp),(unsigned long long)poll,frameUploads,frameRetained)<0||fflush(ric.log))fail("journal failure");
   }
   const unsigned interval=demo?25:250;next+=interval;if(now()>next){++missed;next=now()+interval;} // no catch-up bursts
   while(now()<next&&now()<deadline){checkpoint(ric);compositeFresh(core,in);usleep(5000);}
  }
 }catch(const std::exception& e){reason=e.what();}
 bool clean=false;
 try{ric.monitor.pump();if(!ric.uncertain&&!ric.monitor.foreign&&!ric.monitor.unhealthy){ric.cleaning=true;detachPair(ric,profile,graph,owned);}clean=!graph&&!owned[0]&&!owned[1];}catch(...){clean=false;}
 ric.monitor.finishControl(clean);
 // Never infer optical pass, no road-use permission, no automatic restart.
 printf("{\"reason\":\"%s\",\"frames\":%u,\"cleanup_verified\":%s,\"factory_activity\":%s,\"monitor_unknown\":%s,\"shared_instance_preserved\":true,\"max_cycle_ms\":%llu,\"missed_ticks\":%u,\"lamp_changes\":%u,\"uninterrupted_visibility_proven\":false,\"synthetic\":%s,\"retention_candidate\":%s,\"max_sample_gap_ms\":%llu,\"max_observed_sample_age_ms\":%llu,\"max_poll_ms\":%llu,\"uploaded_tiles\":%u,\"retained_tiles\":%u}\n",reason.c_str(),frames,clean?"true":"false",ric.monitor.foreign?"true":"false",ric.monitor.unhealthy?"true":"false",(unsigned long long)longest,missed,flashChanges,(demo||extent)?"true":"false",retain?"true":"false",(unsigned long long)maxGap,(unsigned long long)maxAge,(unsigned long long)maxPoll,uploadedTiles,retainedTiles);
 return clean&&(reason=="duration_complete"||reason=="signal"||reason=="factory_navigation_request"||reason=="disabled")?0:2;
}
