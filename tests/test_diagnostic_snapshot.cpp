// Exercise the exact production codec and timestamp rules, with no I/O.
#define main unusedWorkerEntry
#include "../tools/supra_standalone.cpp"
#undef main
#include <cassert>
#include <limits>
int main(){
 BoostCandidate value,decoded;FactoryDiagnosticStatus status,out;
 const uint64_t stamp=now();
 value.absolute.value=180;value.ambient.value=100;
 value.absolute.valid=value.ambient.valid=true;
 value.absolute.at=stamp-20;value.ambient.at=stamp-10;
 value.absolute.factoryDiagnostics=value.ambient.factoryDiagnostics=true;
 value.absolute.transportGeneration=value.ambient.transportGeneration=7;
 value.sport.at=stamp-30;value.sport.power=200;value.sport.torque=240;
 value.sport.powerValid=value.sport.torqueValid=true;value.sport.powerUnit=value.sport.torqueUnit=2;
 DiagnosticPacket good=diagnosticPack(value,status,1);
 assert(diagnosticUnpack(good,good.at,decoded,out));
 assert(decoded.absolute.at==stamp-20&&decoded.ambient.at==stamp-10);
 // Republishing cannot turn cached observations into fresh samples.
 DiagnosticPacket republished=diagnosticPack(decoded,out,2);
 assert(republished.samples[0].at==good.samples[0].at&&republished.samples[1].at==good.samples[1].at);
 assert(republished.sportAt==stamp-30&&decoded.sport.power==200&&decoded.sport.powerValid);
 for(unsigned i=0;i<22;++i){
  DiagnosticPacket bad=good;uint64_t received=good.at;
  switch(i){
   case 0:++bad.magic;break;case 1:++bad.version;break;case 2:bad.kind=0;break;
   case 3:++bad.at;break;case 4:received+=251;break;
   case 5:bad.samples[0].at=bad.at+1;break;
   case 6:bad.samples[0].flags=8;break;
   case 7:bad.samples[0].value=std::numeric_limits<double>::quiet_NaN();break;
   case 8:bad.samples[0].value=std::numeric_limits<double>::infinity();break;
   case 9:++bad.samples[0].generation;break;
   case 10:bad.samples[0].flags=1;break;
   case 11:bad.gearAt=bad.at+1;break;case 12:bad.gear=7;break;
   case 13:bad.gearState=99;break;case 14:bad.poisoned=2;break;
   case 15:bad.state=99;break;
   case 16:bad.sportAt=bad.at+1;break;case 17:bad.sportFlags=4;break;
   case 18:bad.power=std::numeric_limits<double>::quiet_NaN();break;
   case 19:bad.torque=-1;break;case 20:bad.powerUnit=256;break;case 21:bad.torqueUnit=256;break;
  }
  assert(!diagnosticUnpack(bad,received,decoded,out));
 }
 assert(diagnosticUnpack(good,good.at+250,decoded,out));
 puts("Diagnostic snapshots: original timestamps and source pairing retained; 22 malformed/future/stale inputs rejected");
}
