# Tach full-scale correction — 8 December 2026

The owner observed that the tach filled at the shift-light setting. Source inspection confirmed that Wave, Converge and Orbit recomputed segment count from `RPM / shiftRpm`, overriding the core's separate maximum. The production core already uses a 7,000 RPM maximum.

The offline candidate now passes that existing core maximum explicitly to the layout renderer as `tachMaxRpm`. The shift setting still controls the existing trigger/flash logic; it does not change scale. Converge also waits for each complete paired-segment increment, so its final pair does not fill at the former 23-of-24 step. No engine-derived or temperature-dependent redline source is newly claimed: this is the application's existing 7,000 RPM scale.

`tests/test_tach_max_scale.cpp` exercises real core frames across all 61 menu thresholds, ten RPM points and all three layouts. With the light disabled, all 1,830 complete-frame comparisons remain identical when only the threshold changes. Additional checks cover the incomplete 6,999 RPM frame versus full 7,000 RPM, above-maximum clamping, an alternate supplied maximum, independent shift onset/flash and invalid/hidden inputs. The prior renderer fails the new invariance assertion; its failed control is retained. Existing metric, color, shift and legacy-layout tests pass.

Only the candidate worker was rebuilt using the retained isolated QNX 6.5 SDK (GCC 4.4.2, ARMv7 little-endian, GNU++98, warnings treated as errors). Its dependency/import-name checks passed. The native menu was not rebuilt. Worker SHA-256: `d73542eab12af32d6c8a547830802a560f23c3be04d959ed981c24c412b20082`. This is compilation/static validation, not target execution, paired-receiver qualification or deployment. The earlier public 2.1 build remains a historical artifact; this worker supersedes it only for the corrected candidate.

[Sanitized results](evidence/tach-max-scale-20261208.json) accompany private evidence in `outputs/tach-max-scale-20261208/`. Installed 2.0.1, immutable releases, saved settings, original inputs and V4 remain unchanged. Public 2.1's other qualification gates remain open.

Separately, the owner reported missing boost and gear at departure before leaving the garage, then confirmed being on the road. No new vehicle logs were collected and engine/RPM state was not independently verified for that report. The incident remains unresolved pending a separately authorized parked collection; no restart or driving diagnostic exercise was requested.
