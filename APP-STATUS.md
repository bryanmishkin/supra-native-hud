# Current HUD status — 10 December 2026

**Offline menu organization and Ramp gear are implemented on top of the diagnostic recovery correction.** The main page has four entries, with controls grouped by their actual view scope. Shift cue + Ramp now retains the verified gear and original Ramp geometry. Settings formats/style numbers and the installed car remain unchanged. See [menu organization](docs/MENU-ORGANIZATION-2026-12-10.md) for validation, native test scope and artifact identities. This is engineering work, not a newly installed or released package; a correction kit against the current baseline is still required.

**Public2.1.1 remains the latest release: the prior installed handoff-repaired build, with no binary rebuild.** The owner reports two completed drives; intermittent row and boost dropouts remain documented. The prior2.1.0 compiled release is withdrawn, with source and private rollback preserved. That publication performed no reinstall; the reference car has since received the private candidate described below. [Publication and readback](docs/RELEASE-2.1.1-PUBLICATION-2026-12-10.md).

[Download2.1.1](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.1) · [Release notes](docs/RELEASE-2.1.1.md) · [Install](docs/INSTALL-2.1.1.md) · [Upgrade](docs/UPGRADE-2.1.1.md)

**The reference car now has the stabilized minimal/My Vehicle candidate, internal2.4.4-minimal.** Logs-first installation, target self-checks, one normal restart, exact component verification, all eight saved settings and permanent startup passed. The owner confirmed My Vehicle → Performance HUD opens. Boost/gear became stale after an unanswered diagnostic request and returned following normal factory handoff/new worker. The owner chose to retain the new build; access is closed. Road stability and the diagnostic outage are not accepted as fixed. [Installation](docs/MINIMAL-INSTALLED-2026-12-10.md).

**An offline recovery correction is implemented and tested, not installed.** Eight diagnostic lifecycle cases and five RPM regressions passed; both QNX artifacts compiled and passed static imports. It bounds abandoned-request waiting through a clean worker exit/new process, preserves late-reply ownership and factory priority, and spaces repeated recovery while RPM stays visible during the longer wait. A matched correction kit against the newly installed baseline and target acceptance are still required. [Correction and limits](docs/DIAGNOSTIC-RECOVERY-2026-12-10.md).

The earlier standalone stabilization pair remains preserved, not installed or released. Its underlying findings still apply: one morning exit was factory-cache expiry; four were display-frame age failures. Recovery retains pending request ownership, freshness, factory priority and cleanup gates. [RPM evidence](docs/RPM-RECOVERY-2026-12-10.md).

**The 10 December logs-only collection is complete.** Bavarian reported SSH enabled and authenticated access succeeded through the current Ethernet connection. All 139 planned reads completed in 6.33 seconds: 127 succeeded and 12 reported absent files, with no read errors or timeouts. The 9,016,597 returned bytes and all 278 raw output/error files were hash-verified; all expected installed identities matched. All 16 retained trip slots and both segments were retrieved. SSH was closed, and the owner was told to disconnect. No installation, restart, settings/startup change or stability exercise was performed. The subsequent offline analysis below separates morning performance-row recovery from boost flicker; complete file retrieval does not prove complete drive coverage. [Collection report](docs/STABILITY-LOG-COLLECTION-2026-12-10.md) · [Original collection plan](docs/NEXT-LOG-SESSION.md).

**The source incident analysis is retained.** The surviving morning trip detail begins07:48:57 despite07:31:21 start metadata, so the approximately07:30 whole-row disappearance is not recovered. Separate boost journals retain failure/recovery from07:31:57, including a33.6-second factory/Ethernet fallback episode and two10.6-second episodes. In the owner's morning window, retained row exits comprise8 factory handoffs,5 RPM-staleness exits and1 admission denial, all with clean cleanup. Host production-code characterization reproduced loss of callback timing before boost validation and changed freshness of cached factory data when route availability changes. Missing RPM replies suppress further fast Gets until a response/reset; bounded process recovery is now qualified offline as described above, with stale-source and ownership protections retained. Priorities and precise evidence limits: [stability analysis](docs/STABILITY-ANALYSIS-2026-12-10.md). The historical source incident remains preserved; the reference car subsequently received the candidate above. The held Ramp archive is unchanged.

| Item | Current evidence |
| --- | --- |
| Public release worker (prior installed baseline) | `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`; no release rebuild |
| Current candidate worker/supervisor/menu | Worker `ee4a73f...`, supervisor `0bbd0f4...`, My Vehicle menu XML `3aa252d...`; handoff library remains `e8190ab...` |
| Startup/settings | Permanent enable and all saved preferences preserved through one normal restart |
| Owner observation | Current candidate restarted normally; boost/gear recovered after handoff and My Vehicle menu opens. Earlier no-ENET cold-start report applies to the prior build |
| Earlier worker-installation machine evidence | Post-restart health/RPM/heartbeat; 110 valid pressure pairs and 110 gear replies, before the later handoff repair |
| Remaining qualification | Longer road operation; individual extra-field moving behavior; every intermittent dropout/failure mode |
| Vehicle state | Current candidate installed; owner chose to retain it after recovered readings/My Vehicle confirmation; final settings/startup/health verified and SSH closed |
| Preserved handoff repair | Original hook remains exact; current post-restart machine checks passed. Road stability and diagnostic-stall recovery remain separate qualifications |
| Previous releases | 2.1.0 compiled download withdrawn for persistent handoff failure;2.0.0 and2.0.1 withdrawn for cable-dependent metric faults; private rollback and source history retained |

