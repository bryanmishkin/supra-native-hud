# Minimal HUD modes — 10 December 2026

Four optional **host-renderer prototypes** are implemented on the existing 230×36 canvas in isolated branch `design/minimal-hud-modes-20261210`, based on `6ff301994c6df7d403e11584d8820b29866c97cf`. The owner clarified that **Ramp** should be reused and requested smoother edges. These modes are not wired into the production worker or head-unit menu, built for QNX, installed, or included in the prepared stabilization upgrade.

![Refined host-renderer previews](design/minimal/preview-sheet.png)

The native-size PNGs contain exact 230×36 output pixels. Enlargements use Lanczos interpolation for presentation and do not imply extra physical resolution. Captions exist outside the rendered HUD. Values are simulated. These are not receiver screenshots or car photographs.

## Design and behavior

| Mode | Implemented prototype |
| --- | --- |
| Existing dashboard (default) | Original full dashboard remains the default. Existing layouts are unchanged. |
| Shift cue | One solid 10×10 square, centered on the canvas. No inactive marker, tach, label or number. |
| Shift cue + Ramp | Existing 24-bar Ramp contour and warning colors, translated without scaling to center the tach. No gear or secondary readings. Detached 10×10 square, with three pixels above it and a black gap below. |
| Speed only | Large, centered italic digits only. MPH values from the existing decoder contract; no new acquisition path. |
| Speed alert | Explicit opt-in; digits retain their shape and alternate color for a bounded sequence. No blank phase. |

Ramp edges use 8×8 coverage samples per native pixel, compared with its existing 4×4 coverage. This refines edge shades without changing the bar equations, slope, spacing, scale or proportions. Coverage is cached, not recomputed for every frame. The speed font reuses Ramp's rounded vector outlines for digits 1–6 and supplies matching 0/7/8/9 outlines with the same italic shear. All 0–159 integer readings render distinctly. The pre-existing Ramp renderer still defaults to its original 4×4 coverage.

The tach continues to use maximum/redline RPM independently of shift threshold. Shift timing consumes the existing threshold and phase state, with 300 ms source freshness. A standalone cue must disappear when inactive, disabled or stale. Visibility withdrawal blanks the prototype; that host visibility test is not proof of native factory handoff.

Prototype options expose palette colors and RGB brightness attenuation. Brightness here is software color scaling, not a claim of hardware brightness control. Speed alert defaults are 70 MPH, 3 MPH rearm hysteresis, two pulses, 500 ms per color phase (one cycle/second); valid configuration ranges are enforced. It requires a below-threshold observation before crossing, does not replay when starting above threshold, and cancels on stale/future input, session gaps, clock reversal or changed alert configuration. Alert starts disabled. No new speed policy has been installed.

## Validation

- Strict C++98 host build with warnings treated as errors; focused renderer/state tests passed.
- AddressSanitizer and UndefinedBehaviorSanitizer run passed with no diagnostics.
- Independent default-layout comparison: compiled baseline `6ff3019` and changed source separately, without the prototype feature flag. All **208 frames** (four styles × 13 colors × four RPM cases) matched byte-for-byte. Combined 6,888,960-byte output SHA-256: `307a7b84735ee6848d209331765987a160ea7a097e3998e0a5f7790c50d7da17`.
- Ramp contour checks cover 0–7,000 RPM and 61 shift thresholds; interior flat colors remain unchanged and integrated color coverage remains within 2% of the old rasterization. Extra coverage changes edge shades only. Wave comparison pixels remain exact, but Ramp is the selected design.
- Exact square footprint and black separation, disabled/stale/future input, threshold independence, flash phase, all 160 speed readings, palette options, brightness bounds, source freshness, opt-in/crossing/hysteresis, bounded cadence, clock reversal and visibility suppression passed.
- Native-size and enlarged previews were visually inspected, including every digit and a three-digit reading. `speed-alert-preview.gif` is a one-shot illustrative assembly of fixture images, not a captured state-machine/receiver run.

Reproduce the focused checks and previews with:

```sh
python3 tools/test_minimal_hud.py /absolute/private/output/minimal-hud
python3 tools/preview_minimal_hud.py /absolute/private/output/minimal-hud/pixels docs/design/minimal
```

The test runner requires a host C++ compiler; the preview generator requires Pillow and the Mac Helvetica font. Neither opens a vehicle interface or invokes the receiver emulator.

## Integration still required

The existing standard speed decoder and parked factory-route response establish a source contract, not moving-speed accuracy or physical alert timing. Keep source timestamps and the existing single diagnostic owner; qualify selected-only speed acquisition before enabling these views. No new diagnostic client was added.

Future integration needs a presentation selector independent of saved dashboard style/metric slots, explicit units and alert options in the menu, preference migration/persistence, use of existing shift controls and arbitration, and combined native menu/receiver lifecycle tests. The host prototype's qualification flag is not a substitute for those checks. Physical legibility, brightness, polarized eyewear and moving alert behavior remain untested. No stock 408×132 path is implied.

Installed/public 2.1.1, V1/V2 originals, saved settings, permanent startup, the held Ramp package and `NEXT-DEPLOYMENT.json` remain unchanged. The separate stabilization kit remains the selected next deployment. Preserve the [handoff and original concept](design/minimal/handoff.md), with its historical footprint wording clearly marked, and the prior [RPM stabilization work](RPM-RECOVERY-2026-12-10.md).

Private recovery: the source bundle, raw pixel fixtures, original handoff, host artifacts and validation records were saved to owner-only Drive storage. The downloaded archive and all 216 manifest members passed SHA-256 readback. See the [recovery receipt](evidence/minimal-hud-recovery-20261210.json).
