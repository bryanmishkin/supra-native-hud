# Supra Performance HUD 2.2.0

**11 December 2026 — the exact installed internal 2.4.6-rpm-display build, published without rebuilding its binaries.**

[Download 2.2.0](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.2.0) · [Install](INSTALL-2.2.md) · [Upgrade](UPGRADE-2.2.md) · [Screenshots and controls](SCREENSHOTS-2.2.md)

## New since 2.1.1

- **Eight layouts:** Wave, Converge, Orbit, Ramp, Shift cue, Shift cue + Ramp, Speed only and Speed alert. Shift cue + Ramp retains the verified manual gear indicator and a detached shift square.
- **My Vehicle → Performance HUD:** a cleaner four-entry root with separate view selection, shift-light controls and clearly scoped view settings.
- **Minimal-view controls:** brightness and cue/speed colors; optional MPH alert with its own threshold, hysteresis and bounded color-pulse cadence. Shift threshold remains RPM-based and separate.
- **RPM-cache correction:** read an eligible fresh sample before rejecting the previous receipt's deadline. Original timestamps and stale-data rejection remain intact.
- **Bounded telemetry recovery:** missing RPM and diagnostic replies can lead to clean worker recovery without abandoning pending ownership or inventing fresh data.
- **Qualified display-timeout recovery:** a valid, exactly matched late reply to an owned read-only display query can complete within an additional 250 ms window, followed by verified cleanup and a new worker. There is no replay of uncertain drawing writes.
- **Better fault evidence:** retained critical events now include display phase, request identity, byte progress and timestamps, alongside bounded multi-session telemetry logs.

## Preserved

Five selectable fields in Wave/Converge/Orbit, ten metric choices, 13 colors, configurable tach warning bands, adjustable shift RPM, steady/flash/off, the factory diagnostic route used for cable-free boost/gear, navigation/radio handoff, saved preferences and permanent activation. The tach's 7,000 RPM scale remains independent of the shift threshold.

Fast RPM still uses 10 ms minimum request spacing and callback wakeups. Four offline timing runs covered **44 threshold crossings**, **20.501 ms maximum** modeled source-to-host-selection delay, no missed crossings and no first-flash-off cases. This is not measured physical end-to-end latency.

## Verification and known limits

The exact worker/supervisor passed native head-unit checks and one normal restart on the reference car. All eight settings and permanent enable were preserved; post-restart RPM/heartbeat advanced and the owner confirmed normal displays. The final supervisor state recorded worker 2 running; this is not an uninterrupted-worker or road-endurance claim.

Offline qualification includes 11 cache cases, 14 production transport cases, 6 worker interleavings, 10 matched supervisor cases, 3 diagnostic regressions, four native receiver runs with exact full-display restoration, and 54 interrupted package upgrade/rollback cases. Native-menu switching and persistence have their own recorded tests.

**Longer road stability of this exact build remains pending.** A permanently missing/malformed display response or uncertain write still cannot establish cleanup and may leave the custom display inhibited. Optional shared native sends can still delay RPM progress; factory notification/send-isolation research is not included in this release. Receipt timestamps do not prove ECU acquisition age. Extra-metric availability and manual gear mapping are qualified on the reference configuration, not every Supra.

The custom area remains **230 × 36**. This release does not activate full 408 × 132 graphics or modify receiver firmware.

## Package and compatibility

`Supra-HUD-2.2.0-Runtime.zip` contains eight application components, five production menu files, install/upgrade notes, source provenance, notices and per-file checksums. Download `SHA256SUMS.txt` beside it and verify before extraction. It excludes factory firmware/configuration, the private drawing profile, runtime libraries, SDK/license material, raw recordings and credentials.

Reference target: 2026 Toyota GR Supra 3.0 Premium 6MT, NBTevo_T24081I, QNX 6.5 ARM32 little-endian. This runtime requires a baseline-matched private installation/rollback kit. The existing internal 2.4.6 installation already is 2.2.0 and needs no reinstall for publication. A public 2.1.1 installation requires a combined menu/runtime upgrade; the latest pair-only correction kit is specific to internal 2.4.5.

The source tag records the release snapshot. Compiled worker/supervisor source is `e04b746409422de748e760219607b7271c5044c9`; organized menu source is `95d0267a17299fc936ae07e3e0569d4c76bd9d0a`. Unchanged application support keeps its previous component provenance. Internal filenames/plugin identity stay unchanged.

[Installed acceptance](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-INSTALLED-2026-12-11.md) · [Recovery evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-RECOVERY-2026-12-11.md) · [Menu scope](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/MENU-ORGANIZATION-2026-12-10.md)
