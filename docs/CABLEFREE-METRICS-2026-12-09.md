# Cable-free metric transport candidate — 9 December 2026

**Original offline candidate; superseded by the [successful car service probe](FACTORY-METRICS-CAR-2026-12-09.md) and [timing correction](FACTORY-METRICS-FIX-2026-12-09.md).** The following describes the original fixture/candidate scope. The separate candidate can obtain boost, manual gear and all five selectable additions through the existing factory client when the diagnostic TCP connection is refused. The host tests use a disclosed modeled MOST provider. The original Supra registry advertises the relevant service; no original Supra reply through this tunnel has yet been collected.

## What V1 actually solved

V1 first selected the internal diagnostic route. That route is already inherited by the current resident; reinstalling the same address selection would not be a new fix. Commit `e3735717a7d390d54c6b9c306fd08c2ef15798c2` instead moved RPM to the factory EngineSpeed2 feed. The later V1 startup follow-up records owner acceptance without the cable. Current tach/RPM and sport HP/TQ retain factory feeds, but boost, gear and the added metrics use diagnostic TCP. The earlier connected tests and unplug continuation did not qualify their cable-free cold start.

The owner's9December photo shows RPM989 with boost/gear unavailable after starting without ENET. It supplies no machine-side connection error by itself. Separately, original8December logs contain prolonged QNX261/ECONNREFUSED before diagnostic replies. The all-five-additions problem also has an independently reproduced [scheduling defect](PUBLIC-2.1-METRIC-SCHEDULING-2026-12-09.md), corrected in this candidate.

## Source and actual retained service evidence

The retained [ID6 Apps reference](https://github.com/inotbarnacle/ID6_apps_prerelease/tree/25bfa75ab5e21c4816ce2357f20718688b960175) documents its intended MOST DME diagnostic tunnel and implements it in `source/native/src/most/most_link.c` and `most_proto.c`. Source revision, file hashes and MIT attribution are retained. Its author's different BMW reportedly accepted service22 reads without OBD attached; service01 remains explicitly untested there. This is a candidate transport, not borrowed Supra acceptance.

The original19November `most-baseline/observer.stdout`, SHA-256 `0816d3c7c2e021dceb7071ceac7ee57ce158f930e10bf222891e98bf31270e8e`, contains112 registry entries in its first snapshot, including key06F0 at address1002. This is an original DSI registry observation, not a raw A01 capture and not a tunnel reply. Runtime code resolves the current registry and matching connection notification; it never hardcodes1002 as the live destination.

A bounded retained-HMI review also identified Vehicle OilTemperature, EngineTemperature, Battery2 and CarSpeed2 decoders. Their physical scaling and availability are not qualified here. The previously tested Vehicle228/C0-D09 alternatives do not supply the verified numbered manual gear. No raw byte from those properties has been relabeled as a useful new metric. No stock software command that enables this Supra's unavailable diagnostic TCP service has been established.

## Implementation

`SUPRA_FACTORY_DIAGNOSTICS` adds one diagnostic key to the existing factory client's registration, with the existing serialized sender and single asynchronous diagnostic owner. It switches eligible reads after three connection-stage failures, including later failures after an earlier successful TCP connection. It does not require a second production DSI client. Normal release/build scripts do not enable this experimental flag; `environment/build-cablefree-candidate.sh` creates only a separate candidate worker.

The fixed allowlist contains the existing pressure4205/4201, gear5940, identityF101, standard support pages and the five selected service01 metrics. The reference's active tunnel envelope wraps those read-only requests; this is not passive capture. There are no arbitrary diagnostic commands, actuator writes, coding, security/session transitions or reset operations. Native client admission and route ownership remain required.

Responses must match the registered client/provider, envelope direction, inner ECU, service and DID/PID, lengths and normal transmission variant. One transaction owns the reply slot. Timeout does not free a sent request for reuse until a matching final response drains it. Losing the provider with an unanswered request disables this experimental route for the process lifetime: a same-address reconnect cannot disambiguate a delayed reply. Existing TCP retry may still recover. This conservative limitation is explicit, not a claim of universal self-recovery.

The existing100ms pressure-pair/gear and50ms optional request budgets remain. A slow tunnel returns unavailable values rather than old values presented as fresh. Logs label the transport and record actual inner reply bytes, without fabricating an ENET header. RPM/tach polling remains independent of diagnostic reply waits, though both use the existing sender. An indefinitely blocked native DSI send is not ruled out by host tests and remains a target-runtime concern.

## Offline results and target artifact

All seven actual-host-worker cases pass with a real refused loopback TCP endpoint and a modeled MOST/RPM provider: default fields, all five additions, missing provider, wrong ECU, invalid gear, slow provider and STOP while waiting. All runs release the loopback renderer's owned resources. The successful cases return boost/gear and all five added values; failure cases preserve unavailable states. Maximum observed simulated RPM gap was23ms. This is not physical acquisition or display latency.

The production factory callback/poll source also passes30 modeled replies, registration/connect ordering, strict attribution, deadline, late-reply and disconnect controls under address/undefined-behavior sanitizers. The DSI boundary is mocked; no native QNX diagnostic service ran in these tests.

Five actual-host-CLI probe cases pass: complete fixed sequence, identity mismatch, unavailable provider, late reply and malformed baseline. No sensor request follows an identity failure. The qualification probe accepts the retained68-byte F101 identity; an initial64-byte metric limit was corrected for this fixed identity request before a car run. Other metric responses retain their smaller bound. Default TCP worker regressions for defaults, all extras and both starvation controls pass, as do bounded boost-log retention/failure tests.

Final candidate SHA-256: `1212382344d13391336bb7a0167dbfa55b3937e130d3777704bcfcc44360c166`. Built with retained QNX6.5 gcc4.4.2 ARMv7 little-endian C++98. ELF32 ARM interpreter `/usr/lib/ldqnx.so.2`; dependencies are `libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, `libc.so.3`. Captured dependency/import checks pass with no unresolved strong symbols. Dynamic DSI loading, actual target execution and service behavior remain untested. Earlier builds and failed host controls are retained privately.

## Prepared car check and acceptance boundary

The [brief next-car check](NEXT-CABLEFREE-METRICS-CHECK.md) preserves logs before any restart, verifies the current installation, pauses the existing diagnostic owner with the established cleanup procedure, and runs the separate identity-gated probe. It does not install this worker or alter startup/settings. It stops after at most one identity and eleven fixed sensor/support reads, with a20-second process alarm after entering probe mode. Its longer1-second per-read observation ceiling measures responsiveness; it does not qualify the production freshness budgets.

The immediate decision is whether the actual Supra service accepts the known identity and metric reads, and how long they take. Positive replies slower than existing budgets require further engineering, not silently relaxed freshness. A positive connected probe is still not a cable-free cold-start result. Complete acceptance requires the candidate running from the beginning of a normal cold start with ENET absent, plus healthy reads and normal factory handoff. No such physical run, installation or startup change occurred this turn.

Installed public2.1/internal2.4, settings, menus, permanent startup, original firmware, V1/V2 rollback and V4 are unchanged. The published release remains2.0.1.
