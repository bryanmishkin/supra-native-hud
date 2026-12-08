# Configurable HUD metrics: architecture audit and proposed next feature

Read-only audit, 8 December 2026. Repository `bryanmishkin/supra-native-hud`, `v2-ux` pinned at `836c0a41bceab53ba9e55597db32dd5962dc2358`. This is the proposed next-feature specification; it is not an implemented runtime change. No code, vehicle, installed setting, firmware or release was changed.

## Current baseline, superseding old V2.1 notes

Public 2.0.0 is internal V2.3, immutable source tag `v2.0.0` at `deb80ea14cb2e783361517609a96affc64ac91e1`. Current APP-STATUS says the reference car is permanently enabled and restart-verified; vehicle access is disconnected. V2.3's dated layout report contains historical pre-install wording, so it must not override current APP-STATUS or the permanent-installation record.

Sources: [current status](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/APP-STATUS.md), [agent rules](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/AGENTS.md), [architecture](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/docs/APP-ARCHITECTURE.md).

## Proven implementation boundary

The app runs on the head unit and sends an existing stock 230×36 bitmap row to the receiver. Wave, Converge and Orbit are selectable; six tach colors and shift-light controls exist. Five numeric/text positions currently show RPM, boost PSI, factory HP, factory TQ and manual gear. This feature can reuse that stock drawing path. It does not depend on the unproven stock full-width 408×132 route or V3 activation, which is paused.

The existing factory lease, cleanup/acknowledgment, factory priority, resident supervision and rollback remain the appropriate foundation. Metric selection need not change these mechanisms.

Sources: [development guide](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/docs/HUD-DEVELOPMENT-GUIDE.md), [renderer](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/src/v23_bitmap.inc).

## Current data and scheduling contracts

| Responsibility | Actual current behavior | Consequence for configurable metrics |
| --- | --- | --- |
| Factory RPM | `src/factory_rpm.cpp` requests EngineSpeed2 approximately every 100 ms through DSI/MOST. | Keep acquisition for tach and shift even if the numeric RPM position is reassigned. |
| Factory sport values | Same factory client polls value percentages every 100 ms and unit/scale metadata every 1000 ms. | Reuse feed; do not add duplicate diagnostic HP/TQ reads. |
| Pressure and gear | `src/async_boost.inc` owns one `DiagnosticSession`; reads a complete pressure pair, publishes it before the potentially slower gear read, then reads manual gear. Loop minimum cycle is 100 ms. | Generalize this owner into a scheduled set of selected reads, with priorities and bounded work, rather than opening another production diagnostic client. |
| Pressure | Existing pressure pair has a shared 100 ms request budget; pair timestamps must remain original. | Derived boost declares both dependencies; changing slots never makes a stale pair fresh. |
| Freshness | `HudCore` requires fresh RPM (default 300 ms) to present the row. Boost checks each sample age and at most 100 ms pair skew. Factory HP/TQ and gear renderer checks 300 ms source age. | Store source timestamp per metric and preserve explicit unavailable state. Slower new channels need individually justified policies rather than copying 300 ms blindly. |
| Rendering | Source changes and independent 125 ms shift-flash wakes can trigger drawing. Identical uploads are suppressed, with a 500 ms refresh path. | Don't equate GUI redraw rate with sensor update rate. Extra menu polling must not multiply on flash wakes. |
| Preferences | `V22FramePreferences` checks at most every 100 ms of drawing. | New metric selection should join this bounded refresh path. |

Sources: [factory feed](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/src/factory_rpm.cpp), [async owner](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/src/async_boost.inc), [core](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/src/hud_core.cpp), [worker](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/tools/supra_standalone.cpp).

## Recommended implementation design (proposal, not built)

