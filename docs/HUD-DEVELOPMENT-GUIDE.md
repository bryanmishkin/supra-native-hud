# HUD development guide: capabilities, limits and evidence

This is the working guide for **Supra Performance HUD2.1.1 (internal2.4.1 + handoff-20261209)**. Start with [current status](../APP-STATUS.md), [agent rules](../AGENTS.md) and [installed correction](FACTORY-METRICS-INSTALLED-2026-12-09.md). The owner confirmed a cold start without ENET. Road endurance and per-extra-field moving validation remain pending. Earlier dated reports retain their original scopes.

The 9 December road failure was a persistent factory-message coverage fault after clean worker withdrawal. The [two-file handoff correction is now installed](HANDOFF-REPAIR-INSTALLED-2026-12-09.md), with native fixture qualification and owner-confirmed return after restart. Post-restart machine health and road endurance remain unverified. Use the new reference-car hash contract before any future upgrade. The [10 December Ramp replacement kit](RAMP-HANDOFF-UPGRADE-2026-12-10.md) preserves that repair in both directions; the historical Ramp kit assumes the old supervisor/hook and must not be used against this car.

## Release and repository map

The current release is [v2.1.1](https://github.com/bryanmishkin/supra-native-hud/tree/v2.1.1), the exact installed factory-route worker, repaired handoff supervisor/hook and production2.1 menu. Prior2.1.0 compiled assets are withdrawn. The2.0.x compiled downloads are withdrawn; their source tags and private rollback are retained. The original recovery reference is the immutable [v2.0.0 tag](https://github.com/bryanmishkin/supra-native-hud/tree/v2.0.0), commit `deb80ea14cb2e783361517609a96affc64ac91e1`. Active HUD engineering is on `v2-ux`; the default branch hosts the current landing documentation without merging unrelated research. V4 is on `v4-live-navigation`. Inspect newer commits and unpublished work before acting.

The reference target is a 2026 GR Supra 3.0 Premium 6MT, NBTevo_T24081I / QNX 6.5 ARM32 little-endian. Target matching, compilation, emulator behavior and vehicle acceptance are separate. Preserve internal filenames and plugin identity; public versioning does not change accepted runtime bytes.

## What we can do now

| Capability | Demonstrated scope | Evidence |
| --- | --- | --- |
| Custom dashboard on an unchanged receiver | 230×36 performance row; native head-unit app, no attached computer required during operation |[Permanent installation](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-PERMANENT-2026-12-08.md) |
| Three layouts and 13 base colors | Wave/Converge/Orbit, complete-frame correspondence in the paired receiver; native style/color controls |[V2.3 layout report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-LAYOUTS-2026-12-08.md) |
| Native head-unit menus controlling HUD | Media/Radio entry, dashboard/light toggles, flash/steady, RPM slider; native HMI input and persistence, separate car acceptance |[Combined menu/HUD test](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-MENU-HUD-COMBINED-2026-12-07.md), [installed menus](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-INSTALLED-2026-12-07.md) |
| Manual gear while parked | DME 5940 matches N/R/1–6; no movement or ratio inference required on the reference car |[Original source mapping](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-1-MANUAL-GEAR-VERIFIED-2026-12-07.md) |
| Factory navigation/radio priority and return | Existing lease/ACK, cooperative cleanup and supervisor recovery; observed car handoffs |[Installed acceptance](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-INSTALLED-2026-12-07.md) |
| Responsive shift and bounded data recovery | 10 ms minimum RPM request spacing, independent flash wakes, release hysteresis, shared factory diagnostic owner and bounded retries |[Installed timing and limits](FACTORY-METRICS-INSTALLED-2026-12-09.md), [factory-route correction](FACTORY-METRICS-FIX-2026-12-09.md) |
| Permanent upgrades | Preserved permanent enable under transaction inhibition; exact menu/HUD rollback; final reference restart verified |[Upgrade correction](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/PERSISTENT-UPGRADES-2026-12-08.md) |
| Continuous externally supplied 408×132 pixels | **Modified emulator receiver application only**; source-correlated dashboard frames without per-frame debugger calls or focus/STOP cycling |[External dashboard](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/HUD-EXTERNAL-DASHBOARD-2026-12-04.md) |

The next **offline candidate** also integrates four optional minimal modes under **My Vehicle → Performance HUD** in the next package: standalone shift square, square + smoothed Ramp, speed digits and opt-in bounded speed-alert color pulses. Full-layout metric choices remain stored. Brightness/color/threshold/cadence controls and application-restart persistence have native-menu/receiver evidence; the prepared matched stabilization upgrade is not installed. Read [menu relocation](MY-VEHICLE-MENU-2026-12-10.md), [minimal integration](MINIMAL-MODES-INTEGRATION-2026-12-10.md) and [current next-session plan](NEXT-MINIMAL-UPGRADE.md). The footprint remains230×36; this does not advance full-area V3 activation.

## What is not established

| Question | Supported conclusion and boundary |
| --- | --- |
| Can the released app occupy the full 408×132 HUD area? |No stock external full-area Supra route has been demonstrated. The successful adapter changes the emulated receiver; it is not part of 2.1.0. |
| Does decoded custom artwork imply a drawable named resource? |No. Native decoding, named-provider admission, consumer binding, GPU resource ownership and invalidation are separate steps. |
| Is retained type 11 bitmap code an admitted Supra feature? |No general inference is valid. The bounded actual caller/owner audit closes the investigated Supra 008 conversion route: Guidance rejects type 11, its matching getter is an error placeholder, and List excludes 11. [Owner closure](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-CONVERTER-OWNER-CLOSURE-2026-12-03.md). |
| Does working BMW Mid graphics transfer to Supra? |No. Mid type 11/tag 12 is a positive control; Supra admission differs. [OABR comparison](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-OABR-EXTERNAL-BITMAP-2026-12-03.md), [destination evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-SUPRA-DESTINATION-PRODUCER-2026-12-03.md). |
| Can a stock RAM loader activate the adapter today? |No supported complete loading/integration procedure has been demonstrated. Actual agent reachability is not application load/start. The normally linked rtserv2 client stopped at license checkout with zero target traffic. [Native activation](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-NONFLASH-ACTIVATION-2026-12-04.md), [client boundary](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-RTSERV2-LINKAGE-2026-12-04.md). |
| Does MOST/Jacinto sender execution find a HUD provider? |No. Historical connection and native fixture behavior do not establish an actual drawing registration or receiver consumer. Retained recordings lack the required complete original startup exchange. [RX evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-MOST-RX-2026-12-03.md). |
| Is the early MOST capture kit qualified? |No. Native starter load/exit failure cases invalidate the earlier bounded-startup assumption. Do not deploy that draft. A midstream 35-packet capture is not startup framing/registry coverage. [Qualification failure](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-MOST-STARTUP-QUALIFICATION-2026-12-07.md). |
| Is a fresh registry query ready? |The separate native query investigation remains partial; an already decoded synthetic Status is not a sent Get or a correlated fresh reply. [Query boundary](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-REGISTRY-QUERY-2026-12-03.md). |
| Does cluster video imply HUD video? |No. V4 traced the actual stock video consumer to a cluster scene and measured HUD redraws that did not sample it. Shared GPU infrastructure is insufficient. [Pinned V4 routing report](https://github.com/bryanmishkin/supra-native-hud/blob/81aef46/docs/V4-CLUSTER-HUD-SURFACE-ROUTING.md). |
| Have all vehicle alerts and long drives been qualified? |No. Navigation/radio tests and a finite modified-emulator refuel-warning test are not every-warning coverage. Host endurance is not road endurance. |
| Are all boost faults fixed and every trip retained? |No. Measured short-outage behavior improved; the sustained physical fault is not conclusively eliminated. Bounded logs may rotate or lose buffered events. [Operations](OPERATIONS.md). |

These bounded negatives do not prove mathematical impossibility. Firmware modification is neither an automatic solution nor an authorized deployment strategy.

## Telemetry and display contract

The current offline stabilization candidate and recovery limits are in [RPM recovery](RPM-RECOVERY-2026-12-10.md). Distinguish factory-cache expiry from display-frame age failure. Never clear an unanswered RPM request on a timer or retimestamp old pixels. A clean process restart is now qualified with a250ms first warm-feed-stale cooldown; unknown cleanup/factory ownership still blocks it. The private matched worker/supervisor package includes critical journals and earlier diagnostic fixes; installed/public2.1.1 is unchanged. [Next session](NEXT-STABILITY-UPGRADE.md).

**Current correction:** boost, gear and selected extra diagnostics now use the factory MOST route. The installed worker has actual factory replies and an owner-confirmed cable-free cold start. The old ENET-dependent failures described below are retained history. See the [current installation](FACTORY-METRICS-INSTALLED-2026-12-09.md).

V1 replaced diagnostic RPM with EngineSpeed2; the inherited internal TCP address alone did not solve boost/gear availability. The earlier9December cold-start failure belongs to the superseded candidate. The [factory probe](FACTORY-METRICS-CAR-2026-12-09.md) subsequently obtained actual Supra replies for pressure, gear and all five added diagnostics; the corrected worker was installed and the owner later confirmed cold start without ENET. The final installation preserved default field selections, so that cold-start report does not independently verify every extra field. Longer road operation remains pending.

Reuse the [architecture](APP-ARCHITECTURE.md), existing factory feeds and single asynchronous diagnostic owner. Public2.1.0 retains the [faster RPM path](HUD-RPM-TIMING-2026-12-08.md) first delivered in2.0.1: response pacing, callback wakes and10 ms minimum request spacing. Sport/units polling and slower selected diagnostics retain their own schedules. EngineSpeed2 timestamps are local receipt times, not ECU acquisition times. Separate acquisition, source age, serialization, receiver rendering and physical scanout when reporting latency, particularly shift-light accuracy.

The [8 December vehicle comparison](HUD-RPM-CAR-2026-12-08.md) subsequently measured the 10 ms candidate: consumed receipt-gap p95 15 ms and receipt-to-selection-ACK p95/max 17/27 ms. The [worker-only patch](NEXT-V2-RPM-UPGRADE.md) adopts that setting and fixes single-clock ACK logging. The authorized reference-car upgrade has now completed: [2.0.1 installation](V2-0-1-INSTALLED-2026-12-08.md). Its idle receipt-gap p95/max were 14/26 ms; receipt-to-ACK p95/max were 15/26 ms across 550 selections. Public 2.0 release assets retain their original cadence. Never equate the faster receipt cadence with established ECU source age or physical scanout.

The verified DME 5940 payload mapping is `0c → N`, `c0 → R`, `81/82/84/88/90/a0 → 1/2/3/4/5/6`. This mapping belongs to the pinned reference identity. Transitional/invalid/stale replies must remain unavailable; do not reinterpret the old automatic-style Vehicle228 signal as a forward gear. The cluster's stationary gear display was confirmed by original readings and the owner.

Pressure requires a complete valid pair with original timestamps; retaining a pair across a missed cycle does not extend its freshness. Gear and pressure share the existing owner so a second client does not compete with production polling. RPM freshness also governs the shift light. Invalid settings retain the last accepted preference; default behavior is explicit.

The earlier [shared diagnostic recovery correction](DIAGNOSTIC-RECOVERY-2026-12-08.md) addressed retry scheduling on the old diagnostic connection. Its recorded `ECONNREFUSED` outages remain historical evidence, not a description of the newly installed factory route. Current2.1.0 recovery is documented in the [factory-route correction](FACTORY-METRICS-FIX-2026-12-09.md). Retain original timestamps and bounded freshness; short successful tests do not eliminate every intermittent fault.

HP/TQ are supplied by the factory sport feed, not measured wheel output. No ethanol controller is installed or integrated. Do not market speculative inputs as released features.

The [source-age and 25/50 ms qualification](HUD-RPM-SOURCE-AGE-2026-12-08.md) adds exact native-consumer evidence, original receipt-cadence analysis, missed/first-flash accounting, cached-source and delayed-graphics controls, and native receiver rendering/cleanup under the fast candidate. Passing responsive host timing does not qualify engine acquisition age or physical scanout. Matching unsolicited Status cannot be distinguished from GET replies by a nonexistent request token; response pacing is not a universal single-outstanding-RPC guarantee.

## Modified full-area adapter: exact remaining gap

The external-dashboard adapter retains uploaded encoded input, hands fresh generations to the native renderer, binds/replaces the inactive image resource, invalidates the scene, and releases owned input/graphics during withdrawal. It reuses existing native rendering/thread context and replacement machinery but supplies a new connection between upload ownership and the full-area consumer.

The full-size B00E experiment exceeds the advertised List bitmap dimensions and remains emulator research. It is not newly approved car protocol. B006 full-size acknowledgements did not independently establish a full-size Guidance consumer; do not substitute that claim.

[Lock-contention tests](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/HUD-DASHBOARD-CONTENTION-2026-12-04.md) retain removal/STOP until applied and correlate post-warning generation 50/frame 19 to all 408×132 displayed pixels. These establish the corrected adapter's tested lifecycle. They do not supply the absent physical activation mechanism.

A physical implementation still needs a supported receiver-matched way to load/start and integrate equivalent code into its resource/render lifecycle, with ownership, factory priority and recovery qualified on that target. No available stock interface is established as doing the adapter's complete job. A generic loader/client name, development-agent response or uploaded ELF is not that proof. Activation work remains paused; do not restart it as a side effect of another task.

## Avoid repeating closed investigations

Consult the [V3 path register](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-PATH-REGISTER.md) before proposing another run. The existing evidence covers rejected upload-order/selector permutations, retained-image mutation, bounded statechart/guard/timer/animation candidates, named-resource/VFS studies, exact converter owners and cross-firmware admission. Do not repeat these because a new symbol resembles an old one.

The communication-adapter audit was bounded to its actual table/owners, not a universal service census. Its remaining queue lead resolves to the existing check-control text facade, not an artwork provider. [Adapter coverage](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-RECEIVER-ADAPTERS-2026-12-03.md), [queue recipient](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V3-RECEIVER-QUEUE-2026-12-03.md).

A new actionable lead must name an ingress, registered handler/owner, admitted resource kind, concrete consumer/destination and unresolved condition. A retained function pointer without an instantiated owner is not enough. Reopen a closure only with new source/configuration/capture evidence that invalidates its premise. Use known working paths as controls; do not replace validation, synthesize a permissive owner or call a patched test “stock.”

## Build, test and preserve evidence

The [Ramp candidate](RAMP-LAYOUT-2026-12-09.md) appends style 4 for the next revision. It uses a dedicated gear value and effective gear-only acquisition without replacing the five saved metric slots. Its native-menu and receiver tests are distinct from installed 2.1.0 acceptance. The [prepared upgrade](NEXT-RAMP-UPGRADE.md) pins worker/menu and exact repaired 2.1 rollback, snapshots preferences before switching, preserves permanent enable and restores a compatible layout on rollback. Its immutable compiled-source provenance is separate from the later supervisor/hook repair; the package verifies both. The [replacement-kit rehearsal](RAMP-HANDOFF-UPGRADE-2026-12-10.md) passed 74 focused tests and 66 interrupted host-filesystem transactions. Physical candidate worker acceptance, restart and road stability remain pending; this kit is private and not a new public release.

Use the [retained licensed SDK build workflow](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/environment/README.md). Relevant 2.0 scripts are `environment/build-v23-upgrade.sh` and `environment/build-v23-native-settings.sh`. Do not replace installed binaries merely to refresh documentation, reset Docker to fix another job, or rebuild unrelated research. Keep original inputs read-only; use separate outputs and refuse accidental overwrite.

| Evidence level | What it proves | What it does not prove |
| --- | --- | --- |
| Source/static ownership analysis |Named code, callers, constructors and configured owners within inspected inputs |That a live external request reaches them |
| Target compile and ABI/import audit |A specific binary was built and has checked dependencies |Target execution or successful boot |
| Bounded native fixture |Actual native instructions ran under disclosed inputs/boundaries |Automatic delivery through omitted native lifecycle stages |
| Fully initialized paired emulator |Observed receiver admission, destination, pixels and cleanup for that exact input/configuration |Vehicle behavior; stock behavior if the image was modified |
| Native HMI emulator |Actual menu parsing/input/callback behavior |Physical knob feel or whole-head-unit reboot unless separately observed |
| Vehicle capture/acceptance |Exact files, original traffic, machine state and owner's visible result at recorded times |Universal compatibility or unmeasured long-term reliability |

Test the changed behavior: complete rectangle pixel correspondence, source-generation replacement, repeated unchanged input, stale/sender-loss behavior, factory handoff, ownership release and both complete displays after cleanup. Run paired emulators serially. Record failures, modifications, original input/source/binary hashes and exact run scope. A frame matching content already visible is not proof of a new update.

For capture work, retain original packets, direction/time, sequence gaps, truncation/drop counters and a proven application boundary. Do not infer boundaries from PSH, packet edges or plausible headers. Current registry state cannot reconstruct transient startup history. Native publication plus a separately invoked model callback must remain two claims.

For current release work, use `tools/package_public_v21.py` and the exact accepted artifacts. `tools/package_public_v2.py` belongs to the older release workflow. Keep public/internal version mapping explicit. Verify Git push and private recovery readback; never include firmware, profiles, SDK/licenses or raw vehicle records in public assets. [Documentation index](INDEX.md) links the maintained user guides; [history](DOCUMENTATION-HISTORY.md) preserves superseded entry points.

## Public2.1 metric development history

The [restored tach warning bands](TACH-WARNING-COLORS-2026-12-08.md) occupy the last six of24 logical segments, two per band, across all three layouts. Public2.1 exposes three independent 13-color choices in the existing native menu. These are distinct from base tach color and the shift-light enable/threshold/flash controls. Never scale the tach or move its warning bands with the shift threshold. The extended `display-profile-v21` reader accepts earlier canonical profiles with Amber/Orange/Red defaults and rejects partial extensions; settings and renderer tests cover that migration. The installed correction retains this production menu and its saved settings.

The [original selectable-metric candidate](PUBLIC-2.1-METRICS-2026-12-08.md) added ten readings across five fields,13 colors and diagnostics qualification controls. Internal flags are V24. The dedicated tach/shift RPM source is retained. Its per-frame timing snapshots distinguish receipt/request-start age from selection ACKs; physical end-to-end timing remains unmeasured. The versioned preference file preserves older rollback settings. The [combined native-menu/receiver qualification](PUBLIC-2.1-COMBINED-2026-12-08.md), later original factory replies, corrected worker checks and installation have distinct evidence records. Read the current installation report for the accepted build rather than treating the original candidate as current.
