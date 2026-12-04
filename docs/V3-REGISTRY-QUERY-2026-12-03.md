# Current-registry query: partial native trace and observation decision

[Verified source/private evidence recovery](V3-REGISTRY-ADAPTER-BACKUP-2026-12-03.md).

This is Track A of the offline alternatives investigation starting from `a8e3963146981febb9433afbc47d6bd3f9312fea`. **A correlated ordinary-DSI registry query is not established.** The parallel native-query worker was interrupted by a platform content check before completing its request/reply tests. Its source and disassembly are retained privately; they are not counted as successful native execution. The interruption supplied no specific cause or rejected tool operation. No interrupted fixture was rerun or bypassed.

## Original observation, separately verified

`audit_registry_observation.py` verifies the original19 November `most-baseline/observer.stdout`, SHA-256 `0816d3c7c2e021dceb7071ceac7ee57ce158f930e10bf222891e98bf31270e8e`. Its single112-row snapshot contains NetworkMaster key`0x0200` at address`0x1001`, with assigned observer address`0x205f`. This address is independently present in historical vehicle evidence; it is not inferred from the old fixture's synthetic source. It is **not a current address** to hardcode in a new request.

The observation records15,069ms,2,609 messages,117 aggregated headers, zero dropped headers/snapshots, no NetworkMaster headers and no81/82 row. No query was sent. There are no payloads, individual reply ordering, transmission/variant fields or per-snapshot freshness witness. It establishes neither a new remote registry reply nor complete startup history. No provider-absence conclusion follows.

## Static native edges retained

The exact captured `most` executable and retained library fixture are the inputs already pinned by `native_chb.py`; the new private `partial-assessment.json` records hashes. The following are static instruction findings, not a completed outgoing query test:

| Edge | Evidence / limit |
| --- | --- |
| Native master discovery | NetworkMaster A00 Status handler`0x136ffc` passes the message instance at`+0x19` and source at`+0x16` into`0x136f34`. That function stores the supplied source at shadow`+0x24` and updates the provider. The complete outgoing instance-selection contract remains unexecuted. |
| Request builder |`0x135e04` checks a pending-key vector at`+0x58/+0x5c` and state fields before constructing a MessageType through`0x119798` and sending through adapter`0x140920`. There are distinct empty/full-key branches; transmission, operation, variant and payload must be measured before proposing a request. |
| Internal reply routing | Dispatcher`0x139dac` routes FBlock2 Status/Error to the installed shadow handler`0x1374b4` and returns handled1. This raises a concrete ordinary-client visibility issue; completed request/reply delivery and unchanged-state notification behavior were not demonstrated this turn. |

The existing [registry-ingress result](V3-MOST-BACKEND-2026-12-03.md) executes an already-decoded Status and publishes synthetic/re-encoded registry data. It does not fill the new outgoing-request or fresh-reply correlation gaps. Its synthetic source`0x1001` must remain labeled even though a historical observation independently contains that numeric address.

## Existing client validation remains intact

The repository's `Client::send` intentionally accepts destination addresses`0x0100..0x0fff`. A new host-only test, linked to `fake_dsi_client.cpp`, confirms that it rejects historical NetworkMaster address`0x1001`, also rejects`0x1000`, below-range`0x00ff`, and a Status operation, while admitting one explicitly synthetic in-range positive control. No real connection is opened and no guard is relaxed.

This is **repository client validation**, not proof that the native DSI server rejects NetworkMaster requests. Existing RPM probes use a lower-level DSI interface for another function block; that does not establish permission or reply routing for NetworkMaster. An ordinary registered client's native acceptance must be tested separately, without changing validation results or impersonating an owner.

Reproduce the host check from the repository:

```sh
c++ -std=c++11 -Wall -Wextra -Werror -pthread -Ivendor/nbt/src -Ivendor/nbt/tests tools/v3_most_20261203/test_registry_client_guard.cpp vendor/nbt/src/most/client.cpp vendor/nbt/tests/fake_dsi_client.cpp -o NEW_PRIVATE_OUTPUT/client-guard-host
NEW_PRIVATE_OUTPUT/client-guard-host
```

The output parent must already exist; choose a new private output. This is a host test, not a deployable query tool.

## Decision and exact remaining experiment

No correlated vehicle observation design is released. The native test still needed is: construct the shadow through the retained client-mode binding, feed a disclosed A00 fixture to establish its master naturally, exercise the outgoing pending-key/Get path, and compare matching fresh A01 replies against no reply and unchanged-state replies. In the same bounded fixture, verify ordinary DSI registration/validation and whether the reply reaches the requesting client's message callback, the shared registry publisher, both or neither. Do not substitute the shadow's privileges for client privileges. The prepared partial probe is not proof these prerequisites are satisfied.

A successfully correlated current-state reply could address which registrations exist **at the observation time** without startup capture. The present evidence does not establish an ordinary-client means to obtain that reply. Even if established, it would not recover transient startup entries or by itself identify a compatible Supra drawing consumer. Startup-capture engineering remains paused; this partial result is not a reason to expand it.

Private evidence: `outputs/v3-registry-query-2026-12-03/` and `outputs/v3-registry-alternatives-2026-12-03/`. Source, unfinished probe and host results are preserved separately. V1/V2, the early-capture kit, original firmware and the car are unchanged.
