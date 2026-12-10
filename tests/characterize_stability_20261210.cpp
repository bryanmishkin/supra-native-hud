// Characterizes current defects, NOT a test claiming those defects are fixed.
// Actual production state/conversion/core code; modeled time and serialized
// reply boundary, no network or target execution. Expected assertions must be
// revised into regression checks when the implementation is corrected.
#include "factory_diagnostics.hpp"
#include "boost_input.hpp"
#include "diagnostic_recovery.hpp"
#include <cassert>
#include <cstdio>
#include <cstring>
using namespace supra;
using namespace nbt::most;

static void initialize(FactoryDiagnosticState& d) {
    d.route(0x1002); d.connected=0x1002; d.self=0x205e; d.admitted=true;
}
static Msg response() {
    Msg m; m.txType=0; m.varTag=2; m.varVal=0; m.src=0x1002; m.dst=0x205e;
    m.fblock=6; m.inst=0xf0; m.fkt=0x50; m.opType=12; m.hdrTag=0;
    const unsigned char body[]={0xf0,0x63,0x71,1,0xf,0xb,0x12,0,5,0x62,0x42,5,0x32,0};
    m.data.assign(body,body+sizeof(body)); return m;
}
static bool consume(FactoryDiagnosticState& d, Msg m, uint64_t at) {
    std::vector<unsigned char> wire=buildMessage(m); View v;
    assert(parseView(&wire[0],wire.size(),v)); return d.consume(v,at);
}
static bool boostVisible(uint64_t age, bool routeAvailable) {
    Config c; c.thresholdsValidated=c.boostValidated=true;
    c.maxRpm=7000; c.shiftRpm=6000; c.boostStaleMs=routeAvailable?400:300;
    Input i; i.ownershipConfirmed=i.overlayStateKnown=i.connected=true;
    i.rpm.valid=true; i.rpm.value=3000; i.rpm.at=1000+age;
    i.manifoldKpa.valid=i.ambientKpa.valid=true;
    i.manifoldKpa.value=110; i.ambientKpa.value=100;
    i.manifoldKpa.at=i.ambientKpa.at=1000;
    HudCore h(c); Update u=h.update(i,1000+age); assert(u.frame.visible);
    return u.frame.boostVisible;
}
int main() {
    const unsigned char query[]={0x22,0x42,5}; Msg sent;
    FactoryDiagnosticState timely; initialize(timely);
    assert(timely.begin(query,3,1100)); assert(timely.take(1001,sent));
    assert(consume(timely,response(),1099));
    assert(timely.result==FactoryDiagnosticState::Complete);
    Sample s;
    // pressureRead uses caller now(), not callback time, after readFactory.
    assert(!pressureCandidate(s,0x4205,&timely.reply[0],timely.reply.size(),1000,1105));
    assert(!strcmp(pressureRejection(0x4205,&timely.reply[0],timely.reply.size(),1000,1105),"response_late"));
    assert(pressureCandidate(s,0x4205,&timely.reply[0],timely.reply.size(),1000,1099));
    assert(s.at==1000); // Proposed timestamp propagation must not refresh age.
    puts("REPRODUCED: timely callback 99ms rejected at caller 105ms; same bytes accepted using callback time");

    FactoryDiagnosticState late; initialize(late);
    assert(late.begin(query,3,1100)); assert(late.take(1001,sent));
    assert(consume(late,response(),1105));
    assert(late.result==FactoryDiagnosticState::Expired && late.reply.empty());
    FactoryDiagnosticState wrong; initialize(wrong);
    assert(wrong.begin(query,3,1100)); assert(wrong.take(1001,sent));
    Msg bad=response(); ++bad.src;
    assert(!consume(wrong,bad,1050) && wrong.result==FactoryDiagnosticState::Waiting);
    wrong.expire(); assert(!wrong.begin(query,3,1200));
    assert(consume(wrong,response(),1110) && wrong.reply.empty());
    assert(wrong.begin(query,3,1300));
    puts("CONTROL: truly late/wrong-source replies rejected; abandoned transaction blocks reuse until drained");

    assert(boostVisible(350,true)); assert(!boostVisible(350,false));
    assert(!boostVisible(401,true));
    puts("REPRODUCED: identical cached factory pair at age350ms changes visibility solely with route flag");
    DiagnosticRecovery recovery; const unsigned expected[]={100,250,500,1000,2000};
    for(unsigned i=0;i<5;++i){recovery.failed(2000);assert(recovery.until()-2000==expected[i]);}
    recovery.accepted(4000); assert(recovery.ready(4000)&&!recovery.failures());
    puts("CONTROL: shared backoff reaches2000ms and success clears it; no stale-data grace added");
}
