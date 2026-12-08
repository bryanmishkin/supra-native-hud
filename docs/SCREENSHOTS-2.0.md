# Layouts and menus

These images document the actual implemented interface. The HUD images come from the paired receiver emulator using simulated telemetry; the menu images come from the captured native head-unit runtime. They are not AI mockups or physical windshield photographs.

## HUD layouts

![Wave, Converge and Orbit](design/v23/layouts-receiver.png)

All three use the complete proven **230 × 36** performance rectangle. Crops are enlarged three times with nearest-neighbor sampling. The [captured-state GIF](design/v23/layouts-receiver.gif) cycles three saved screenshots; it is not real-time playback or refresh-rate evidence. [Original crop identities](design/v23/provenance.json).

## Media/Radio → Performance HUD

![Performance HUD settings](design/v23/native-main.png)

The dashboard checkbox controls only the performance row. The shift light has a separate enable and steady/flash choice. Settings are shared with the worker; they are not menu-only previews.

## Shift light RPM

![Native rotary RPM slider at 6700 RPM](design/v23/native-rpm-slider.png)

Turn the knob to change the threshold in 100-RPM steps, from 1,000 to 7,000. Each turn saves immediately; Back preserves the saved value. The light asserts at the accepted threshold and releases 100 RPM below it, unless disabled or input becomes stale. Default is 6,500 RPM when no valid preference exists; this is a display default, not a recommended engine limit.

The slider image is the unchanged native V2.2 control retained in public 2.0, from the successful `slider-native-f` run. SHA-256: `8103b40a3c2b07e2e279c95234d68603651f276d3e8232ae94c3d97d6a8ae36e`.

## Style and color

![Native style menu](design/v23/native-layouts.png)

![Native color menu](design/v23/native-colors.png)

Selections save immediately. Selecting an already checked option keeps it selected. Missing preferences default to Wave/Cyan; invalid updates retain the last accepted setting. Active shift indication stays amber regardless of base color.

## Evidence scope

Colored/background artifacts at the edges of some menu captures are disclosed emulator graphics limitations; the original screenshot bytes have not been cleaned or retouched. The V2.3 menu and paired receiver tests verify native selection, preference persistence and complete HUD pixels. Previous vehicle sessions separately verified menu controls, restart persistence and gear display. A captured menu screen alone does not prove car installation.

See the [layout test report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-3-LAYOUTS-2026-12-08.md), [slider test report](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-NATIVE-RPM-SLIDER-2026-12-07.md) and [current installation](../APP-STATUS.md).
