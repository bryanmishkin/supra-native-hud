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

## Research boundaries

Configurable-metric work now has an offline test foundation on **feature/metric-emulator-tests-2026-12-08**: 39 candidate frames matched the running prepared receiver's complete HUD pixels, both displays restored exactly, and 162 released-path frames remained byte-identical. Original ARM tests also established five additional factory-property parser contracts. The native metric-selection menu, production acquisition wiring, and live qualification of new sources remain outstanding; the complete worker handoff test is blocked here by the executor's AF_UNIX restriction. See the [metric test report](docs/METRIC-EMULATOR-TESTS-2026-12-08.md). This does not change the installed or released build.

V3 activation work is paused at the owner's request. Externally supplied 408×132 dashboards work continuously in an **explicitly modified emulator application**, with bounded cleanup/warning-return evidence. No stock external full-area Supra route, supported physical activation procedure or car-deployable V3 package has been demonstrated.

MOST startup capture remains unqualified: the early-start draft was rejected after native starter failure-path analysis. The captured midstream traffic is not a startup registry. No actual drawing-provider registration is established. Do not deploy that draft or resume startup work implicitly.

V4's external video work is separate. Its demonstrated stock consumer is in the cluster; sharing graphics infrastructure does not establish a HUD destination. Preserve that branch and coordinate before extending its work.

See the [development capability and limitation matrix](docs/HUD-DEVELOPMENT-GUIDE.md) for sources, bounded closures and remaining prerequisites. Detailed dated reports remain unchanged. [Documentation history](docs/DOCUMENTATION-HISTORY.md) preserves the earlier chronological entry points without presenting their superseded plans as current work.
