# V2.2.1 diagnostic and logging stabilization — 7 December 2026

V2.2.1 is an offline upgrade candidate. **Installed V2.2, its menus, firmware, vehicle and V4 are unchanged.** The changes address diagnosed retry/logging behavior and reduce connection churn. They do not establish that the intermittent physical-car outage is eliminated.

## What changed

- One diagnostic thread now owns one sequential connection for pressure4205/4201 and verified gear5940. It reuses a healthy socket, discards it after any failed transaction, and reconnects if EOF or pending unsolicited/late bytes exist before the next request. It never drains guessed records into the next request. All requests remain the existing read-only22 requests; no diagnostic session, reset or configuration command was added. The connection closes at thread shutdown and is close-on-exec.
- Pressure and gear use250ms after the third failure,500ms after the fourth and1000ms after subsequent failures. The first two failures have no added wait beyond the acquisition loop. Success resets the counter. This replaces immediate one-second waits after the third and every later failure. Pressure's shared100ms pair budget and the HUD's300ms freshness limit remain. No stale values are given new timestamps.
- A complete pressure pair is published before waiting for gear. A failed, transitional, unknown or expired gear remains unavailable; mapping and timestamps are unchanged. The display/RPM thread and factory arbitration remain independent.
- Gateway error headers now have explicit classifications, last-complete-header bytes and connection generation/reuse fields. The saved zero-length0041 remains an error; it is not ignored or accepted as data.
- RAM pressure-log write/rotation failures disable that journal with an explicit stderr notice and allow acquisition to continue. Previously a failed rotation threw before sampling on every cycle. This does not change initial exclusive-file admission or guarantee nonblocking filesystem behavior. Persistent trip/error logging retains its separate limits and failure reporting.
- Trip boost records have one monotonic/wall timestamp pair. Worker-exit entries include the parsed reason, exit/signal status, frame count, cleanup result, factory/unknown flags and bounded result/stderr tails. Escaped JSON is bounded too, preventing control bytes from expanding a tail past the journal's8192-byte record limit. No recovery, stale-RPM, ownership or cleanup gate was weakened.

## Protocol evidence and its limits

