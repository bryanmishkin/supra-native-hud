// Acquisition-only host fixture. Uses production reader, session and HudCore.
// No receiver, HUD ownership, handoff socket, factory monitor or ECU is emulated.
#define main unusedProductionWorkerMain
#include "tools/supra_standalone.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=3)return 64;
 unsigned seconds=(unsigned)strtoul(argv[2],0,10);if(seconds<1||seconds>8)return 64;
 if(!getenv("SUPRA_TEST_ISOLATED_PORTS")||strcmp(getenv("SUPRA_TEST_ISOLATED_PORTS"),"1"))return 64;
 signal(SIGPIPE,SIG_IGN);
 FILE* log=fopen(argv[1],"wx");if(!log)return 65;
 DiagnosticSession session;BoostReader boost(&session);ManualGearReader gear(&session);
 Monitor monitor; // No display is acquired, so the ownership lifecycle is outside this component test.
 Config config;config.frameMs=100;config.maxRpm=7000;config.shiftRpm=6500;config.thresholdsValidated=config.boostValidated=true;
 HudCore core(config);uint64_t end=now()+seconds*1000;
 unsigned iterations=0;
 while(now()<end){
  uint64_t start=now();BoostCandidate pressure=boost.sample("127.0.0.1","127.0.0.1",monitor,log);
  ManualLever lever=gear.sample("127.0.0.1","127.0.0.1",monitor,log);
  uint64_t at=now();Input input;input.connected=input.ownershipConfirmed=input.overlayStateKnown=true;
  input.rpm.valid=true;input.rpm.value=6500;input.rpm.at=at;pressure.apply(input);
  Update result=core.update(input,at);Sample selected=verifiedManualGearDisplay(lever,at);
  if(result.action==Present)printf("{\"at\":%llu,\"absolute_ms\":%llu,\"ambient_ms\":%llu,\"boost_valid\":%s,\"gear_valid\":%s,\"gear\":%.0f,\"iterations\":%u}\n",(unsigned long long)at,(unsigned long long)pressure.absolute.at,(unsigned long long)pressure.ambient.at,result.frame.boostVisible?"true":"false",selected.valid?"true":"false",selected.value,++iterations);
  uint64_t elapsed=now()-start;if(elapsed<100)usleep((100-elapsed)*1000);
 }
 boost.finish(log);session.reset();fclose(log);return 0;
}
