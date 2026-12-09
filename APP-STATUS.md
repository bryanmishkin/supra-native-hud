# Current HUD status — 9 December 2026

**Public 2.1.0 remains installed and persistently inhibited after the 15:23:36 Central road failure.** Fresh logs were collected and privately backed up. The worker withdrew cleanly for factory activity; the supervisor then latched `factory send without pre-send coverage`. No restore, fault reset or installation was applied before disconnection. A reproduced local handoff defect is corrected offline, with target binaries built and static checks passed; it is not a proven road fix or a new release. [Incident, correction and remaining qualifications](docs/ROAD-FAILURE-2026-12-09.md). Ramp stays on hold.

[Download 2.1.0](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.1.0) · [Release notes](docs/RELEASE-2.1.md) · [Install](docs/INSTALL-2.1.md) · [Upgrade](docs/UPGRADE-2.1.md)

| Item | Current evidence |
| --- | --- |
| Installed/released worker | `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`; no release rebuild |
| Supervisor/menu | Existing supervisor and production 2.1 menu; exact identities verified |
| Startup/settings | Permanent enable and all saved preferences preserved through one normal restart |
| Owner observation | HUD, boost and gear returned; later reported successful cold start without ENET |
| Machine evidence | Post-restart health/RPM/heartbeat; 110 valid pressure pairs and 110 gear replies |
| Remaining qualification | Longer road operation; individual extra-field moving behavior; every intermittent dropout/failure mode |
| Vehicle state | Disconnected after read-only collection; permanent enable preserved, fault inhibition still present |
| Offline correction | Existing hook retries temporary local connect failures within one deadline; supervisor retains exact coverage-failure evidence. Private two-file candidate/rollback built; transaction core passes 57 host cases with target-only gates modeled, not installed |
| Previous releases | 2.0.0 and 2.0.1 compiled downloads withdrawn for cable-dependent metric faults; private rollback and source history retained |

[Publication and withdrawal checks](docs/RELEASE-2.1-PUBLICATION-2026-12-09.md) · [Installed correction](docs/FACTORY-METRICS-INSTALLED-2026-12-09.md) · [Owner cold-start record](docs/evidence/factory-metrics-cold-start-20261209.json) · [Verified private recovery](docs/evidence/factory-metrics-install-recovery-20261209.json)

## Current functionality

Three 230 × 36 layouts; five selectable numeric positions with ten readings; 13 base colors; independently configurable warning bands; dashboard and shift-light on/off; flash/steady mode; 1,000–7,000 RPM slider. The tach scale ends at 7,000 RPM independently of the shift threshold. Native menus live under Media/Radio → Performance HUD and retain settings on restart.

RPM uses its existing factory feed and 10 ms minimum request spacing. Boost, verified manual gear and selected extra readings use the factory diagnostic route with measured reply budgets and bounded freshness. RPM/shift timing remains independent of slower diagnostics. The installed idle rendering snapshot measured 13 ms median / 25 ms maximum receipt-to-selection ACK across 107 selections. This is not ECU acquisition age or physical display latency.

All five added readings—oil/coolant temperature, voltage, road speed and atmospheric pressure—returned valid values in the [original factory probe](docs/FACTORY-METRICS-CAR-2026-12-09.md). The [corrected worker tests](docs/FACTORY-METRICS-FIX-2026-12-09.md) cover captured timings, selected fields, freshness, recovery and cleanup. The final installation retained default field choices; cold-start success does not enumerate all five extras individually.

## Development and recovery

The next upgrade is packaged with **Ramp**, but deployment is **on hold for the installed 2.1 road failure**. Native menu selection/reopening and complete receiver-frame matching passed. The exact worker/menu kit preserves saved preferences and permanent startup, includes public 2.1 rollback, and passed 69 transaction/guard tests plus 66 actual-package host filesystem interruption cases. Installed/released 2.1.0 remains unchanged. [Prepared upgrade and rollback](docs/NEXT-RAMP-UPGRADE.md) · [Package evidence](docs/evidence/ramp-upgrade-20261209.json) · [Design and screenshots](docs/RAMP-LAYOUT-2026-12-09.md).

`v2-ux` is active engineering. The release tag is the source baseline; `main` carries landing documentation without merging unrelated research. Preserve `tools/v22_settings_ux/`, the separate V4 work and private input originals. The direct 2.0.1 → 2.1.0 transaction uses the released worker and exact new/old menu pair. Earlier candidate installation records are historical, not instructions to redeploy a faulty intermediate.

Keep logs before restart when investigating faults. Bounded trip retention does not guarantee all records from every drive. The [fresh incident review](docs/INCIDENT-LOG-REVIEW-2026-12-09.md) and [initial failed candidate installation](docs/PUBLIC-2.1-INSTALLED-2026-12-09.md) preserve the original failures. The complete prior status narrative is retained at [the pre-release checkpoint](https://github.com/bryanmishkin/supra-native-hud/blob/b9efadb0bf5e0616cab0df096af1b2848c4fb53b/APP-STATUS.md).

## Research boundaries

V3 remains paused. Externally supplied 408 × 132 graphics work in an explicitly modified emulator receiver application. No stock full-area Supra route, supported physical activation method or deployable V3 package has been established.

MOST startup capture remains unqualified; do not deploy the rejected startup draft. Midstream captures do not establish startup registrations. V4's video work is separate and concerns the cluster, not an established HUD destination. [Development guide](docs/HUD-DEVELOPMENT-GUIDE.md) · [V3 path register](docs/V3-PATH-REGISTER.md).