1. **Metric catalog:** stable metric IDs, user label, compact HUD label, physical quantity, canonical/display units, formatting constraints, source protocol/address/identifier, decoder, expected cadence, age limit, dependencies and source evidence. Deduplicate the same physical metric offered through multiple sources, but do not merge different pressure/temperature sensor locations merely because their labels resemble each other.
2. **Separate evidence from implementation:** keep `vehicle_evidence` (live observed / support advertised / code definition only / rejected) distinct from `integration_state` (released / implemented but unvalidated / acquisition only / not implemented). A support bitmap alone does not make a selectable production metric.
3. **Runtime status:** each sample should retain timestamp and an explicit reason such as fresh, stale, unsupported, temporarily unavailable or invalid response. Unavailable must never become zero or silently reuse a newly timestamped old value.
4. **Five logical slots:** preserve defaults RPM/PSI/HP/TQ/gear, but map each slot to a catalog ID and selected unit. Offer explicit Off/blank and reset-to-defaults. Keep the tach and shift source as RPM even if none of the text slots displays RPM.
5. **Layout adapters:** transform a generic formatted metric into the five positions for each layout. Current Wave positions are regular columns; Converge/Orbit's central gear position is deliberately a large single character. Supporting arbitrary numbers there requires a tested font/precision fit rule and revised label placement. There is no basis to promise all existing layouts can accept every long value unchanged.
6. **Native settings:** add a Metrics page to the existing Performance HUD plugin, then a slot page, then a categorized metric selection. Reuse working native buttons/checkboxes and focus guards. The list should be built from metrics actually integrated and qualified for that vehicle. The research catalog may show untested entries with their status, but they should not masquerade as working choices.
7. **Preference format:** introduce a bounded, versioned configuration with stable IDs and explicit units; atomically replace the complete selected slot set so the renderer never reads a mixed generation. Existing `dashboard_style_preference.hpp` is limited to one digit (0..9) in a two-byte file. Reuse its ownership/regular-file checks and atomic replace pattern, not its numeric encoding. Reject unknown IDs and retain the last accepted configuration. Record failed saves visibly in the menu.
8. **Read only what is needed:** compute the union of chosen metrics' dependencies plus retained tach/shift requirements. Read fast signals at the qualified fast cadence and slower temperatures/voltage at an independently validated lower cadence. Share one decoded sample among duplicate slots, apply bounded retry/backoff, and prevent slow/failed channels from starving RPM, shift or cleanup.

## Concrete source touch points

| Target | Planned change |
| --- | --- |
| New metric catalog/snapshot module | Central IDs, metadata, evidence eligibility and per-metric values; avoid hardcoded DID/label pairs throughout UI. |
| `src/async_boost.inc`, `src/pressure_reader.inc`, `src/diagnostic_session.inc` | Reuse current owner/session to schedule selected diagnostic sources. Preserve pressure pair and verified gear semantics. |
| `src/factory_rpm.cpp`, sport decoder headers | Feed current factory data into generic snapshots; retain source/scale/unit validation. |
| `src/tach_bitmap.hpp`, `src/v23_bitmap.inc`, `src/tach_bitmap.cpp` | Replace hardcoded five-value structure/labels with typed slot input and layout-specific formatting. |
| `src/v22_frame_preferences.hpp`, new metric-preference header | Validated atomic config generation and bounded reload. |
| `tools/v2_native_settings.cpp`, `settings/SupraV23Settings/SupraV22Settings.xml`, text resources and package builder | Metrics pages and saved selection; preserve existing plugin identity and parent entry. |
| `tools/supra_standalone.cpp` | Bind snapshots, selected slots and renderer; preserve RPM/factory-ownership gate and cached unchanged frames. |
| Existing upgrade/package tools | Carry new preference migration/defaults and exact rollback with old released bytes retained. |

## Important unit issue already present

The production worker currently allows displayed HP only when the factory power unit enum is 2, and displayed TQ only when the factory torque unit enum is 2. `FactorySportReadings` preserves the factory-selected unit; it does not declare calibrated wheel horsepower. A future unit selector must establish enum semantics and exact conversions before offering kW/hp/PS or Nm/lb-ft interchange. Do not relabel the same raw value under a new unit or claim a dynamometer measurement.

Sources: [worker](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/tools/supra_standalone.cpp), [sport values](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/src/factory_sport_values.hpp), [sport readout](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/src/factory_sport_readings.hpp).

## Minimal next implementation boundary

Start by making the existing five released metrics swappable without adding any new ECU requests. That proves generic slots, labels/fit, persistence, units policy, duplicate dependency sharing and the unchanged factory handoff. Then add separately qualified additional channels from the inventory, beginning with ordinary values for which original Supra replies already exist. This sequencing is a recommendation, not a limitation on the user's requested final feature.

Meaningful verification: complete frame comparisons for all three layouts and accepted format bounds; native selection and persisted restart behavior; one selected channel becoming stale/invalid without poisoning others; dependency deduplication; timeout/backoff without starving existing priorities; malformed/partial config and failed atomic saves; cleanup/return under factory handoff. A source catalog or host test does not establish new-channel vehicle acceptance.

No vehicle connection is authorized by this read-only inventory task. Any future physical qualification should be a concrete bounded capture/install plan using the existing transaction process. The current user request can be fulfilled with the complete source/evidence inventory and an implementation-ready design while explicitly identifying what further physical evidence is still missing.
