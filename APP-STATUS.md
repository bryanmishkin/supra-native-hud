# Current HUD status — 8 December 2026

**Supra Performance HUD 2.0.1 is the current release (internal V2.3.1). The reference car runs this worker-only timing patch, permanently enabled and verified through one normal restart.** Settings are unchanged and access is disconnected. No further installation or car check is pending. [2.0.1 installation and timing evidence](docs/V2-0-1-INSTALLED-2026-12-08.md).

[Download 2.0.1](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.1) · [Release notes](docs/RELEASE-2.0.1.md) · [Install](docs/INSTALL-2.0.1.md) · [Upgrade](docs/UPGRADE-2.0.1.md)

## Installed and released

| Item | Current evidence |
| --- | --- |
| Reference | 2026 GR Supra 3.0 Premium, six-speed manual; NBTevo_T24081I, QNX 6.5 ARM32 little-endian |
| Release source | `v2.0.1`; exact installed worker, no packaging rebuild. Original `v2.0.0` → `deb80ea14cb2e783361517609a96affc64ac91e1` retained |
| Reference runtime | Installed 2.0.1/internal 2.3.1 worker; unchanged released supervisor and native menu. Published 2.0 assets remain exact internal V2.3 |
| Startup | Saved permanent enable and one normal owner-operated iDrive restart, followed by exact read-only identities and advancing RPM/heartbeat |
| Owner observation | Updating HUD with both displays normal after that restart |
| Recovery | Exact 2.0 worker rollback retained locally and in the installation stage; prior V2.2 HUD/menu and earlier baselines preserved privately |
| Vehicle changes now | None; session closed |

The [permanent-installation record](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-PERMANENT-2026-12-08.md) supersedes the earlier one-boot trial and missing-enable reports. The [upgrade process correction](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/PERSISTENT-UPGRADES-2026-12-08.md) preserves an existing permanent setting rather than removing it during a normal upgrade.

## Demonstrated behavior

- Three selectable 230×36 layouts, six tach colors, RPM/boost/HP/TQ and the verified reference manual gear source.
- Native Media/Radio settings for dashboard, shift-light enable, steady/flash, RPM slider, layout and color.
- Native-menu/paired-receiver tests exercise settings, restarts and complete-frame correspondence. [Layout report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-LAYOUTS-2026-12-08.md).
- Earlier vehicle sessions separately confirm gear N/R/1–6, menu controls, saved settings and navigation/radio handoff and return. [Installed menu/gear evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-INSTALLED-2026-12-07.md).
- Diagnostic connection reuse, bounded retry recovery, shift timing and logging failure controls pass offline tests. [Quality evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-2-QUALITY-2026-12-07.md).

These are distinct scopes. No five-minute vehicle endurance test was performed for the final correction. Extended road reliability and elimination of every boost dropout remain unproven. If another incident occurs, preserve surviving logs before restart; bounded retention does not guarantee complete records for every trip.

## Measured RPM improvement and installed 2.0.1

The [8 December car comparison](docs/HUD-RPM-CAR-2026-12-08.md) completed four temporary eight-second runs after saving logs. At 10 ms minimum request spacing, consumed RPM receipt-gap p95 improved from 101 to 15 ms; receipt-to-selection-ACK p95/max were 17/27 ms. All four cases cleaned up, with zero recorded intervals above 50 ms across 1,145 selected observations. A one-millisecond double-clock logging inconsistency was retained and explicitly bounded; visual first-flash onset was not observed. This does not measure ECU acquisition age or windshield scanout.

The owner authorized the [worker-only 2.0.1 patch](docs/NEXT-V2-RPM-UPGRADE.md). It selects 10 ms response pacing/callback wakeups and fixes single-clock ACK logging. The exact rebuilt worker passed both QNX self-checks, was installed using the normal permanent transaction, and was verified after one owner-operated restart. All six preferences, native menus, supervisor, profile and startup files were preserved; exact 2.0 rollback is retained. No one-boot trial or five-minute test was used.

The [installed-worker check](docs/V2-0-1-INSTALLED-2026-12-08.md) measured a 15.174-second idle journal window: receipt-gap p95/max 14/26 ms; receipt-to-selection-ACK p95/max 15/26 ms, with zero >50 ms intervals across 550 selections. Strict timestamp validation passed; one partial trailing line was excluded explicitly. ECU source age, physical scanout and shift-crossing behavior were not measured in this check. Vehicle access is closed and the owner is finished at the car. Public `v2.0.0` assets remain unchanged; 2.0.1 is packaged separately with runtime and offline upgrade tools. The original release remains available for rollback.

Earlier [host/source-age](docs/HUD-RPM-SOURCE-AGE-2026-12-08.md) and [timing fixtures](docs/HUD-RPM-TIMING-2026-12-08.md) remain scoped to their original evidence. Cached-source and delayed-graphics controls still show why engine-to-visible 25/50 ms remains unqualified.

