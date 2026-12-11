# Factory telemetry patterns and HUD stability — 11 December 2026

**There are concrete factory patterns we can reuse. The main differences concern
acquisition, shared sending and recovery, rather than the RPM or sport-value
decoders.** Original factory ARM execution confirms that observed properties
request notifications, cache incoming updates, notify consumers, and renew an
invalid property's notification request. Our feed primarily drives repeated Gets
through a sender shared by RPM, sport properties and diagnostics.

The final current-source host test reproduced a **662 ms gap between RPM requests**
with a nominal 650 ms optional sport-send delay. Cached RPM aged 660 ms during
that send, exceeding our 300 ms eligibility limit. Separate polling schedules and
diagnostic reply waits do not establish send-path isolation. This problem was
already identified in the 10 December recovery work; it is independently reproduced
here, not newly proven to have caused the owner's pickup incident.

Only research tools/tests/documentation change. Installed 2.4.4, the prepared 2.4.5
correction, public 2.1.1, settings, startup and firmware are unchanged. No vehicle
connection or installation occurred. The10December5:05–5:25 p.m.Chicago freeze
still has no captured incident logs.

## Which data paths are actually shared

| Value / destination | Established path | Unresolved boundary |
| --- | --- | --- |
| Our RPM and shift decision | MOST/DSI Vehicle 05/00, function`0xCD0` EngineSpeed2, validated logical source`0x5000`; two-byte big-endian quarter-RPM; callback cache | Actual upstream ECU/gateway/filter/cache chain and acquisition age. A Get is not proven to obtain a new engine measurement. |
| Factory HU sport horsepower/torque; our sport values | Vehicle`0xC7B` torque/power percentage pair,`0xC7A` scales,`0xC1F` units; native conversion and corresponding project decoders | Factory display values are not independently calibrated engine/wheel measurements. Exact torque estimator and HP/PS convention remain unqualified. |
| Our boost and verified manual gear | Existing single owner sends allowlisted diagnostic reads through the factory diagnostic service | Still request/reply diagnostics, not the sport-property subscription mechanism. |
| Our optional numeric speed, temperatures, voltage and atmospheric pressure | Selected standard diagnostic reads through that owner | Native Vehicle candidates exist, but units, availability and equivalence are not qualified enough to replace these reads. |
| Factory speed and speed-limit graphics | Existing 008 paired receiver evidence: native display state responds to simulated vehicle inputs independently of our custom bitmap lease | Not every physical ECU-to-receiver hop is traced. The speed-limit widget is separate from the road-speed producer. |

The property numbers and`0x5000` are logical service identifiers, **not CAN IDs**.
We cannot assume the head unit sends the HUD the same speed value obtained by our
diagnostic reader. The retained paired receiver already displays factory speed
without executing our HUD worker's telemetry path.

```mermaid
flowchart LR
    U["Upstream engine / vehicle state<br/>producer and acquisition clock unresolved"] -.-> V["Vehicle property provider"]
    N["Factory notification request"] --> V
    V --> D["MOST/DSI property Status"]
    D --> C["Factory cache and validity"]
    C --> S["HU sport display getters"]
    C --> R["Observers and invalid-property renewal"]
    R --> N
    D --> O["Our validated RPM / sport cache<br/>receipt timestamps"]
    P["Our repeated Gets<br/>shared native sender"] --> V
    P --> X["Factory diagnostic service<br/>one owned transaction"]
    X --> T["Boost / gear / selected extras"]
    O --> W["Our renderer and freshness checks"]
    T --> W
    W --> B["Custom bitmap / receiver lease"]
    F["Receiver vehicle inputs<br/>separate FP/GP path"] --> G["Factory speed / safety widgets"]
```

The dashed upstream edge is unresolved. The diagram does not assert that normal
receiver speed is supplied through our HU Vehicle property.

## Factory pattern: original ARM execution

`tools/verify_factory_property_lifecycle.py` executes the pinned HmiMain3D in
Unicorn with explicit framework, timer, observer-storage and transport fixtures.
Twenty-eight grouped cases passed, including the actual timer callback and sport
getters. This is original decision logic, **not a full head-unit boot or live
provider**. HMI SHA-256:
`fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935`.

