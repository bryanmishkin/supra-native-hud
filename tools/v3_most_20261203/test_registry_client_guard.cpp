// Host-only check of the existing repository client's destination restriction.
// Linked to fake_dsi_client, never to the QNX connection implementation.
#include "most/client.hpp"
#include "fake_dsi_client.hpp"
#include <assert.h>
#include <stdio.h>

static void tap(const nbt::most::View&, nbt::most::MsgClass, void*) {}
int main() {
    using namespace nbt::most;
    fake_dsi::reset();
    Client c;
    assert(c.setTap(tap, 0));
    assert(c.allowSend(2, 0));
    assert(c.start("OfflineGuardFixture"));
    fake_dsi::attach();
    const unsigned char registration[] = {1, 0, 0, 0, 0x5f, 0x20};
    fake_dsi::data(kInfoClientResponse, registration, sizeof registration);
    assert(c.state() == kUp);
    Msg m = {};
    m.txType = 0; m.varTag = 1; m.fblock = 2; m.inst = 0;
    m.fkt = 0xa01; m.opType = kOpGet;
    m.dst = 0x1001; assert(!c.send(m));
    m.dst = 0x1000; assert(!c.send(m));
    m.dst = 0x00ff; assert(!c.send(m));
    // Synthetic in-range positive control, never a discovered destination.
    m.dst = 0x0fff; assert(c.send(m));
    m.opType = kOpStatus; assert(!c.send(m));
    unsigned processRequests = 0;
    for (size_t i = 0; i < fake_dsi::calls.size(); ++i)
        if (fake_dsi::calls[i].kind == fake_dsi::Call::kRequest &&
            fake_dsi::calls[i].id == kReqProcessMessage) ++processRequests;
    assert(processRequests == 1 && c.stats().sent == 1 && c.stats().sendRefused == 4);
    puts("PASS: existing Client::send refuses historical NetworkMaster1001; native server validation remains untested. One synthetic in-range fake-DSI control only.");
}