The primary [EdiabasLib implementation at3a5c2e87](https://github.com/uholeschak/ediabaslib/blob/3a5c2e87f4c17c3dc932167396bb2dcbcda3f0df/EdiabasLib/EdiabasLib/EdInterfaceEnet.cs) identifies0041 as incorrect control word and retains a TCP diagnostic client/stream for requests. The primary [Scapy HSFZ implementation at29433fc0](https://github.com/secdev/scapy/blob/29433fc0c4a83472faf0eaa72a1ce466bf5f4966/scapy/contrib/automotive/bmw/hsfz.py) independently names that control value and distinguishes control framing from diagnostic address fields. Pinned source bytes/identities are retained privately. These implementations support the classification and persistent-session design; they do not prove why the reference car produced0041 or that connection churn caused the saved failure.

The original vehicle records still lack the complete wire exchange. The test named `recorded-sequence` is an explicitly modeled sequence of the observed failure classes, not original packet replay: one gear0041, three pressure deadlines and one receive closure. The installed worker's one-second waits contributed to the recorded2,446ms vehicle dropout; the modeled comparison below is a separate measurement.

## Measured offline results

| Check | Result and scope |
| --- | --- |
| Healthy six-second polling | Candidate:177 diagnostic requests over1 connection, zero failures; saved V2.2 host control:177 requests over177 connections. Both cleanly withdraw. |
| Persistent connection run |30 seconds, 873 requests, 1 connection, zero pressure failures and clean withdrawal. |
| Modeled four-pressure-failure sequence | Unavailable display interval2,231ms on V2.2 versus1,036ms on candidate; four failures and one recovery each. Native RPM sample gap at most200ms in these host fixtures. |
| Longer fixed-time outage | Recovery and stale expiry pass. In this particular timing phase, candidate unavailability3,333ms versus2,343ms for V2.2; six versus four failed probes. The progressive schedule is not universally faster, and sustained failure retains a one-second retry ceiling. |
| Transport controls | Twelve cases pass, including fragmented/coalesced ACK and response, alive exchange,0041, unknown zero length, oversized length, duplicate response bytes, wrong DID, late reply and peer closing after every response. Rejected input never becomes a new accepted reading. |
| Existing gear/pressure integration | Nine cases pass: N/R/1–6, transient/persistent pressure loss, gear loss, unknown/transition/unverified-neutral/wrong-DID gear and pressure sentinel. All362 frames complete; numeric pressure age remains at most301ms including test-clock rounding. |
| Shift settings |100 captured host uploads match steady/flash state, enable/disable, threshold changes and immediate-ON activation. |
| Supervisor | Six radio/navigation cycles, acknowledged-idle requirement, dashboard Off/On/invalid handling and clean automatic return pass.60.48s repeated pressure loss/recovery causes zero worker restarts, advancing heartbeat/RPM and bounded RAM journals. This existing peer closes after each transaction; it tests lifecycle compatibility, not persistent-socket endurance. |
| Uncertain cleanup | Missing removal acknowledgment still quarantines the application. Ten real supervisor exit records across the tests retain structured outcomes;63 trip records parse with no duplicate keys. |
| Logging and retention | Address/undefined sanitizer lifecycle tests pass three start/rotate/stop runs plus failed rotation with continued acquisition. Four exit-record controls retain the final reason after startup chatter, reject malformed output and bound escaped tails. Existing trip tests pass contention, reserve/partial-write failures, segment/session eviction, corrupt-index and symlink refusal. |
| Upgrade transaction |194 inherited V2/V2.1/V2.2/V2.2.1 checks pass, including interrupted replacement, pinned-baseline refusal, rollback and preference/fault preservation. |

The first four-second sustained-outage run ended before the bounded retry could recover and failed its final-numeric assertion. Its original logs remain in `recovery-tests/`. Extending observation to six seconds demonstrated recovery without changing production code. A separate60-second bounded-worker invocation was refused before opening connections by the existing30-second cap; the harness now validates that range. The cap was preserved, and the long supervisor run used its already established lifecycle mode. No failure was erased or reclassified as a pass.

## Paired receiver verification

The actual candidate host worker also ran through the existing external relay into a disposable copy of the unchanged paired008 receiver. The analyzer matches complete230×36 upload pixels at the established HUD destination(207,55), with all eight verified gear states in both steady and flash modes, threshold6500/6600/7000 changes and light Off/On. 45 steady and45 flash screenshots match complete frames. Both complete displays restore byte-exactly after each mode and final withdrawal; all seven receiver input identities remain unchanged.

Telemetry and monitoring are disclosed host fixtures; native receiver rendering is real emulated execution. This is the existing230×36 path, not full408×132 activation, target-QNX execution or a fresh native-menu test. Menu binaries are unchanged.

## Target build and recovery

Final source snapshot:64 files match the checkout. Licensed local QNX6.5 SDK, GCC4.4.2, GNU C++98, ARMv7 little endian,32-bit ET_EXEC, interpreter `/usr/lib/ldqnx.so.2`. Static ABI and versioned import comparison against the exact installed V2.2 binaries and retained libraries passes: zero unresolved strong imports;12 optional unresolved weak imports per audit. Required libraries remain `libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, `libc.so.3`. Static validation is not target execution.

| Final artifact | SHA-256 |
| --- | --- |
| Supervisor | `80dda4875bf470a334440bb5192ccf376c09ec7f8eb205b539d4ca4f1d6f2e83` |
| Worker | `872299d010117d090e216f6181c6ec0e21ae74f2475522e4e78d4070f32c0de0` |

The [portable preparation and recovery instructions](V2-2-1-INSTALL-KIT-README.md) retain exact installed V2.2 rollback, pinned15-file identities and the original transaction gates. The menu/settings package and startup files are not part of this replacement. V2.1 recovery remains separately preserved. Physical acceptance still needs a newly authorized parked session: fresh baseline health/identities, actual target logging and shared-connection behavior, factory return and owner display confirmation. A later ordinary drive is needed to judge the intermittent dropout.

Private evidence is under `outputs/v221-stabilization-20261207/`, including failed controls, both build iterations, exact source snapshots, request histories, logs, screenshots and rollback. Firmware, profiles, binaries and SDK material remain outside Git. No car connection was made.

Saved: [verified GitHub and private Drive recovery](V2-2-1-BACKUP-2026-12-07.md). The frozen private kit contains the engineering report before this receipt link was appended.
