# Horizontal bar + gear — 11 December 2026

The owner approved the exact 230 × 36 horizontal-bar comparison as a new simple view. It is now implemented as **Horizontal bar + gear**, appended as style **9**. Existing styles 1–8 retain their numbers and behavior. This is an offline source candidate, not an installation or release.

## Appearance

![Native-size comparison](design/horizontal-bar/native-size-comparison.png)

![Enlarged comparison](design/horizontal-bar/comparison-3x.png)

The left image uses the existing Shift cue + Ramp renderer. The right image uses the new selectable renderer. Both have the exact same gear glyph, shift-cue pixels, palette, warning zones, RPM maximum and shift threshold. The example is gear 3, a 7,000-RPM scale, 6,500-RPM shift point, white base fill and the existing amber/orange/red warning palette. Example values are simulated, not current vehicle readings.

The new tach is a continuous 184 × 10 fill at `(40,21)` with sparse 1,000-RPM marks, including endpoints. It uses the original gear artwork at the left and the original detached 10 × 10 shift cue at `(110,3)`. Gear and cue geometry are not enlarged to make the design fit. Individual PNGs are exactly 230 × 36; comparison enlargements use integer nearest-neighbor scaling, without smoothing. Captions and canvas borders are outside the HUD image.

[Synchronized motion mock](design/horizontal-bar/comparison-motion.gif) shows the same simulated RPM sweep and shift-cue phase in both views. GIF playback is illustrative and is not a display refresh-rate measurement. These are host-rendered pixel previews, not receiver emulator screenshots or car photographs.

## Implementation and settings

- **My Vehicle → Performance HUD → View → Horizontal bar + gear** selects style 9 in the candidate native menu.
- **View settings → Horizontal bar + gear** groups brightness, shift-cue color, tach color and warning colors. Brightness is shared across the five minimal views; cue color is shared across the three minimal cue views; tach colors remain shared with the other tach views.
- The existing Shift light enable, RPM threshold and flash controls apply. Changing the shift threshold does not rescale the tach.
- Gear comes from the existing selected diagnostic reader. The new view requests gear in the same way as Shift cue + Ramp and does not acquire hidden boost/HP/TQ/extra fields or create another diagnostic owner.
- The existing gear validation/unavailable dash, RPM freshness, factory visibility, brightness and shift-phase behavior remain in use. The horizontal bar is inside the existing minimal-rendering path, not a separate display owner or transport.
- Native settings use a new checkbox action 118, model 168 and scope page 57. The page stays below the existing observed page-ID boundary. Existing state/action identifiers are preserved.

The existing two-byte style preference can represent `9\n`; no preference-file migration is required. However, older workers/menus do not understand style 9. Existing exact-version deployment and rollback contracts are unchanged and do not qualify a style-9 installation. A future matched package must explicitly restore a supported saved style before returning to an older build. No package or `NEXT-DEPLOYMENT.json` was changed here.

## Verification

- The original Ramp fixture matches the retained Ramp + gear preview pixel-for-pixel.
- The new selectable implementation reproduces **all 406 approved mock images exactly**: 203 matched pairs, including the animated sweep.
- Address/undefined-behavior renderer checks passed. Dedicated checks cover 112 matched gear/cue combinations; continuous monotonic fill; independent shift threshold and tach scale; unknown, expired, future-dated and unvalidated gear; stale/future/invalid RPM; factory withdrawal; and identical flash phases.
- Existing minimal/full-dashboard renderer regressions passed. Extracting the shared gear-drawing method did not alter the Ramp pixels.
- The host native-callback fixture passed all nine view choices, all seven minimal settings, focus/owner checks, failed atomic saves, recreation and worker preference reading. Selecting style 9 persists through recreation and restores the user's saved full-dashboard fields on return to Wave.
- Seven descriptor/bridge tests passed: controls are reachable, IDs are unique, all nine style values transfer, invalid values are refused, shared-setting notes are short enough for the retained native text constraints, and incomplete preference rounds do not apply.
- The QNX worker and production menu compiled with warnings treated as errors. Worker architecture/interpreter/import checks and production-menu framework/import checks passed against the retained runtime.

The initial source validation above did not execute the native HMI or receiver. A subsequent [native-menu and receiver qualification](HORIZONTAL-BAR-EMULATOR-2026-12-11.md) now verifies actual emulator pixels, saved settings, gear and shift-cue behavior. Physical projection and on-road legibility remain untested.

| Artifact | SHA-256 |
| --- | --- |
| QNX worker, ordinary minimal build | `a6f77d18b76aeeb2ca72bb1da71e04cf0b12946a895d76dfb4045eec4009e8c3` |
| Production native menu | `353f65b261784359f1b6e3d8c88c15f8913cbdeb1bd51e68fd67a7f016895152` |

The branch starts at `6732812215d347850f7d93a3862504f0e7e71c78`. Although that parent contains the optional diagnostic-isolation research, this target build used the ordinary minimal build flags, without `SUPRA_DIAGNOSTIC_ISOLATION`. The new layout does not depend on that experiment. Concurrent display/RPM recovery work and the installed 2.4.5 system are separate and remain untouched.

[Sanitized evidence](evidence/horizontal-bar-20261211.json) records artifact hashes and check outcomes. Full build commands, raw frames, source manifest and logs are retained privately in `outputs/horizontal-bar-comparison-2026-12-11` beside the current workspace's `work` directory. No firmware, proprietary libraries, profile or raw vehicle capture was copied into Git.

## Reproduction and next checks

From this checkout, with an environment containing Pillow:

```sh
python3 tools/check_horizontal_bar.py "$NEW_PRIVATE_OUTPUT"
python3 tools/preview_horizontal_bar.py "$NEW_PRIVATE_OUTPUT/raw" "$NEW_PREVIEW_OUTPUT"
```

`check_horizontal_bar.py --mock-raw "$ORIGINAL_MOCK_RAW"` additionally compares every raw image against the preserved approved mock. The normal native target recipe is `environment/build-minimal-candidate.sh`; the exact isolated-container command remains in private evidence.

Before physical deployment, reconcile the source with the current stabilization branch, retain the completed native-menu/receiver evidence and qualify a matched update/rollback that handles saved style 9. The geometry needs no larger canvas or firmware modification.
