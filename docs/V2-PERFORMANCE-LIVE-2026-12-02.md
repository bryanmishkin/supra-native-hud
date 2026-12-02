# V2 performance HUD parked test — 2 December 2026

The owner confirmed the wave tach was visible and updating, HP and torque populated, and the layout looked good overall. During the repeated combined run the owner reported “Boost is moving.” This is live windshield confirmation for the230×36 candidate, not the paused408×132 goal or a persistent V2 installation.

The first preflight rejected the archived supervisor hash before staging or stopping V1. The installed supervisor matched the exact November19 repair `78d463e60e399c299aaf38d608d3fd64593c0863cfd7ea88492eba730bc4e0c3`. The runner now uses the existing pinned current-baseline contract for installed verification while preserving the original archived kit. All other component comparisons remain strict. Nine runner tests pass, including rejection of unrelated baseline changes.

The corrected preflight passed installed/configuration checks, factory hooks and target self-check. V1 RPM advanced before cooperative pause. No installed V1 file or receiver firmware was changed. The owner confirmed closed guidance/radio, normal displays, then clear displays after pausing V1.

| Bounded run | RPM samples | Median / maximum source gap | Display requests / ACKs | Result |
| --- | ---: | --- | --- | --- |
| Sport30 seconds |294|104 /179 ms|1577 /1577|Timed completion, verified cleanup, shared instance preserved|
| Combined30 seconds |294|103 /186 ms|1565 /1565|Timed completion, verified cleanup, shared instance preserved|
| Combined repeat30 seconds |293|103.5 /161 ms|1655 /1655|Timed completion, verified cleanup, shared instance preserved|

The separate boost probe passed40/40 pairs before combined operation. The repeated combined run displayed valid pressure on293 of294 records, ranging approximately−0.38 to+0.57 PSI. Factory HP/TQ records ranged0..68 and0..116 in that run. These are reported source values, not independent power or pressure calibration. Source sampling gaps do not measure optical refresh.

Gear property0x228 returned raw0 throughout all three runs. The candidate left it unmapped; no manual gear-number mapping was established. Native settings page loading, physical menu control and stationary shift-light activation were not tested. No high-RPM shift-light test was requested.

The owner confirmed normal displays after the first and second runs. After the normal restart, the owner confirmed “v1 back everything normal.” The return verifier passed: temporary V2 directory absent, all installed/configuration hashes unchanged, enabled state and factory hooks intact, healthy V1 worker, advancing heartbeat and RPM samples. The owner also supplied IMG_2290.MOV as video of V2 boost; it is preserved privately without claiming an independent video analysis. V1 remains installed unchanged and was only cooperatively paused.

Private receipts, journals, pressure data and owner photo: `outputs/v2-car-2026-12-02-current`. The initial rejected preflight is retained at `outputs/v2-car-2026-12-02`. Candidate worker SHA256: `66cd334f05ee1470963d8025fe8ac053032b872d8e130bee7bef7b0300c9416f`.