The [latest retained-log hardening review](docs/RECENT-LOG-HARDENING-2026-12-08.md) found six pre-2.0.1 mismatched diagnostic replies after reconnection; all were rejected. The subsequent [shared diagnostic recovery correction](docs/DIAGNOSTIC-RECOVERY-2026-12-08.md) reproduces the cross-request failure with disclosed peers and coordinates pressure, gear and optional-reader retry timing. It also identifies QNX261 as connection refused in the prolonged original outages. Same-worker recovery in the originals rules out a universal permanent reader latch. Two offline target worker variants are built/audited; neither is installed. The gateway's actual prolonged unavailability and elimination of physical dropouts remain unresolved.

The owner subsequently reported boost and gear unavailable at departure while using installed 2.0.1. Fresh incident logs have not been collected; this is an open reliability incident, separate from the earlier successful installation/timing checks.

During the current trip the owner reported brief disappearance and return, with approximate owner-clock references **4:50,5:18 and5:19**. The earlier untimed report may overlap these events. Duration, target-clock correlation and whether factory speed disappeared are unconfirmed. Track this as a separate display-dropout symptom, without inferring that boost/gear recovered or that a worker restarted. [Current-trip incident and next log correlation](docs/CURRENT-TRIP-DROPOUT-2026-12-08.md). No new vehicle evidence or runtime change accompanies this report.

## Public 2.1 development (offline)

The next candidate adds per-position metric selection in the existing Media/Radio menu, 13 colors, selected-only service01 reads through the existing diagnostic owner, and correlated per-metric timing logs. The installed/released 2.0.1 remains unchanged. Previously read oil/coolant temperature, system voltage, speed and atmospheric pressure are available in the candidate; intake temperature, throttle, pedal D/E and calculated load remain diagnostic candidates. [Implementation, qualification and remaining gates](docs/PUBLIC-2.1-METRICS-2026-12-08.md). Internal build flags are V24; do not confuse this with historical internal V2.1. Native menu selection/reopen and seven host worker cases passed. Code is pushed and the private archive passed complete downloaded readback; the exact candidate upgrade kit is now prepared below.

The [tach-scale correction](docs/TACH-MAX-SCALE-2026-12-08.md) now uses the core’s 7,000 RPM maximum independently of the shift-light threshold. All three layouts pass endpoint and threshold-invariance tests; a new worker build/static audit passed. It remains offline and does not alter installed 2.0.1.

The [warning-band restoration](docs/TACH-WARNING-COLORS-2026-12-08.md) restores the three high-RPM color bands in Wave, Converge and Orbit. Public2.1 adds **Tach warning colors** with an independent 13-color choice for each band. Defaults are Amber, Orange and Red; the base tach color and shift-light controls remain independent. Existing public2.1 profiles inherit defaults without losing metric choices. This remains an offline candidate, not an installed or released change.

The [exact2.0.1 →2.1 candidate kit](docs/PUBLIC-2.1-PACKAGE-2026-12-08.md) is now assembled privately with the tested worker/menu and byte-exact installed rollback. Its offline transaction suite passed246 unique tests, including16 new candidate checks and real host filesystem upgrade/menu/rollback ordering. Permanent enable and all preferences are preserved; the old menu must be restored before old-worker rollback can re-enable startup. Default tools only print offline plans. This is a prepared review kit, not new target execution: the [new combined native-menu/receiver run](docs/PUBLIC-2.1-COMBINED-2026-12-08.md) passed 1,414 full230×36 frame matches, process restarts and exact cleanup; physical QNX worker checks remain a separate gate. Logs come first at the next authorized connection, including all three incident windows. The source is pushed and the [private recovery](docs/evidence/public21-qualified-recovery-20261208.json) passed complete downloaded readback and all12,147 member hashes.

## Research boundaries

V3 activation work is paused at the owner's request. Externally supplied 408×132 dashboards work continuously in an **explicitly modified emulator application**, with bounded cleanup/warning-return evidence. No stock external full-area Supra route, supported physical activation procedure or car-deployable V3 package has been demonstrated.

MOST startup capture remains unqualified: the early-start draft was rejected after native starter failure-path analysis. The captured midstream traffic is not a startup registry. No actual drawing-provider registration is established. Do not deploy that draft or resume startup work implicitly.

V4's external video work is separate. Its demonstrated stock consumer is in the cluster; sharing graphics infrastructure does not establish a HUD destination. Preserve that branch and coordinate before extending its work.

See the [development capability and limitation matrix](docs/HUD-DEVELOPMENT-GUIDE.md) for sources, bounded closures and remaining prerequisites. Detailed dated reports remain unchanged. [Documentation history](docs/DOCUMENTATION-HISTORY.md) preserves the earlier chronological entry points without presenting their superseded plans as current work.
