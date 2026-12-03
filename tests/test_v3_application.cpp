#include "../experiments/v3/application.hpp"
#include <cassert>
#include <cstdio>
#include <limits>
using namespace supra;using namespace supra::v3;
static Sample sample(double v,uint64_t at){Sample s;s.value=v;s.at=at;s.valid=true;return s;}
static Telemetry input(uint64_t at){Telemetry t;t.driving.connected=t.driving.ownershipConfirmed=t.driving.overlayStateKnown=true;t.driving.rpm=sample(1000,at);return t;}
int main(){
 Config c;c.maxRpm=7000;c.shiftRpm=6500;c.thresholdsValidated=true;Application app(c);Telemetry t=input(1000);
 assert(app.tick(t,1000,false).operation==None); // No speculative binding.
 Command upload=app.tick(t,1000,true);assert(upload.operation==UploadInactive);
 t.driving.factoryOverlay=true;Command clear=app.acknowledge(upload.token,true,t,1001,true);assert(clear.operation==ClearOwnedResources);
 assert(app.acknowledge(upload.token,true,t,1002,true).operation==None); // Obsolete ACK cannot bind.
 app.acknowledge(clear.token,true,t,1003,true);assert(app.idle());
 t=input(1100);upload=app.tick(t,1100,true);Command bind=app.acknowledge(upload.token,true,t,1101,true);assert(bind.operation==BindInactive);
 t.driving.overlayStateKnown=false;clear=app.acknowledge(bind.token,true,t,1102,true);assert(clear.operation==ClearOwnedResources);
 app.tick(t,1352,true);assert(app.quarantined());assert(app.tick(input(1400),1400,true).operation==None);
 app.resetAfterVerifiedCleanup();t=input(1500);upload=app.tick(t,1500,true);clear=app.tick(t,1750,true);assert(clear.operation==ClearOwnedResources);
 app.acknowledge(clear.token,true,t,1751,true);assert(app.idle());
 app.resetAfterVerifiedCleanup();t=input(2000);upload=app.tick(t,2000,true);bind=app.acknowledge(upload.token,true,t,2001,true);app.acknowledge(bind.token,true,t,2002,true);
 t=input(2100);assert(app.tick(t,2100,true).operation==None); // Identical visible pixels do not use transport.
 t=input(2200);t.driving.rpm.value=3000;upload=app.tick(t,2200,true);assert(upload.operation==UploadInactive);
 clear=app.tick(t,2199,true);assert(clear.operation==ClearOwnedResources); // Clock rollback.
 app.resetAfterVerifiedCleanup();t=input(3000);upload=app.tick(t,3000,true);
 t=input(3200);bind=app.acknowledge(upload.token,true,t,3200,true);assert(bind.operation==BindInactive);
 t=input(3400);clear=app.acknowledge(bind.token,true,t,3400,true);assert(clear.operation==ClearOwnedResources); // Fresh current input cannot make old pending pixels fresh.
 app.resetAfterVerifiedCleanup();unsigned frames=0,clears=0;
 for(unsigned i=0;i<10000;++i){uint64_t now=3000+i*100;t=input(now);t.driving.rpm.value=700+(i%60)*100;t.driving.factoryOverlay=i%101==0;
  Command cmd=app.tick(t,now,true);
  if(cmd.operation==UploadInactive){++frames;Command b=app.acknowledge(cmd.token,true,t,now+1,true);assert(b.operation==BindInactive);app.acknowledge(b.token,true,t,now+2,true);}
  else if(cmd.operation==ClearOwnedResources){++clears;app.acknowledge(cmd.token,true,t,now+1,true);}
  assert(!app.quarantined());assert(app.bufferedBytes()<=2*230*36*4);
 }
 t=input(2000000);t.rawGear=sample(7,2000000);assert(!t.gear(2000000).valid);t.gearVerified=true;t.gearMap[7]=3;assert(t.gear(2000000).value==3);assert(!t.gear(2000301).valid);
 t.ethanol=sample(75,2000000);assert(!t.fuel(2000000).valid);t.ethanolVerified=true;assert(t.fuel(2000000).valid);assert(!t.fuel(2001001).valid);t.ethanol.value=101;assert(!t.fuel(2000000).valid);t.ethanol.value=std::numeric_limits<double>::quiet_NaN();assert(!t.fuel(2000000).valid);
 printf("PASS frames=%u factory_clear_cycles=%u simulated_ms=1000000; no external transport claimed\n",frames,clears);
}
