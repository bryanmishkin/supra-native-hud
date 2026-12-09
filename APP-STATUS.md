# Current HUD status — 9 December 2026

**The factory metric correction is now permanently installed and verified after one normal restart.** The owner confirmed HUD return with boost and gear values. Machine checks verified the exact corrected worker, advancing RPM/heartbeat, unchanged native menus/preferences and preserved permanent startup. The vehicle session is closed. [Installation and measured readings](docs/FACTORY-METRICS-INSTALLED-2026-12-09.md).

The installed worker is `bd2fa99...` (internal2.4.1/public2.1 corrected candidate); exact previous worker `0e2cf7d...` is retained for rollback. The saved factory journal contains110 valid pressure pairs and110 gear replies. The next cold start without ENET remains unverified. Added metrics passed the earlier factory-service probe and corrected offline tests but were not selected during this short installation check. Public release and V4 remain unchanged.

The following initial2.1 installation and offline reports are retained as history; the corrected installation above supersedes their installed-worker state.

**Public2.0.1 remains the current release. The reference car now has the public2.1/internal2.4 candidate, permanently activated before one owner-operated restart. The owner confirmed the HUD returned, then reported all five additional diagnostic readings blank.** Post-restart machine access could not be reopened; acceptance is incomplete. The session is closed. [Installation and failed metric acceptance](docs/PUBLIC-2.1-INSTALLED-2026-12-09.md). Code is pushed and [private recovery](docs/evidence/public21-car-recovery-20261209.json) passed full downloaded verification for all2,006 logical files.

The [offline scheduling correction](docs/PUBLIC-2.1-METRIC-SCHEDULING-2026-12-09.md) reproduces starvation after slow healthy primary reads and passes nine corrected host-worker cases. It is not installed. All286 complete primary sequences in the latest original pre-upgrade journal exceed the old50ms cutoff. The [fresh log review](docs/INCIDENT-LOG-REVIEW-2026-12-09.md) separately identifies diagnostic connection refusals, stale-RPM exits and recorded factory handoffs.

[Download 2.0.1](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.1) · [Release notes](docs/RELEASE-2.0.1.md) · [Install](docs/INSTALL-2.0.1.md) · [Upgrade](docs/UPGRADE-2.0.1.md)

## Installed and released

| Item | Current evidence |
| --- | --- |
| Reference | 2026 GR Supra 3.0 Premium, six-speed manual; NBTevo_T24081I, QNX 6.5 ARM32 little-endian |
| Release source | `v2.0.1`; exact installed worker, no packaging rebuild. Original `v2.0.0` → `deb80ea14cb2e783361517609a96affc64ac91e1` retained |
| Reference runtime | Installed public2.1/internal2.4.1 corrected worker, existing2.1 menu and unchanged supervisor; boost/gear confirmed after restart. Public release remains2.0.1 |
| Startup | Exact identities, saved settings and permanent enable verified after the9December corrected-worker restart; RPM/heartbeat advanced and owner confirmed HUD/boost/gear return |
| Owner observation | Updating HUD with both displays normal after that restart |
| Recovery | Exact2.0.1 worker/menu rollback retained locally and in the installation stages; earlier baselines preserved privately |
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

The [latest retained-log hardening review](docs/RECENT-LOG-HARDENING-2026-12-08.md) found six pre-2.0.1 mismatched diagnostic replies after reconnection; all were rejected. The subsequent [shared diagnostic recovery correction](docs/DIAGNOSTIC-RECOVERY-2026-12-08.md) reproduces the cross-request failure with disclosed peers and coordinates pressure, gear and optional-reader retry timing. It also identifies QNX261 as connection refused in the prolonged original outages. Same-worker recovery in the originals rules out a universal permanent reader latch. The public2.1 variant was subsequently installed9December; acceptance and remaining limitations are recorded above. The gateway's actual prolonged unavailability and elimination of physical dropouts remain unresolved.

The owner subsequently reported boost and gear unavailable at departure while using installed 2.0.1. Fresh incident logs were collected9December and show prolonged diagnostic connection refusal; see the log review above. Physical service availability remains unresolved.

