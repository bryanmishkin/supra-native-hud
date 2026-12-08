# Current HUD status — 8 December 2026

**Supra Performance HUD 2.0 is published. It is the exact internal V2.3 build.** The reference car is permanently enabled and restart-verified; car access is disconnected. No reinstall or persistence correction remains pending.

[Download 2.0](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.0) · [Release notes](docs/RELEASE-2.0.md) · [Install](docs/INSTALL-2.0.md) · [Upgrade](docs/UPGRADE-2.0.md)

## Installed and released

| Item | Current evidence |
| --- | --- |
| Reference | 2026 GR Supra 3.0 Premium, six-speed manual; NBTevo_T24081I, QNX 6.5 ARM32 little-endian |
| Release source | `v2.0.0` → `deb80ea14cb2e783361517609a96affc64ac91e1` |
| Runtime | Exact accepted internal V2.3 worker/resident and production menu; release packaging did not rebuild them |
| Startup | Saved permanent enable and one normal owner-operated iDrive restart, followed by exact read-only identities and advancing RPM/heartbeat |
| Owner observation | Updating HUD with both displays normal after that restart |
| Recovery | Exact prior V2.2 HUD/menu rollback retained privately; earlier V1/V2.1 baselines preserved |
| Vehicle changes now | None; session closed |

The [permanent-installation record](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-PERMANENT-2026-12-08.md) supersedes the earlier one-boot trial and missing-enable reports. The [upgrade process correction](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/PERSISTENT-UPGRADES-2026-12-08.md) preserves an existing permanent setting rather than removing it during a normal upgrade.

## Demonstrated behavior

- Three selectable 230×36 layouts, six tach colors, RPM/boost/HP/TQ and the verified reference manual gear source.
- Native Media/Radio settings for dashboard, shift-light enable, steady/flash, RPM slider, layout and color.
- Native-menu/paired-receiver tests exercise settings, restarts and complete-frame correspondence. [Layout report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-LAYOUTS-2026-12-08.md).
- Earlier vehicle sessions separately confirm gear N/R/1–6, menu controls, saved settings and navigation/radio handoff and return. [Installed menu/gear evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-INSTALLED-2026-12-07.md).
- Diagnostic connection reuse, bounded retry recovery, shift timing and logging failure controls pass offline tests. [Quality evidence](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-2-QUALITY-2026-12-07.md).

These are distinct scopes. No five-minute vehicle endurance test was performed for the final correction. Extended road reliability and elimination of every boost dropout remain unproven. If another incident occurs, preserve surviving logs before restart; bounded retention does not guarantee complete records for every trip.

## Measured RPM improvement and next V2 candidate

The [8 December car comparison](docs/HUD-RPM-CAR-2026-12-08.md) completed four temporary eight-second runs after saving logs. At 10 ms minimum request spacing, consumed RPM receipt-gap p95 improved from 101 to 15 ms; receipt-to-selection-ACK p95/max were 17/27 ms. All four cases cleaned up, with zero recorded intervals above 50 ms across 1,145 selected observations. A one-millisecond double-clock logging inconsistency was retained and explicitly bounded; visual first-flash onset was not observed. This does not measure ECU acquisition age or windshield scanout.

The owner requested adding the improvement to V2. The [next candidate](docs/NEXT-V2-RPM-UPGRADE.md), public 2.0.1 candidate/internal 2.3.1, selects 10 ms response pacing and callback wakeups and corrects the logging clock read. It changes only the worker, retaining the exact released supervisor, menus, startup, settings and rollback. The new target worker compiles and passes versioned ABI/import checks; 147 transaction/persistence tests and steady/flash/source-loss/handoff/STOP controls pass offline. All 1,215 new timing records pass the strict analyzer. The portable worker-only kit is prepared with exact 2.0 rollback. This rebuilt binary remains separate from the vehicle-tested precursor: it has not executed on the car and is not publicly released.

The session ended with the unchanged released 2.0 restored by one normal owner restart, exact read-only checks and advancing RPM/heartbeat. Permanent startup is intact. The owner's independently selected Violet color was retained; other saved preferences matched. Temporary files were removed and vehicle access is disconnected. The [previous timing card](docs/NEXT-CAR-RPM-TIMING.md) is now a completed-session procedure, not another pending car test.

Earlier [host/source-age](docs/HUD-RPM-SOURCE-AGE-2026-12-08.md) and [timing fixtures](docs/HUD-RPM-TIMING-2026-12-08.md) remain scoped to their original evidence. Cached-source and delayed-graphics controls still show why engine-to-visible 25/50 ms remains unqualified.

## Research boundaries

V3 activation work is paused at the owner's request. Externally supplied 408×132 dashboards work continuously in an **explicitly modified emulator application**, with bounded cleanup/warning-return evidence. No stock external full-area Supra route, supported physical activation procedure or car-deployable V3 package has been demonstrated.

MOST startup capture remains unqualified: the early-start draft was rejected after native starter failure-path analysis. The captured midstream traffic is not a startup registry. No actual drawing-provider registration is established. Do not deploy that draft or resume startup work implicitly.

V4's external video work is separate. Its demonstrated stock consumer is in the cluster; sharing graphics infrastructure does not establish a HUD destination. Preserve that branch and coordinate before extending its work.

See the [development capability and limitation matrix](docs/HUD-DEVELOPMENT-GUIDE.md) for sources, bounded closures and remaining prerequisites. Detailed dated reports remain unchanged. [Documentation history](docs/DOCUMENTATION-HISTORY.md) preserves the earlier chronological entry points without presenting their superseded plans as current work.