[Publication and withdrawal checks](docs/RELEASE-2.1-PUBLICATION-2026-12-09.md) · [Installed correction](docs/FACTORY-METRICS-INSTALLED-2026-12-09.md) · [Owner cold-start record](docs/evidence/factory-metrics-cold-start-20261209.json) · [Verified private recovery](docs/evidence/factory-metrics-install-recovery-20261209.json)

## Current public-release functionality

Three 230 × 36 layouts; five selectable numeric positions with ten readings; 13 base colors; independently configurable warning bands; dashboard and shift-light on/off; flash/steady mode; 1,000–7,000 RPM slider. The tach scale ends at 7,000 RPM independently of the shift threshold. Native menus live under Media/Radio → Performance HUD and retain settings on restart.

RPM uses its existing factory feed and 10 ms minimum request spacing. Boost, verified manual gear and selected extra readings use the factory diagnostic route with measured reply budgets and bounded freshness. RPM/shift timing remains independent of slower diagnostics. The earlier installed idle rendering snapshot measured 13 ms median / 25 ms maximum receipt-to-selection ACK across 107 selections. This is not ECU acquisition age or physical display latency.

All five added readings—oil/coolant temperature, voltage, road speed and atmospheric pressure—returned valid values in the [original factory probe](docs/FACTORY-METRICS-CAR-2026-12-09.md). The [corrected worker tests](docs/FACTORY-METRICS-FIX-2026-12-09.md) cover captured timings, selected fields, freshness, recovery and cleanup. The final installation retained default field choices; cold-start success does not enumerate all five extras individually.

## Development and recovery

The [minimal-mode design](docs/MINIMAL-HUD-MODES-2026-12-10.md) is now integrated into the prepared worker and native menu. Its original prototype-only limits are historical; use the [integration report](docs/MINIMAL-MODES-INTEGRATION-2026-12-10.md) and current `NEXT-DEPLOYMENT.json` for the qualified package. The My Vehicle placement follow-up changes only the native menu registration, reusing the exact stabilized binaries.

The separate, held **Ramp** kit targets public 2.1.0/internal 2.4.1 plus `handoff-20261209`. Both upgrade and rollback preserve the repaired supervisor/hook, saved preferences and permanent startup. It passed 74 focused tests and 66 actual-package host filesystem interruption cases using the owner's retained settings; 15 original paths stayed untouched at every transaction mutation. Process health/stop and mount behavior were modeled. The exact previously tested Ramp worker/menu binaries were reused, with their original compiled-source identities verified. That Ramp packaging turn made no vehicle changes and no public release. The earlier 9 December Ramp kit is historical and must not be deployed against the repaired car. [New package report](docs/RAMP-HANDOFF-UPGRADE-2026-12-10.md) · [Prepared upgrade and rollback](docs/NEXT-RAMP-UPGRADE.md) · [Design and screenshots](docs/RAMP-LAYOUT-2026-12-09.md).

`v2-ux` is active engineering. The release tag is the source baseline; `main` carries landing documentation without merging unrelated research. Preserve `tools/v22_settings_ux/`, the separate V4 work and private input originals. The direct 2.0.1 → 2.1.0 transaction uses the released worker and exact new/old menu pair. Earlier candidate installation records are historical, not instructions to redeploy a faulty intermediate.

Keep logs before restart when investigating faults. Bounded trip retention does not guarantee all records from every drive. The [fresh incident review](docs/INCIDENT-LOG-REVIEW-2026-12-09.md) and [initial failed candidate installation](docs/PUBLIC-2.1-INSTALLED-2026-12-09.md) preserve the original failures. The complete prior status narrative is retained at [the pre-release checkpoint](https://github.com/bryanmishkin/supra-native-hud/blob/b9efadb0bf5e0616cab0df096af1b2848c4fb53b/APP-STATUS.md).

## Research boundaries

V3 remains paused. Externally supplied 408 × 132 graphics work in an explicitly modified emulator receiver application. No stock full-area Supra route, supported physical activation method or deployable V3 package has been established.

MOST startup capture remains unqualified; do not deploy the rejected startup draft. Midstream captures do not establish startup registrations. V4's video work is separate and concerns the cluster, not an established HUD destination. [Development guide](docs/HUD-DEVELOPMENT-GUIDE.md) · [V3 path register](docs/V3-PATH-REGISTER.md).

The My Vehicle relocation is now native-menu qualified in [the current report](docs/MY-VEHICLE-MENU-2026-12-10.md). The selected package changes only menu registration and retains the exact stabilized worker/library plus82-case verified upgrade/rollback. The owner has now confirmed physical Toyota My Vehicle entry. See the installation report above; individual minimal-mode selection and road stability remain distinct from entry confirmation.
