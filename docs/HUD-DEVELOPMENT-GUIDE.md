# HUD development guide: capabilities, limits and evidence

Current **public 2.2.0 = installed internal 2.4.6-rpm-display**. Start with [current status](../APP-STATUS.md), [agent rules](../AGENTS.md), [architecture](APP-ARCHITECTURE.md) and [release notes](RELEASE-2.2.md). Dated reports retain their original scope; their pending steps are not necessarily current instructions.


Next prepared: **2.3.0-candidate / 2.4.7-horizontal**, adding Horizontal bar + gear as view 9 on the latest installed stability baseline. [Integration, tests and rollback](HORIZONTAL-BAR-RELEASE-2026-12-11.md); [install handoff](NEXT-HORIZONTAL-UPGRADE-2026-12-11.md). This candidate is offline-qualified and not installed. The existing released capabilities below remain the 2.2.0 baseline.

## Release and source map

The [v2.2.0 tag](https://github.com/bryanmishkin/supra-native-hud/tree/v2.2.0) records the release snapshot. The compiled pair comes from `e04b746409422de748e760219607b7271c5044c9`, the organized menu from `95d0267a17299fc936ae07e3e0569d4c76bd9d0a`, and unchanged support retains the previous release's provenance. Publication does not rebuild binaries or rename internal paths/plugins. `v2-ux` holds active engineering; `main` carries current documentation over historical source. V4 and factory-feed research remain separate.

Reference target: 2026 GR Supra 3.0 Premium 6MT, NBTevo_T24081I / QNX 6.5 ARM32 LE. Compilation, native fixtures, emulator output, installed-file verification and physical acceptance are different evidence levels. Public 2.1.1 remains historical; faulty 2.1.0/2.0.x compiled releases remain withdrawn. Preserve all source history and exact private rollback.

## What we can do now

| Capability | Demonstrated scope |
| --- | --- |
| Custom factory-HUD graphics | Established 230 × 36 area from a head-unit application, with unchanged receiver firmware |
| Eight views | Wave/Converge/Orbit, Ramp, square-only shift cue, cue + Ramp with gear, speed only and speed alert |
| Native menus | My Vehicle entry, organized four-entry root, actual knob/back/focus callbacks and persistent settings; native and physical evidence recorded separately |
| Metric selection | Five shared fields in the three full dashboards, ten readings; fixed gear in Ramp views; hidden field choices preserved |
| Manual gear while parked | Verified N/R/1–6 on the reference manual car, without ratio inference or movement |
| Cable-free diagnostic route | Earlier reference-car cold-start confirmation for boost/gear; route retained in 2.2, not a fresh long-drive claim |
| Factory handoff | Navigation/radio priority, acknowledged withdrawal and controlled return; not proof covering every factory alert |
| Faster response | 10 ms minimum RPM request spacing, callback wakeups, first-on flash; latest offline 44-crossing maximum 20.501 ms, not optical latency |
| Bounded recovery | Fresh-cache acceptance; clean process recovery for qualified telemetry failures; narrowly matched late display-read recovery |
| Permanent upgrade | Exact-baseline transactions preserve settings and permanent enable; latest pair-only upgrade and normal restart verified |
| Better failure evidence | Detailed phase/byte-progress records and separate bounded persistent critical/session journals |

Evidence: [current installed acceptance](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-INSTALLED-2026-12-11.md), [recovery tests](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-RECOVERY-2026-12-11.md), [menu/gear integration](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/MENU-ORGANIZATION-2026-12-10.md), [minimal integration](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/MINIMAL-MODES-INTEGRATION-2026-12-10.md), [factory-route correction](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/FACTORY-METRICS-FIX-2026-12-09.md).

## What remains unproven

- Elimination of every freeze, dropout and diagnostic outage. The installed check saw worker 2 healthy; one restart is not road endurance.
- Physical ECU-to-windshield latency or a no-spikes guarantee. Receipt/ACK timing omits upstream acquisition and scanout.
- Native send isolation. Optional work can block a shared sender even with different polling schedules. Factory notification-first acquisition is research, not released behavior.
- Recovery after a permanently missing/malformed display reply or uncertain drawing write. Ownership remains unproven, so quarantine is retained.
- Equivalent availability, mapping and units for every metric on another vehicle. Factory HP/TQ are not calibrated wheel measurements. No ethanol controller is installed/integrated.
- A deployable stock full-area 408 × 132 interface or supported physical loader. The working full-area adapter modifies an emulator application only.
- Qualified MOST startup capture. Existing midstream bytes do not establish startup framing/registry completeness. Do not deploy an unqualified startup draft.

## Telemetry, view and ownership contract

Read an eligible current RPM cache before expiring the previous receipt deadline, preserving the original timestamp. STOP/factory handoff has priority. Retain strict source, length, unavailable-state, future-time and stale-input checks. A matching unsolicited Status may release pending ownership; there is no request nonce that proves which Get produced it. A new receipt is not proof of a new engine measurement.

Boost, manual gear and selected extra diagnostics use one owned transaction path. A lost reply retains ownership until a matching final reply drains it or clean process shutdown establishes a new owner. Do not clear pending flags to manufacture recovery or add competing diagnostic clients. Cached pressure pairs retain their provenance; a fallback route must not retimestamp them.

The display drain applies only to a fully sent presence query for one of our owned resources during normal drawing: original 500 ms deadline plus a 250 ms same-stream window with exact header/sequence/status/body validation. It does not replay, reconnect or extend uncertain upload/selection/removal/cleanup writes. Only successful terminal cleanup permits supervised restart. The latest journal records the progress needed to distinguish partial/late/missing replies next time.

View numbers 1–8 and preference formats are stable. Preserve the four-entry root and page-focus guards. Style6 requests gear using the existing scheduler; style5 remains RPM-only. Full-dashboard field preferences survive minimal mode changes. Brightness applies only to the four minimal modes; cue/speed/alert scopes are narrower. Tach/warning colors are shared across tach views. The tach scale remains 7,000 RPM independent of shift threshold. Speed alert is opt-in and uses validated MPH, explicit hysteresis and bounded color pulses. [Control map](SCREENSHOTS-2.2.md).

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

Use the retained licensed SDK workflow and exact recorded feature flags. For publication use `tools/package_public_v22.py`: it verifies the original 2.1.1 archive, exact installed pair/menu and retained source receipts, then copies only named application artifacts. It never walks the private installation kit. Do not rebuild to change a public version label.

The package's compiled pair/menu/source identities are independent of its release snapshot. Keep historical contracts immutable. The completed 2.4.5→2.4.6 correction is not a general 2.1.1 upgrade; combined upgrades need a compatible menu and rehearsed rollback. Normal upgrades retain permanent enable and finish with activation, not a consumed one-boot arm. [Upgrade guide](UPGRADE-2.2.md).

| Evidence level | Establishes | Does not establish |
| --- | --- | --- |
| Source/static audit | Inspected owners, inputs and dependencies | Live external reachability or target boot |
| Target build/import check | Exact binary and checked ABI/imports | Execution or installed behavior |
| Native fixture | Original instructions under disclosed modeled boundaries | Missing framework/provider lifecycle |
| Paired receiver emulator | Exact admission, pixels and cleanup for that configuration | Vehicle operation or stock behavior if modified |
| Native HMI emulator | Actual parser, callbacks and input behavior | Physical knob feel or whole-HU reboot unless separately observed |
| Vehicle acceptance | Exact files/state and owner's observed display at recorded times | Universal compatibility or long-term reliability |

Test relevant behavior: complete-frame correspondence, stale inputs, factory handoff, ownership/cleanup, settings persistence, recovery and first-on shift timing. Run paired emulators serially. Keep failed controls, original inputs and exact hashes. Do not repeat completed censuses without new evidence. Native receiver restoration and host supervisor restart are separately tested layers, not one full head-unit boot.

Preserve original packet directions, timestamps, gaps, truncation and a proven message boundary. Neither packet boundaries nor plausible headers establish framing. Current registry state cannot reconstruct transient startup history. Read all relevant existing evidence before another capture proposal.

Keep firmware, private profiles/configurations, SDK/license material, runtime libraries, raw logs and credentials out of public Git/releases. Save sanitized implementation/reports, verify pushed commits, and verify private backup by downloaded readback. Preserve unrelated V4/unpublished work. [Documentation index](INDEX.md) · [Prior chronological guide](https://github.com/bryanmishkin/supra-native-hud/blob/1a7707fa36b90d7a52a532339833eb4f9ad8e7ad/docs/HUD-DEVELOPMENT-GUIDE.md).
