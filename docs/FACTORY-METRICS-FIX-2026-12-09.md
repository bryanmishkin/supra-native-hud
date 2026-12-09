# Factory metric correction —9December2026

**A corrected worker-only upgrade is prepared offline. It is not installed.** The [original car check](FACTORY-METRICS-CAR-2026-12-09.md) returned all12 identity/support/metric replies. Replaying its actual request times reproduced an uncorrected worker that never produced valid boost. The corrected worker passes the same replay with continuously available selected fields after warm-up.

## Changes and explicit limits

- Prefer the now-observed factory diagnostic service as soon as the existing factory client is ready. Do not first require Ethernet connection failures. The existing diagnostic TCP path remains a fallback when that service is unavailable; no second production client or new request types are added.
- Give the factory pressure pair two individually bounded100ms reads, within200ms total. The old shared100ms budget rejected the measured63+60ms sequence. Each individual pressure/gear/value reply still has the original100ms validation ceiling. TCP retains its100ms pair budget.
- Give factory optional requests100ms instead of50ms; the five observed replies took54–66ms. TCP optional deadlines remain50ms. Native response ownership, lengths, identifiers, support masks and pending-response rules remain intact.
- Read only selected boost/gear/optional fields. A layout containing only the five new metrics no longer spends most of its acquisition cycle on hidden pressure/gear readings. RPM/tach/shift and factory sport feeds stay independent.
- Use explicit factory display-age limits of400ms for boost/gear and600ms for road speed. At the measured timings, mixed cycles take about240ms; an alternate speed turn can reach about550ms from its original request before replacement. Oil/coolant/voltage/barometer remain2000ms; normal TCP boost/gear remain300ms and speed500ms. RPM's300ms stale guard and10ms response pacing are unchanged. This is a disclosed diagnostic display policy change, not faster ECU acquisition. Original timestamps are never refreshed just to retain a value; pressure-pair skew remains limited to100ms.
- Take the presentation timestamp after asynchronous source snapshots. The first replay caught one frame where HP/TQ appeared1ms in the future because the render clock had been read first. That failed control and its original outputs are retained.

## Verification

The real host worker and loopback renderer pass captured-duration replays for defaults, all five additions and mixed boost/gear/oil/coolant/speed. Every selected metric stays valid after warm-up and matches the decoded expected value. Maximum simulated RPM receipt gaps were17/18/19ms respectively. These are host observations with a modeled MOST provider, not physical response-to-windshield latency. The all-extra case sends no pressure/gear queries.

Late-drained reply recovery, provider loss and STOP while waiting pass, including stale-value removal and owned-resource cleanup. Earlier controls cover absent provider, wrong ECU, invalid gear and over-budget replies. The actual factory callback/state code passes30 replies, deadline/late-drain and disconnect controls under address/undefined-behavior sanitizers. Source validation and full-pixel metric tests check the400/401ms gear and600/601ms speed boundaries, pressure skew, unchanged RPM expiry,150 slot/layout choices and13 colors. No selection or color menu files changed.

Four normal-TCP regressions also pass: default fields, all five additions, wrong replies and silent responses, each with verified cleanup.

The permanent-upgrade/rollback suite passes86 tests, including the new exact worker pin, preserved permanent enable/settings, cut-point rollback and mandatory unchanged-menu checks. Its tests model host command/filesystem failures; they do not certify physical power-loss behavior. The read-only companion exposes no menu installation/staging/rollback methods.

An initial replay with the200ms pair fix still exposed mixed-profile road-speed expiry at its old500ms limit. That failed run is retained separately from the final600ms policy. The original failed candidate, intermediate binaries and all build/test output remain private.

## Artifact and next action

Corrected worker SHA-256: `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`. Retained licensed QNX6.5 gcc4.4.2, ARMv7 little-endian ELF32, interpreter `/usr/lib/ldqnx.so.2`; dependency/import audit passes against retained target libraries. The final source hashes match the built artifact. Actual execution of this corrected binary on QNX is still pending; the earlier probe worker's successful target self-checks are not reused as that proof.

The exact kit uses the existing permanent transaction, preserves supervisor/menu/preferences/startup and carries the restored9December worker as rollback. [Next connection procedure](NEXT-FACTORY-METRICS-UPGRADE.md). Target self-checks precede the stop/swap, followed by one normal owner restart and brief health/data confirmation. No full installation, firmware operation, remount, settings migration or five-minute test is required.

The service is now observed on the Supra through the same factory application infrastructure used for other cable-free feeds. A subsequent start with ENET absent remains the physical acceptance of this corrected implementation. A lost, undrained transaction or provider disconnect still follows conservative attribution rules; this work does not bypass them or claim recovery from every possible service failure. No V3 activation or full-area receiver result is implied.

Machine-readable [evidence summary](evidence/factory-metrics-fix-20261209.json); raw car records, target binaries and exact rollback are private. Public release2.0.1, installed2.1 candidate and separate V4 remain unchanged.