| Native evidence | Established behavior |
| --- | --- |
| Sport initialization`0xF50ACC` | Registers scale and percentage observers at Vehicle+`0x3764`/+`0x37F0`, plus another property at+`0x5108`. A separate timer receives parameters 200/0; this does not prove 5 Hz data/display refresh. |
| First observer`0x2192434` | Invokes property activation. A second observer does not request another subscription. An already-valid cached value is delivered immediately to the new consumer. |
| Activation`0x21927DC` | Requires owner/provider state 2 at+`0x58`; requests notification control 1 for the observed function and caller address. Shared slots verified in EngineSpeed2, VehicleDynamicEngine and VehicleDynamicEngineScaling vtables. |
| Builder`0x2180F44` | Calls Set-header, control-byte, client-address, function-list and send boundaries. Serialization/framework calls are fixtures; this is not a captured accepted wire transaction. |
| Status handlers`0x24625D4`, `0x2463518`, `0x24839A0`, `0x24828E0` | Decode RPM, values, scales and units; invalidate before parsing, validate on success, then notify two observer lists. |
| Sport getters`0xF51128`/`0xF51184`, validity`0x2191910` | Read cached bytes and validity; recognized percentages 0–100, unavailable 255. No per-read network Get or age calculation in these getters. |
| Validity setter`0x21929C8` | Invalid observed property under a ready owner arms/updates recovery. Successful validation cancels its timer. No-observer/not-ready cases do not arm it. |
| Timer`0x2192010` → virtual renewal`0x2192B7C` | Checks observers, readiness and invalidity before renewing notification. Raw timer arguments are recorded; real-time units are not established. |

The separate sport timer callback`0xF50814` invokes control logic at`0xF507BC`.
Native execution writes 0x16 for active/timer and 0x17 for inactive to another
proxy's+`0x470` property, then reaches its send boundary`0x24D18A0`. A missing
control proxy does nothing. This is a distinct control path, not a percentage
Get. Whether it enables sport-value publication is unresolved; merely registering
notifications may not reproduce the entire factory demand lifecycle. No such
control was sent to any service or vehicle.

The examined release virtual slot`0x2191A0C` is a **no-op**: this is renewal,
not a proven unsubscribe/resubscribe pair. Also,`0x21915C4`, previously commented
as an unavailable-property “request” helper in a test, is on an error-report
path. That comment is corrected; it was not evidence of a getter-triggered Get.

The provider field and DSI communication-state attribute are different boundaries.
Their numeric readiness values must not be treated as a traced one-to-one mapping.

## Comparison with our current source

Baseline:`126935dd1c75e755bab3139567d464f91f2bb49d`.
`tests/test_factory_telemetry_patterns.cpp` uses the actual feed with 10 ms FAST
cadence and a recording DSI fixture, without sockets.

| Concern | Current behavior and executed evidence | Implication |
| --- | --- | --- |
| Lost RPM reply | One pending RPM Get persisted while 5 sport replies continued in450 ms | Property-specific silence can stop our RPM request loop; it does not prove the whole service is dead. |
| Optional demand | Combined startup opts into sport polling regardless of chosen numeric fields; 5 percentage Gets plus unit/scale Gets in450 ms | There is no selected-field demand input to Feed; unnecessary optional traffic remains possible. |
| Optional outstanding work | Suppressing every sport reply still produced 5 percentage Gets in450 ms | No per-sport-property pending gate. This proves repeated unanswered requests, not an unbounded real-server queue. |
| Send coupling | Nominal650 ms sport-send delay produced662 ms between RPM Gets and660 ms cached age; RPM had no pending reply | The shared sender/thread can cause stale RPM even when its own request/reply path works. |
| Communication health | Feed never subscribed to`kAttrCommState`; explicitly delivering “not OK” still allowed 7 Gets in 60 ms and valid samples | Existing vendor MOST client observes this health attribute. Our reduced feed omits that lifecycle signal. Its exact recovery semantics still require qualification. |
| Freshness | Identical Status payloads advance local receipt timestamps | A correct receipt clock is not an ECU acquisition clock. Keep 300 ms application freshness/shift suppression. |
| Metadata | Units/scales are polled every 1 s and expire after 5 s; values expire after 300 ms | Application policies, not recovered factory timeouts. Missing metadata can blank HP/TQ without implying an RPM failure. |

Existing fast-feed regression controls pass: wrong source, invalid reply, pending
ownership, detach, wake/timeout and unsolicited Status. There is no request nonce:
a matching unsolicited Status can release pending. One pending flag does not
prove one outstanding physical request under every delivery pattern.

The factory's validity bit alone is not an appropriate shift-light freshness
policy. Neither repeated equal values nor a new notification proves a new engine
measurement. Preserve source provenance, strict lengths and unavailable states.

## Native send behavior rules out a simplistic timeout fix

Our wrapper calls`CDSIOStream::send(-1)`. Twelve native cases used outer arguments
−1,0,25 and100 in each retained-library route:

- IPC always called`dsi_ipc_writev` with fourth argument`0xFFFFFFFF`.
- TCP called its iovec sender without forwarding that outer integer as a deadline.
- The channel branch forwarded the integer to its lower send boundary.

Changing the outer integer alone therefore does not supply a deadline across
all routes. This does not prove infinite blocking, the incident's route, timeout
units or every OEM caller's behavior. Low-level writers were modeled successes.
Library SHA-256:
`adec5e17c4f4f4826de2eeee2aa2f3c5bf27de7e8edc3e107b79fa2ca6a88c10`.