During the current trip the owner reported brief disappearance and return, with approximate owner-clock references **4:50,5:18 and5:19**. The earlier untimed report may overlap these events. Duration, target-clock correlation and whether factory speed disappeared are unconfirmed. Track this as a separate display-dropout symptom, without inferring that boost/gear recovered or that a worker restarted. [Current-trip incident and next log correlation](docs/CURRENT-TRIP-DROPOUT-2026-12-08.md). The9December collection now supplies nearby stale-RPM and factory-handoff records; see the log review above. Exact visual correlation remains unavailable.

## Public 2.1 development and candidate status

The next candidate adds per-position metric selection in the existing Media/Radio menu, 13 colors, selected-only service01 reads through the existing diagnostic owner, and correlated per-metric timing logs. The published2.0.1 remains unchanged; the reference car now has the2.1 candidate described above. Previously read oil/coolant temperature, system voltage, speed and atmospheric pressure are available in the candidate; intake temperature, throttle, pedal D/E and calculated load remain diagnostic candidates. [Implementation, qualification and remaining gates](docs/PUBLIC-2.1-METRICS-2026-12-08.md). Internal build flags are V24; do not confuse this with historical internal V2.1. Native menu selection/reopen and seven host worker cases passed. Code is pushed and the private archive passed complete downloaded readback; the exact candidate upgrade kit is now prepared below.

The [tach-scale correction](docs/TACH-MAX-SCALE-2026-12-08.md) now uses the core’s 7,000 RPM maximum independently of the shift-light threshold. All three layouts pass endpoint and threshold-invariance tests; a new worker build/static audit passed. It is included in the9December candidate; no independent high-RPM vehicle check was performed.

The [warning-band restoration](docs/TACH-WARNING-COLORS-2026-12-08.md) restores the three high-RPM color bands in Wave, Converge and Orbit. Public2.1 adds **Tach warning colors** with an independent 13-color choice for each band. Defaults are Amber, Orange and Red; the base tach color and shift-light controls remain independent. Existing public2.1 profiles inherit defaults without losing metric choices. This is included in the9December candidate, not a public release or separately verified physical warning-band test.

The [exact2.0.1 →2.1 candidate kit](docs/PUBLIC-2.1-PACKAGE-2026-12-08.md) is now assembled privately with the tested worker/menu and byte-exact installed rollback. Its offline transaction suite passed246 unique tests, including16 new candidate checks and real host filesystem upgrade/menu/rollback ordering. Permanent enable and all preferences are preserved; the old menu must be restored before old-worker rollback can re-enable startup. Default tools only print offline plans. The original offline qualification remains distinct from vehicle acceptance: the [combined native-menu/receiver run](docs/PUBLIC-2.1-COMBINED-2026-12-08.md) passed 1,414 full230×36 frame matches, process restarts and exact cleanup; physical QNX worker self-checks subsequently passed9December, with logs collected first. New metric acceptance failed; do not reuse the earlier offline pass as physical acceptance. The source is pushed and the [private recovery](docs/evidence/public21-qualified-recovery-20261208.json) passed complete downloaded readback and all12,147 member hashes.

## Research boundaries

V3 activation work is paused at the owner's request. Externally supplied 408×132 dashboards work continuously in an **explicitly modified emulator application**, with bounded cleanup/warning-return evidence. No stock external full-area Supra route, supported physical activation procedure or car-deployable V3 package has been demonstrated.

MOST startup capture remains unqualified: the early-start draft was rejected after native starter failure-path analysis. The captured midstream traffic is not a startup registry. No actual drawing-provider registration is established. Do not deploy that draft or resume startup work implicitly.

V4's external video work is separate. Its demonstrated stock consumer is in the cluster; sharing graphics infrastructure does not establish a HUD destination. Preserve that branch and coordinate before extending its work.

See the [development capability and limitation matrix](docs/HUD-DEVELOPMENT-GUIDE.md) for sources, bounded closures and remaining prerequisites. Detailed dated reports remain unchanged. [Documentation history](docs/DOCUMENTATION-HISTORY.md) preserves the earlier chronological entry points without presenting their superseded plans as current work.
