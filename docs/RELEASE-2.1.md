# Supra Performance HUD 2.1.0

**2.1.0 fixes the ENET-dependent metric path and adds selectable data fields.** It packages the exact internal 2.4.1 worker installed on the reference Supra, with the production2.1 menu. The owner confirmed a cold start without ENET on 9 December 2026. Longer road testing is pending.

[Release and compiled downloads](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.0)

## Changes

- Boost, verified manual gear and added diagnostic readings use the factory MOST connection, with reply budgets matched to measured car responses. RPM retains its independent fast factory feed.
- Choose each of five numeric fields in **Media/Radio → Performance HUD → Data fields**: RPM, boost (PSI), horsepower, torque (lb-ft), gear, oil temperature (°F), coolant temperature (°F), system voltage (V), road speed (MPH), or atmospheric pressure (kPa).
- Thirteen base colors, plus independent color choices for the three tach warning bands.
- Tach fill uses the7,000 RPM maximum independently of the configurable shift-light threshold. Shift-light enable, steady/flash and RPM slider remain independent of field selection.
- Retained 10 ms minimum RPM request spacing, shared diagnostic ownership/recovery, bounded data freshness and multi-trip error logging.
- Permanent upgrades preserve settings and permanent startup. A direct 2.0.1→2.1.0 preparation path includes exact worker/menu rollback.

## Validation and limits

The installed corrected worker passed both QNX self-checks, exact file/menu/settings checks, permanent activation and one owner-operated normal restart. The owner confirmed visible boost and gear, then separately reported successful cold start without ENET. The saved post-restart factory journal contains 110 valid pressure pairs and 110 gear replies. A bounded render journal measured 13 ms median/25 ms maximum RPM receipt-to-selection-ACK across 107 selections; this is not engine-to-windshield latency.

All five added readings returned valid responses during the original car probe. Corrected-worker offline tests cover default, all-extra and mixed selections using measured response times. Those five fields were not individually selected during the final installation check. Cold-start success is owner-reported, without a simultaneous machine capture. Extended road reliability, moving-range validation and elimination of every dropout remain pending. [Installation evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/FACTORY-METRICS-INSTALLED-2026-12-09.md).

## Downloads and compatibility

- **Supra-HUD-2.1.0-Runtime.zip** — exact installed worker, seven unchanged application support components, five production menu files, instructions, provenance and member checksums. No binary rebuild for release.
- **Supra-HUD-2.1.0-Upgrade-Tools.zip** — offline preparation and exact transaction controllers. Private baseline, runtime audit, profile/configuration and rollback inputs are still required.
- **SHA256SUMS.txt** — SHA-256 identities for both archives.

Reference: 2026 GR Supra 3.0 Premium six-speed manual; NBTevo_T24081I / QNX 6.5 ARM32 LE. These are not universal installers. No firmware, target libraries, private profiles/configurations, captures, credentials or SDK utilities are bundled. Internal filenames and plugin identity stay unchanged.

[Install](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/INSTALL-2.1.md) · [Upgrade and rollback](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.0/docs/UPGRADE-2.1.md). Already running the exact internal 2.4.1 worker needs no reinstall.

**2.0.0 and 2.0.1 compiled downloads are withdrawn because their boost/gear path can remain unavailable without ENET.** They are not recommended installation targets. Private recovery copies and immutable source history are retained. This release does not provide V3's full 408×132 area or modify receiver firmware.

Preserve `THIRD_PARTY_NOTICES.md` and the upstream license files when redistributing. Original project files have no additional blanket license grant.