Another thread behind the same blocking send mutex would not isolate RPM.
Forcibly cancelling a native send is not a demonstrated safe ownership reset.

## Retained vehicle evidence, reverified

The existing source-age audit again verified original log SHA-256
`4d198d1b5724146896c2fe3fede7f24d81bbcedf8d81f739a84085acdb630b9a`:
1,196 receipts and 12 own Gets. More than1 s after its final own Get, 1,065 receipts
remain, with median 101 ms, p95 102 ms and maximum142 ms gaps.

This supports investigating notification-driven acquisition. It does not prove
source sampling rate, exclusive subscriptions or fresh data on every callback;
other clients' requests and the ECU clock are absent. The prior Jacinto mapping
remains package-version-matched, not live-hash-matched; its named update callback
is not a proven producer.

Previously implemented receipt-time, cached-provenance and fallback fixes remain
valid. So do bounded clean RPM recovery and the prepared diagnostic correction.
A lost diagnostic reply must retain ownership until a matching final reply drains
it or clean process recovery completes. Property-notification renewal is not
evidence of a diagnostic cancellation protocol.

## Reconciliation priorities

1. **Make optional sport work demand-driven and bounded.** Propagate view/field
   demand, stop unnecessary Gets and bound unanswered optional work. This reduces
   traffic but cannot preempt an already-blocked native send.
2. **Qualify notification-first acquisition.** Apply the recovered observer/cache/
   invalid-property lifecycle to RPM and sport, with provider-generation and
   communication-health tracking. Preserve receipt timestamps, stale shift
   suppression and validation. Do not copy raw timer constants or claim that
   a 100 ms notification stream has equivalent shift latency to faster fresh data.
3. **Establish actual send isolation.** Identify the native route used, qualify
   its deadline/queue behavior, and prevent optional native/diagnostic sends from
   blocking RPM progress. A separate owner/process remains conditional on proven
   native lifecycle, late-reply attribution and clean shutdown; do not create
   competing diagnostic owners as a shortcut.
4. **Qualify native alternatives individually.** CarSpeed2, OilTemperature,
   EngineTemperature and Battery2 are existing candidates, not accepted replacements.
   Boost/manual gear do not gain equivalent factory properties merely because
   horsepower/torque have them.

The highest-value next integration test is an offline notification-first feed
fixture covering bursts, unchanged values, silence, malformed values, provider
loss/return, late Status and a blocked optional sender. Distinguish change-only
publication from a periodic freshness witness; don't fabricate freshness when a
number is unchanged. Compare the actual worker's maximum RPM
age, unnecessary Get count, owned requests and clean recovery against this
baseline. Native notification acceptance/routing and usable cadence are still
required before deployment. Receiver emulation does not include the complete HU
MOST provider and cannot by itself close that boundary.

This work concerns our application and normal data-service usage. It establishes
no requirement to flash head-unit/receiver firmware and no target-qualified fix.

## Reproduction and evidence

Use the retained Python environment with Unicorn, pyelftools and Capstone, plus
a host C++ compiler, from this checkout:

```text
python tools/run_factory_telemetry_patterns.py --private-lab PRIVATE_PROJECT_ARCHIVE --output NEW_PRIVATE_OUTPUT_DIRECTORY
```

The runner refuses existing output, pins native inputs, executes 11 steps, retains
commands/stdout/stderr, checks original inputs unchanged, and writes/readbacks
a 33-file SHA-256 manifest. Final run: Python 3.13.9, Apple clang 21. Exact versions
and source hashes are in its private execution receipt. Keep firmware, raw logs,
disassembly and host binaries outside Git.

| Executed check | Result / scope |
| --- | --- |
| Native property lifecycle/getters/control | 28 grouped cases; framework/timer/observer/send boundaries modeled |
| Native wire decoding | 3,618 cases, including seven added RPM boundary cases |
| Reused native sport values | 1,024 percentage, 16 scale, 512 unit-label cases |
| Native DSI argument routing | 12 cases; no OS send executed |
| Reused source-age audit | 527 native decoder cases; original log hash/statistics reproduced |
| Actual production-feed characterization |Six cases at modeled DSI boundary |
| Existing fast-RPM regression |Pending/reply/error/detach/wake/timeout controls passed |
| Receiver speed-limit state input |Six nine-byte cases plus one float case; explicitly not road-speed producer proof |

No memory crash was reproduced. The demonstrated failure is loss of timely RPM
progress and eligibility. Earlier whole-worker recovery evidence explains how
that can withdraw custom graphics. OEM reliability, physical refresh rate and
the pickup incident's root cause remain unproven.

[Sanitized evidence](evidence/factory-telemetry-patterns-20261211.json) ·
[Source-age boundaries](HUD-RPM-SOURCE-AGE-2026-12-08.md) ·
[RPM recovery](RPM-RECOVERY-2026-12-10.md) ·
[Prepared diagnostic correction](DIAGNOSTIC-RECOVERY-2026-12-10.md)
