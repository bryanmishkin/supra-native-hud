// Actual reader/session implementation with a disclosed modeled MOST provider.
// No car, native QNX execution or real diagnostic responder is involved.
#define main standalone_main
#include "../tools/supra_standalone.cpp"
#undef main
#include <cassert>
int main(){
 unsetenv("SUPRA_V22_TRIP_BASE");unsetenv("SUPRA_V2_BOOST_ERRORS");
 setenv("SUPRA_TEST_FACTORY_DIAGNOSTIC_DELAY_MS","60",1);
 setenv("SUPRA_TEST_FACTORY_CALLER_DELAY_MS","55",1);
 DiagnosticSession connection;Monitor monitor;BoostReader reader(&connection);
 BoostCandidate pair=reader.sample("127.0.0.1","127.0.0.1",monitor,0);
 assert(pair.valid()&&pair.factoryDiagnostics&&pair.absolute.factoryDiagnostics&&pair.ambient.factoryDiagnostics);
 assert(pair.absolute.transportGeneration==pair.ambient.transportGeneration);
 // The second callback arrived at60ms, caller returned115ms later. It is valid;
 // sample age remains request-start time and cannot be refreshed by returning.
 assert(now()-pair.ambient.at>=110&&pair.ambient.at>pair.absolute.at);
 setenv("SUPRA_TEST_NO_FACTORY_DIAGNOSTICS","1",1);
 assert(connection.useFactory()&&!connection.available(now()));
 BoostCandidate retained=reader.sample("127.0.0.1","127.0.0.1",monitor,0);
 assert(retained.factoryDiagnostics&&retained.absolute.at==pair.absolute.at&&retained.ambient.at==pair.ambient.at);
 assert(reader.cycle==1&&!reader.failures); // No TCP attempt/backoff while provider unavailable.
 Config config;config.thresholdsValidated=config.boostValidated=true;config.maxRpm=7000;config.shiftRpm=6000;config.boostStaleMs=400;
 Input input;input.connected=input.overlayStateKnown=input.ownershipConfirmed=true;input.rpm.valid=true;input.rpm.value=3000;input.rpm.at=pair.absolute.at+350;input.manifoldKpa=retained.absolute;input.ambientKpa=retained.ambient;
 HudCore core(config);assert(core.update(input,pair.absolute.at+350).frame.boostVisible);
 input.rpm.at=pair.absolute.at+401;assert(!core.update(input,pair.absolute.at+401).frame.boostVisible);
 unsetenv("SUPRA_TEST_NO_FACTORY_DIAGNOSTICS");
 StandardMetricReader extra;uint64_t requested=0;Bytes bytes=extra.read(5,"127.0.0.1","127.0.0.1",now()+100,monitor,0,connection,requested);
 assert(extra.responseFactory&&extra.responseMs-requested<100&&now()-requested>100);
 Sample decoded;assert(decodeStandardMetric(MetricCoolant,&bytes[0],bytes.size(),requested,extra.responseMs,decoded)&&decoded.at==requested);
 // A genuinely late reply remains rejected, with no valid replacement value.
 unsetenv("SUPRA_TEST_FACTORY_CALLER_DELAY_MS");setenv("SUPRA_TEST_FACTORY_DIAGNOSTIC_DELAY_MS","110",1);
 PressureTrace trace;bool rejected=false;
 try{pressureRead("127.0.0.1","127.0.0.1",0x4205,now()+100,monitor,0,trace,&connection);}catch(const std::exception&){rejected=true;}
 assert(rejected&&trace.receivedMs>=trace.requested+100&&trace.reason=="factory_reply_deadline");
 puts("Production reader regression passed: callback timing, immutable source age, cached provenance, provider-loss hold, extra metric timing and genuine late rejection.");
}
