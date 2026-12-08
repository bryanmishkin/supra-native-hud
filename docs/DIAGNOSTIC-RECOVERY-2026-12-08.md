# Persistent boost/gear loss: retained cause and shared recovery

The retained long outages include **diagnostic TCP connection refusal**, before a pressure or gear request can be sent. They are not explained by gear mapping, an unchanged gear, or display layout. A separate, confirmed client defect allowed one reader to reconnect immediately after the other timed out. This change coordinates recovery across the existing single diagnostic owner. It does not establish why the vehicle gateway refused connections or claim that a client retry policy can make an unavailable service accept them.

Installed/public2.0.1, saved settings, startup, original inputs and V4 are unchanged. All work was offline. The owner's current drive has not been collected; the observations below are older retained originals, not a diagnosis falsely attributed to newly retrieved logs.

## Original evidence

The previous [consolidated review](RECENT-LOG-HARDENING-2026-12-08.md) selected129 command-provenance-mapped original copies. This pass rechecked every original hash and reread the cited full files. Private original copies, line references and hashes are retained under `outputs/diagnostic-recovery-20261208/retained/`.

| Finding | What the original records establish |
| --- | --- |
| Meaning of errno261 | The retained licensed QNX6.5 SDK header defines261 as `ECONNREFUSED`,254 as `ECONNRESET`. The header hash and extracted constants are retained. Linux errno numbers were not substituted. `connectTo` obtains the connection error from `SO_ERROR` and the reader saves it before closing the socket. |
| Original packet confirmation | The retained timing-session `initial-startup.pcap` contains16 outbound SYNs answered by matching gateway RST/ACKs, then one SYN answered by SYN/ACK. Reply ACKs match each SYN's sequence plus one. Refusals arrive129–2,180µs after the SYN, before application requests. This separate short startup window corroborates the meaning of connection refusal; it is not a capture of the long generation3 outage. |
| Generation3 prolonged failure | Seventeen completed reader lifetimes report all1,658 pressure attempts failed; the largest reports725 failures. The retained corresponding connection-failure events report261. Coalescing means not every attempted read has its own error record. This is not17 drives or proof of17 crashes. |
| Same-worker recovery | A subsequent reader reports51 failures, then a valid pressure pair at1,870,958ms and gear at1,870,978ms in the same worker. The immediately preceding retained refusal is at1,861,472ms. Restarting that worker was not necessary for this recovery. Intervening unsampled service state is unknown. |
| Older independent window | The [December7 analysis](V2-2-LOG-ANALYSIS-2026-12-07.md) retained123 consecutive connection-refused pressure attempts without recovery in that finite window. |
| Replies after reconnect | Six original pre2.0.1 failures contain another DID's positive reply on a new connection. For example: ambient request306,003ms → deadline306,088ms → gear request306,091ms → ambient reply306,101ms. The reverse direction is also recorded: gear timeout634,976ms → pressure request634,977ms → gear reply634,994ms. |

Boost and gear both use the diagnostic gateway. RPM/HP/TQ use the independent factory feed. Therefore those values can continue while both diagnostic values expire. A stationary gear still needs a fresh valid reading; preserving its last number indefinitely would hide a failed acquisition path.

These application records establish failure boundaries, not the gateway's internal reason. They do not distinguish a non-listening service, an explicit network rejection, readiness/activation state or another gateway-side cause. The earlier ENET-unplug tests establish continuation during an already working session, not universal untouched cold-start availability. The separate accepted V1 cable-free start also prevents claiming that the cable is always necessary.

The original startup PCAP is2,097,171 bytes, SHA256 `c7b3fa51190526734b51f127b38d088045a566c1ab7a724cb0f51171f3c56655`. It contains10,368 packet records,2,811 relevant diagnostic TCP packets and no capture-shortened packet records. The existing bounded startup recorder limits total retained bytes; this is not unlimited drive coverage or proof of no capture loss. The analysis reuses the existing classic-PCAP/Ethernet reader and retains packet numbers, file offsets, timestamps, TCP sequence/ACK witnesses and original bytes. It does not guess application framing or explain why the gateway generated resets.

## Confirmed client defect and change

The old `DiagnosticSession` discarded a failed socket, but `BoostReader` and `ManualGearReader` had independent retry clocks. After a pressure timeout, the same thread could immediately open another connection and issue gear, or vice versa. The original1–3ms gaps demonstrate this scheduling behavior. One socket owner did not provide one recovery policy for the logical tester.

`DiagnosticRecovery` now supplies a shared nonblocking retry deadline:100,250,500,1,000 and then2,000ms after consecutive ambiguous failures. Pressure, gear and optional service01 reads all honor it. Deferred readers do not extend the deadline, manufacture failures or refresh old samples. A valid attributed reply resets the failure streak. Retrying continues at the bounded rate; there is no give-up latch or restart requirement.

