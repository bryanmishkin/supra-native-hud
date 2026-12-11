# 2.2 views, menus and screenshot provenance

These captures show the implementation, not a larger projection or an optical latency measurement. All custom views fit **230 × 36**. The factory speed display remains separate.

## Native menu

Entry: **My Vehicle → Performance HUD**. The entry was independently confirmed on the reference car; the images here are native head-unit emulator output with the bench's BMW skin and visible rendering artifacts, not physical Toyota screenshots.

![My Vehicle entry](design/my-vehicle-native/entry.png)
![Organized root menu](design/organized-native/main.png)
![Shift light controls](design/organized-native/shift-light.png)
![View settings](design/organized-native/view-settings.png)

Use **View** to select a layout. Opening a View settings page changes neither the selected view nor hidden field choices.

| View settings page | Scope |
| --- | --- |
| Wave / Converge / Orbit | Five shared selectable fields; shared tach and warning colors |
| Ramp | Shared tach and warning colors; fixed gear |
| Shift cue | Shared minimal brightness and cue color; square only |
| Shift cue + Ramp | Shared minimal brightness/cue color plus tach/warning colors; fixed gear |
| Speed only (MPH) | Shared minimal brightness and speed digit color |
| Speed alert (MPH) | Minimal brightness/speed color, plus alert color, MPH threshold, cadence and pulse count |

Brightness is shared only among the four minimal views. Cue color is shared between the two cue views. Speed digit color is shared between the two speed views. Alert controls apply only to Speed alert, which is opt-in by selecting that view. Shift enable, RPM threshold and steady/flash apply to the six shift-capable views, not speed views. Tach/warning colors apply across the five tach views.

![Minimal brightness slider](design/organized-native/brightness.png)
![Speed alert threshold](design/organized-native/speed-threshold.png)

The current organized menu passed native knob/back/reopen and saved-value checks. Application recreation tests and physical restart evidence are recorded separately; a screenshot alone proves neither persistence nor HUD behavior. [Menu test record](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/MENU-ORGANIZATION-2026-12-10.md).

## HUD examples

| Wave | Converge | Orbit |
| --- | --- | --- |
| ![Wave](design/v21/wave-default.png) | ![Converge](design/v21/converge.png) | ![Orbit](design/v21/orbit.png) |

Actual paired-receiver captures, simulated telemetry; established layouts retained in 2.2.

![Native Ramp sequence](design/ramp/receiver-sequence.gif)

Actual native paired-receiver Ramp sequence with simulated RPM and modeled gear. Playback is slowed for inspection, not refresh-rate evidence. [Original capture identities](design/ramp/provenance.json).

![Shift cue + Ramp renderer output with gear](design/organized-native/ramp-gear-preview.png)

Current production-renderer preview: simulated 6,500 RPM and gear 3, 230 × 36 enlarged 5× with nearest-neighbor pixels. **Host renderer output, not a receiver capture.** It shows the restored fixed gear and detached cue. The earlier minimal native Ramp screenshot predates the gear restoration and is not used as a current gear demonstration.

| Shift cue | Speed only |
| --- | --- |
| ![Native shift cue](design/minimal-native/receiver-shift-only.png) | ![Native speed view](design/minimal-native/receiver-speed.png) |

Actual receiver-emulator captures with simulated inputs. The cue is normally hidden below the configured RPM threshold. Speed alert reuses the digits and briefly changes their color on a qualified threshold crossing; it does not blank them. Original captures and their scopes are preserved in the [minimal native evidence](design/minimal-native/README.md) and [organized-menu gallery](design/organized-native/README.md).
