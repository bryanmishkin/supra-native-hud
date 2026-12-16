# Current HUD status — 16 December 2026

[Verified observer M35 backup](docs/LIFECYCLE-OBSERVER-BACKUP-2026-12-16.md) includes the actual target kit, source, test evidence and downloaded hash-verified recovery index.

## Prepared separate lifecycle observation kit

[The actual QNX observer](docs/LIFECYCLE-OBSERVER-2026-12-16.md) is implemented,
built and statically audited. It subscribes only to the existing local lifecycle
information attribute. Six additional native callback cases and 14 real-process
host cases passed. With its separate subscription deliberately blocked, the
unchanged fast worker retained measured shift maximums of 18.629 ms steady and
12.225 ms flashing in the host fixture, with no missed crossings.

[Next-car plan](docs/NEXT-LIFECYCLE-OBSERVER-2026-12-16.md): logs first, read-only
identity/settings checks, temporary tool loader check, brief actual subscription
qualification, then a bounded disconnected observation. Target execution and
natural shutdown/wake are pending. No HUD files/settings/startup are changed; no
production sleep gate is enabled. Persistent evidence survives only as filesystem
durability permits. A full HU poweroff ends the observer and cannot be relabeled
as a captured wake on a later manual launch. Battery causation is unresolved.

## Offline lifecycle shutdown and wake qualification

[New native evidence and process tests](docs/FACTORY-LIFECYCLE-QUALIFICATION-2026-12-16.md)
establish the factory information attribute's subscription, state decoding,
caching, forwarding and consuming decisions. Separate native CDSI tests establish
compatible notification construction and IPC payload extraction at tested
boundaries. They do not execute a complete broker/client/server session.

All 13 final test-only shutdown/wake scenarios passed, including provider loss,
startup overlap, blocked optional send, missing diagnostic reply and uncertain
cleanup. The latter prevents restart. Fresh wake restores the actual host worker;
steady/flash shift maximums were 13.517/17.059 ms in the modeled source-to-pixel
fixture. Quiescence stops telemetry and heartbeat writes. QNX policy-only build
and static imports pass; target execution is not established.

Battery causation and actual HU sleep remain unresolved. Native names are not a
qualified ignition mapping; actual service attachment/detach and natural shutdown
transitions still need qualification. No production lifecycle subscriber or new
installation package is enabled. Installed 2.4.6-frame-stability and the earlier
prepared 2.4.6-recovery-records pair remain unchanged, as do the car, all settings,
permanent startup, firmware and separate worktrees.
[Verified M34 backup](docs/LIFECYCLE-BACKUP-2026-12-16.md) preserves the source,
own test binaries and successful/failed results; downloaded archive and index
hashes plus every archive member were verified.

## Offline crash analysis and prepared recovery correction

Read [new findings](docs/STABILITY-POWER-FINDINGS-2026-12-16.md) and
[candidate handoff](docs/NEXT-RECOVERY-RECORDS-2026-12-16.md). The retained dual
trial supervisor core corroborates an abort in stream construction during
worker reaping. The new pair removes that dependency from recovery and boost
logging, bounds complete result admission, and requests HP/TQ only when visible
fields need them. Final host recovery, settings/rollback and fast-shift checks
pass; QNX artifacts compile and pass static import checks. Target execution and
road endurance remain pending. The dual trial stays suspended.

The battery warning is **not resolved**. Lifecycle state names and native
subscription decisions are now qualified within the offline scope above, but
actual service delivery and natural vehicle shutdown are not. No guessed
zero-RPM sleep gate was added.
Installed 2.4.6-frame-stability, all settings/startup, firmware and other worktrees
remain unchanged. New internal 2.4.6-recovery-records is offline only.
[Verified private recovery](docs/RECOVERY-POWER-BACKUP-2026-12-16.md) includes
the source, own binaries, exact rollback and successful/failed evidence; all
downloaded archive members and the cumulative index match their hashes.

## Installed correction, offline investigation next

Internal **2.4.6-frame-stability** (prepared public **2.2.1-candidate**, unpublished)
is installed. Native checks, clean stop and one owner-confirmed normal restart
passed. Worker 1 was healthy afterward with advancing RPM/heartbeat, all eight
settings unchanged and permanent startup intact. Exact public 2.2 rollback is
retained. Supervisor, menu, firmware and startup configuration are unchanged.
Both owned connections are closed; the owner is back inside and requests offline
stability and battery-shutdown work. [Installation record](docs/FRAME-STABILITY-INSTALLED-2026-12-16.md).

Logs were saved first: 173 HUD records and 114 restart/persistence files, with
1,060 original stdout/stderr hashes verified. Watchdog and core files now provide
new evidence to analyze. The battery warning appeared on entry and disappeared
after engine start; its exact text and cause remain unknown. No road-endurance,
electrical-sleep or dual-reboot fix is claimed. Public 2.2.0 has not changed.

## Historical 15 December qualification and release record

The sections below preserve the pre-installation baseline. Current installed
worker identity is in the 16 December report above; do not rerun the old kit.

## Battery-warning investigation

The owner reports a new battery warning since 2.2 mentioning electronics not
stopping properly. Offline testing confirms that valid zero RPM does not stop
the released worker's telemetry requests; there is no qualified vehicle-sleep
gate. This behavior predates 2.2, whose recovery changes could alter activity
duration. Explicit stop cleaned up in all three host cases. Actual warning-time
power/sleep evidence is missing, so battery causation remains unproven.
[Source review, tests and evidence gap](docs/BATTERY-SHUTDOWN-REVIEW-2026-12-15.md).
Preserve the warning and surviving logs before the next restart. Installed 2.2
and the prepared display correction remain unchanged; that correction is not a
battery fix.

## Prepared worker-only stabilization upgrade

Installed public **2.2.0 / internal 2.4.6-rpm-display** was restored after the
failed dual-display trial; the owner confirmed a normal restart. It remains
unchanged. The two iDrive reboots remain unexplained and the trial is suspended.
[Incident/2.2 log analysis](docs/DUAL-CRASH-AND-22-STABILITY-2026-12-14.md).

The isolated `fix/22-frame-stability-20261214` branch contains **2.2.1-candidate /
2.4.6-frame-stability** directly on released 2.2. It corrects stale unsent frames
after delayed presence queries and duplicate removal after a validated late
absence confirmation, and adds slow-call evidence. Menus, supervisor, telemetry
cadence, startup and all eight settings are preserved.

Four original-receiver runs restore both full displays exactly; eight frame
interleavings and four supervisor recovery cases pass. Forty-four host shift
crossings had no misses, maximum 20.009 ms modeled delay. Thirty-eight interrupted
package transactions preserve 27 files; later changes to all eight settings survive
rollback. QNX static audit passes; staged target checks, one restart and road
endurance are still pending. These are not physical-latency or reboot-fix claims.

The next authorized car session is **logs and surviving crash records first**, then
the exact worker correction and one normal restart. No full reinstall, five-minute
trial or dual-display retry. [Qualification](docs/22-STABILITY-UPGRADE-2026-12-14.md)
· [Next-car handoff](docs/NEXT-22-STABILITY-UPGRADE-2026-12-14.md)
· [Exact candidate/rollback identities](docs/NEXT-DEPLOYMENT.json).

## Preserved installed release record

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
