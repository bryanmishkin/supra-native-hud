# Current HUD status — 11 December 2026

**Public 2.2.0 is the exact installed internal 2.4.6-rpm-display build.** No binary is rebuilt for publication, and no vehicle file or setting changes for the public version label. [Release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.2.0) · [Release notes](docs/RELEASE-2.2.md) · [Upgrade requirements](docs/UPGRADE-2.2.md).

## Installed and released identity

| Item | Current evidence |
| --- | --- |
| Supervisor | `6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b` |
| Worker | `ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a` |
| Organized My Vehicle menu library | `fecc51805e22c4e63b4977ca2439115ecec823371d546f0357f22ff8ab7d4d99` |
| Menu registration XML | `575e4ee8fb75f1f7a9ead6202399e1423b5532a86cf8c57694c938066b8636b3` |
| Preserved handoff hook | `e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676` |
| Compiled pair source | `e04b746409422de748e760219607b7271c5044c9` |
| Compiled organized menu source | `95d0267a17299fc936ae07e3e0569d4c76bd9d0a` |
| Activation/settings | Permanent enable and all eight preference files/absences preserved |
| Reference car | 2026 GR Supra 3.0 Premium 6MT, NBTevo_T24081I, QNX 6.5 ARM32 LE |
| Exact immediate rollback | Internal 2.4.5-recovery-menu; private original package retained |

The latest car session saved logs first: 173 planned reads, 133 present and 40 absent, 8,692,987 bytes, with originals and hashes retained. Native loader/worker/supervisor checks passed. The pair-only upgrade preserved menus, firmware, startup files, all eight settings and permanent enable. After one normal iDrive restart, machine RPM/heartbeat advanced and the owner confirmed the HUD updating with both factory displays normal. The final state recorded **worker 2 running without quarantine**, not uninterrupted worker 1. SSH is closed; further work is offline.

[Installation and exact evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-INSTALLED-2026-12-11.md). The retained 2.4.5→2.4.6 kit is the transaction/rollback record, not a command to rerun against the upgraded car. Historical kit contracts keep their original candidate labels.

## Included behavior

Eight views: Wave, Converge, Orbit, Ramp, Shift cue, Shift cue + Ramp with gear, Speed only and Speed alert. The custom footprint remains **230 × 36**. My Vehicle → Performance HUD has dashboard On/Off, View, Shift light and View settings. Settings pages state their actual scope; minimal brightness is not a global dashboard setting. Five selectable fields and ten metrics remain available in the three full dashboards. [Controls and screenshots](docs/SCREENSHOTS-2.2.md).

The installed correction checks a fresh RPM cache before expiring the prior sample's deadline. It retains original timestamps, freshness, STOP and factory-priority checks. A fully sent, owned read-only display query may drain its exact valid late reply on the same stream for an additional 250 ms after the original 500 ms deadline, then cleanly withdraw and restart the worker. Missing/malformed replies and ambiguous writes still cannot establish cleanup and retain quarantine. Diagnostic and RPM recovery retain pending ownership until a final reply or clean process shutdown.

[Correction and offline results](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-RECOVERY-2026-12-11.md): 11 cache, 14 transport, 6 worker-interleaving, 10 matched supervisor and 3 diagnostic cases passed; four native receiver runs restored both complete displays; 54 interrupted actual-package upgrade/rollback cases preserved 26 protected paths. The fast RPM feed remains at 10 ms minimum request spacing with callback wakeups and first-on flash. Across 44 offline crossings, maximum modeled source-to-host-selection delay was 20.501 ms with no missed crossing. This is not ECU acquisition age or optical windshield latency.

## Offline optional-sender candidate — not installed

[Optional-send isolation](docs/OPTIONAL-SEND-ISOLATION-2026-12-11.md) now keeps RPM alone on its native client and moves HP/TQ plus the single diagnostic owner into a separate helper. Selected-field demand and pending ownership are bounded. In host process/loopback tests, all four optional-send blocking controls withdrew the unisolated HUD; the isolated worker continued, with 53 pixel-correlated shift crossings, maximum 20.871 ms and no missed cue. The current fresh-cache/display recovery controls also passed. The QNX candidate compiled and passed static dependency/import checks.

The [native two-client follow-up](docs/NATIVE-OPTIONAL-CLIENTS-2026-12-11.md) now establishes coexistence in the actual retained service constructors, registry and decoded handlers. Twelve observed native reply copies passed the actual production callback filters. A separate exact 2.2 upgrade/rollback review kit passed 38 interrupted transactions and preserved 26 protected paths. Real native DSI startup/shared-service scheduling and QNX helper lifecycle remain unqualified; target execution is gated and helper respawn stays disabled. No release, car, settings, menus, permanent startup or completed installation kit changed. Public 2.2 retains the installed shared-sender behavior below.

## Requested simple-mode family

[Daily / Sport / Sport 2 / Track handoff](docs/SIMPLE-MODE-FAMILY-2026-12-11.md) records the owner’s new direction. Daily must offer Posted speed limit or Custom speed. Both current/next recognized-limit properties are present in the retained HMI inventory; live payload/units/validity and client availability remain unqualified. This is a design/source investigation, not part of the prepared isolation binary. The separately implemented horizontal-bar branch remains untouched.

## Remaining limits and next evidence

- Longer road reliability of this exact build is unproven. One restart does not close the reported dropout problem.
- A genuinely lost display reply or uncertain write still leaves a bounded recovery limit. Preserve the new phase/byte-progress evidence before resetting after another incident.
- Shared optional native sends can delay RPM progress. Factory notification/send-isolation research remains separate and is not merged into 2.2.
- Cable-free boost/gear operation was confirmed on the earlier factory-route worker; this release preserves that route. Each extra metric has valid original replies, but every extra field over extended driving is not qualified.
- Numeric freshness is receipt/request provenance, not a measured upstream ECU clock. Factory HP/TQ are sport-display values, not wheel measurements.

The pickup incident at 17:13:47 Chicago on 10 December was a display I/O deadline with RPM still fresh. The retained logs cannot establish whether that reply eventually arrived; the new late-reply fix does not prove the exact historical failure would have recovered. Six RPM-age exits and a prolonged diagnostic episode are separately analyzed in the [incident report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/PICKUP-INCIDENT-ANALYSIS-2026-12-11.md).

## History and preservation

Public 2.1.1 remains an archived prior release. Its owner-reported two completed drives do not transfer as endurance proof for 2.2. Faulty 2.1.0 and 2.0.x compiled downloads remain withdrawn; source tags and private rollback remain preserved.

`v2-ux` is active engineering; `main` carries current documentation without merging unrelated source. Preserve unpublished `tools/v22_settings_ux/`, separate factory-feed/V4 work, original inputs and private recovery. [Pre-publication status](https://github.com/bryanmishkin/supra-native-hud/blob/1a7707fa36b90d7a52a532339833eb4f9ad8e7ad/APP-STATUS.md) retains the full chronological narrative.

V3's externally fed 408 × 132 adapter works only in an explicitly modified emulator receiver application. No stock full-area physical activation or supported loader is established. MOST startup capture remains unqualified; a midstream capture cannot establish startup registrations. V4's cluster consumer is a separate surface. These investigations remain separate from this release. [Development guide](docs/HUD-DEVELOPMENT-GUIDE.md).