The100ms first wait is a recovery-policy choice, not a proven maximum ECU response lifetime. A new TCP socket still does not prove freshness. Known framing, address, DID/service/PID, payload length, age and sentinel checks remain in place. A reply arriving after the quiet interval can still fail validation; it is never accepted as the other reading. Same-DID old replies cannot be universally distinguished without a protocol transaction identity that this interface does not supply.

Correctly attributed pressure sentinel/range/negative replies do not impose the shared transport wait, so invalid pressure alone does not starve otherwise healthy gear acquisition. The prior per-reader backoffs remain. Healthy polling, factory RPM pacing, shift logic and300ms pressure freshness are unchanged. The earlier tach maximum correction remains included.

The journals now record symbolic target error names, shared retry deadline/streak, request service/PID, connection identity, last successful reply, coalesced failures and explicit reader-stop state. `reply_recovered` means one validated reply, not that every metric is fresh. Shutdown preserves an outstanding outage and its accumulated counters rather than implying recovery. Existing journal bounds and storage-failure behavior are retained.

## Offline validation and limits

`tests/diagnostic_recovery_worker.py` runs the real host worker, renderer and socket code with loopback peers and the existing disclosed factory-feed boundary. Cross-request controls use retained payload shapes with modeled delivery after reconnect. They are not packet replays or a model proven to describe the gateway's internals.

- Old source reproduces secondary wrong-request failures after pressure, gear and optional-reading timeouts. With shared recovery, those bounded controls retain the initial failure but avoid the second request while the modeled prior reply remains outstanding.
- In the final default-layout controls, fresh pressure returns roughly210–212ms after the faulted request. In the modeled five-second connection-refusal outage it returns1,107ms after service restoration. These are host software timings, not vehicle/ECU/windshield measurements. Some isolated losses wait longer than the old aggressive retry; the tradeoff is deliberate and does not slow healthy RPM polling.
- A deliberately longer-lived old reply still reaches the new connection, is rejected with `response_did`, and is followed by successful recovery. This negative control prevents treating the quiet interval as universal attribution proof.
- Permanent refusal remains unavailable, keeps retrying for the full30-second bounded run, preserves pending-outage counters at exit and cleans up. Silent transport recovery, independent valid gear during pressure sentinel failure, and shutdown during recovery also pass. No stale readings are relabeled fresh.
- Recovery policy deadline/cap/reset tests and existing pressure-validation and bounded log-retention failure controls pass. Optional-metric and V23-only compatibility checks are retained separately in the evidence manifest.

Two worker-only target variants are built: V23 stabilization without new metric-menu features, and the public2.1/V24 candidate. Both use the retained QNX6.5 ARM32 compiler and pass ELF/interpreter, dependency-name and strong-import comparisons against the retained target runtime. Exact hashes and test results are in [the evidence summary](evidence/diagnostic-recovery-20261208.json). Compilation and static audits are not target execution or road acceptance. Neither artifact was installed or published as a release.

Failed fixture attempts remain private: an initial Mac clock-domain mismatch, an optional-reply lifetime that did not reproduce the intended baseline failure, a rejected34-second parked invocation (the worker correctly permits at most30), and a test link command missing `hud_core.cpp`. Those controls were corrected without relaxing production admission or duration bounds. The initial250ms wait experiment is retained separately; the final first wait is100ms.

## Remaining physical failure boundary

The client recovery defect is corrected and exercised offline. The long retained connection-refused incident was already retrying and eventually recovered within the same worker. Consequently this change cannot honestly be called a complete fix for a gateway that remains unavailable throughout a drive. Establishing the gateway's readiness/rejection cause still requires evidence of that state, or an independently qualified factory source that avoids this diagnostic dependency. The current drive's retained logs must first distinguish recurrence of261 from a different failure. No driving interaction, vehicle connection, activation attempt, restart or settings change was requested or performed this turn.

## Verified private recovery

Engineering commit `bc3a163933fec4a1cd4240ab465c21627ee7fa13` is pushed on `v2-ux`. The private `Supra-Diagnostic-Recovery-2026-12-08.zip` is7,576,748 bytes, SHA256 `70d57dbec6af6feaf707ccb27b16409831741ad9d6ec36760eeb3aed991ee1de`. Owner-only Drive metadata, a complete fresh download, ZIP integrity and all2,545 manifest members were verified. It retains cited originals/PCAP, analysis, failed fixture controls, final and baseline source, target artifacts/audits and the incremental Git bundle. The bundle explicitly requires baseline `17313853ebcf760f4ab50960d504d03d44d78587`. Immutable release tags and the separate V4 branch were verified unchanged; unpublished `tools/v22_settings_ux/` remains untouched.
