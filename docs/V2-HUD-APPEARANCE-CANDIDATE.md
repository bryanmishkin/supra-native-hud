# V2.2 dashboard appearance candidate

Status: implemented and host-tested on the isolated `feature/tach-views-and-color` branch. This is an offline candidate, not an installed release. Its parent is `63a9638d43276a19a6abb11fedbf3d2ec57c1e04` on `v2-ux`, which already contains the separate V2.2.1 diagnostic stabilization candidate.

## Selected appearance

The owner selected Basic, Orbit and the revised Converge. All three use the existing **230 x 36** dashboard surface and the current telemetry fields.

![Actual C++ dashboard frames with synthetic readings](images/tach-views-and-colors.png)

The picture is generated from the actual C++ renderer with synthetic readings. It is enlarged with nearest-neighbor sampling. It is not a photographed windshield or a captured native HMI session.

| View | Layout | Shift indication |
| --- | --- | --- |
| Basic | Rising wave above five bottom columns: RPM, PSI, HP, TQ, GEAR. Numerical height remains 15 pixels. | Existing separate upper-right lamp; the terminal wave colors remain fixed. |
| Orbit | Compact arc around gear at the left, large RPM, boost at the upper right, HP and TQ below. | Arc changes to fixed amber during the enabled ON phase. |
| Converge | Large central gear, RPM and HP at the left, PSI and TQ at the right, inward-filling wings below. | Fixed amber brackets around the gear during the enabled ON phase. |

The shared **Tach color** setting changes the normal tach graphics and their derived dim colors. Numerical readings remain white and labels remain neutral. The shift cue and terminal warning segments have independent fixed colors. Existing shift enable, steady/flash selection and saved RPM threshold continue to apply.

| Saved color | RGB | Hex |
| --- | --- | --- |
| Cyan, default | 90, 210, 255 | `#5AD2FF` |
| White | 240, 245, 250 | `#F0F5FA` |
| Green | 80, 230, 140 | `#50E68C` |
| Amber | 255, 190, 55 | `#FFBE37` |
| Blue | 80, 145, 255 | `#5091FF` |
| Purple | 190, 115, 255 | `#BE73FF` |

The initial defaults are **Basic / Cyan**. Color is one shared preference across the three views. The color selector currently offers these six presets, not an arbitrary RGB editor. Physical brightness and color separation require an optical check.

## Menu and persistence

The source adds two choices under the existing Media/Radio > Performance HUD menu:

- **Dashboard style:** Basic, Orbit, Converge.
- **Tach color:** Cyan, White, Green, Amber, Blue, Purple.

Each subpage shows its current selection. A successful selection saves immediately; a failed save retains the prior accepted choice and reports failure. Host callback tests cover page ownership, focus, stale events, repeated selections, save failures and application reconstruction.

Production preference files are `/var/opt/supra-hud/v1/dashboard-style` and `/var/opt/supra-hud/v1/tach-color`. Each stores a zero-based enum digit followed by a newline. Writes use a private temporary file and rename. Readers reject malformed, insecure or partial files. A running reader retains its last accepted value after a missing or invalid update; a new reader starts with Basic/Cyan if no valid setting exists.

The resident passes these paths through `SUPRA_V22_DASHBOARD_STYLE_FILE` and `SUPRA_V22_TACH_COLOR_FILE`. The wide V2.2 worker refreshes the preferences while preparing frames. This propagation is implemented in source, but its complete running-worker test is blocked as described below.

## Implementation boundaries

- The new renderers are selected only in the `SUPRA_V22` wide path. Legacy classic, sport, 150-pixel V2 and non-V2.2 wide output remain byte-identical in the 24 retained comparison cases.
- The new layouts preserve existing per-field freshness and validity rules. Invalid RPM clears the dashboard; unavailable gear, boost or performance samples retain their existing missing-value presentation.
- Orbit and Converge use embedded numerical glyph masks derived from DejaVu Sans Condensed Bold and precomputed arc geometry. The generator and [font notice](../licenses/tach-digit-atlas.txt) are included. No target font engine or Python dependency is introduced.
- The native pixel format remains opaque BGRA. Existing RLE32 transport is unchanged.
- No target binaries, firmware, SDK, private profiles, captures or credentials are included in this change.

## What was verified

The evidence is retained in [tach-appearance-evidence](tach-appearance-evidence/).

| Check | Result and scope |
| --- | --- |
| C++98 renderer, preferences and native callback builds | Passed. New renderer and preference tests use `-Wall -Wextra -Werror`. Native callback tests suppress existing legacy misleading-indentation warnings. |
| Renderer behavior | Passed all three views, six colors, geometry, fresh/stale/future data, gear states, missing values, color isolation, shift enable/phase and threshold controls. |
| Existing Basic layout, legacy bitmap and shift tests | Passed. |
| Legacy byte comparison | 24 outputs match the pinned parent exactly. |
| RLE32 round trip | All 36 actual C++ frames decode exactly; 7,264 to 8,256 encoded bytes per frame. |
| Generated glyph and arc data | Regeneration is byte-identical in this host environment. |
| Address/undefined sanitizers | Passed with leak detection disabled. LeakSanitizer itself could not run under this environment's ptrace restrictions. |
| Preferences and menu callbacks | Passed all three style and six color choices, reconstruction, invalid input and failed-save controls. These are host callbacks, not the native HMI. |
| Menu XML and packager | Unique IDs and resolvable references checked; three styles and six colors present; Python syntax passes. New XML acceptance by the captured native HMI has not been tested. |
| Actual worker loopback | Worker compiles. Execution stops at `handoff socket` before any frame because creating an AF_UNIX socket returns `EPERM` in this environment. No live preference propagation, restart or post-display cleanup pass is claimed. |
| QNX build, native emulator and vehicle | Not executed for this candidate. |

The failed worker log includes `cleanup_verified: true` with `frames: 0`. That describes a zero-frame exit and is **not** evidence of cleanup after displaying an image. The handoff control was retained.

## Reproduce the focused host checks

Run from the repository root with a C++98 compiler and Python 3. These commands do not connect to a receiver:

```sh
mkdir -p build/tach-appearance/frames
c++ -std=c++98 -Wall -Wextra -Werror -DSUPRA_V22 -Isrc \
  src/hud_core.cpp src/tach_bitmap.cpp tests/test_tach_appearance.cpp \
  -o build/tach-appearance/renderer
build/tach-appearance/renderer
c++ -std=c++98 -Wall -Wextra -Werror -DSUPRA_V22 -Isrc \
  src/hud_core.cpp src/tach_bitmap.cpp tests/test_v22_layout.cpp \
  -o build/tach-appearance/layout
build/tach-appearance/layout
c++ -std=c++98 -Wall -Wextra -Werror -Isrc \
  tests/test_appearance_preference.cpp -o build/tach-appearance/preferences
build/tach-appearance/preferences
c++ -std=c++98 -Wall -Wextra -Werror -Wno-misleading-indentation -Isrc \
  tests/test_v22_native_settings.cpp -o build/tach-appearance/menu
build/tach-appearance/menu
c++ -std=c++98 -Wall -Wextra -Werror -DSUPRA_V22 -Isrc \
  src/hud_core.cpp src/tach_bitmap.cpp tools/tach_appearance_demo.cpp \
  -o build/tach-appearance/demo
build/tach-appearance/demo build/tach-appearance/frames
```

The demo writes 36 raw 230 x 36 BGRA images with synthetic data. The fixed samples use 4,250 and 6,700 RPM with an illustrative 6,700 RPM shift threshold. The full renderer test covers other conditions; the two displayed examples do not imply a new target default threshold.

To regenerate the comparison board, use Python with Pillow and DejaVu Sans Condensed regular/bold fonts available:

```sh
python3 - <<'PY'
from pathlib import Path
from PIL import Image
for path in Path('build/tach-appearance/frames').glob('*.bgra'):
    raw = path.read_bytes()
    assert len(raw) == 230 * 36 * 4
    assert all(alpha == 255 for alpha in raw[3::4])
    Image.frombytes('RGBA', (230, 36), raw, 'raw', 'BGRA').convert('RGB').save(path.with_suffix('.png'))
PY
python3 tools/compose_tach_appearance_preview.py \
  --input-dir build/tach-appearance/frames \
  --output-dir build/tach-appearance/preview
```

Pass `--font-dir` to the composer if the DejaVu files are outside its standard Linux font directory. This is an offline presentation dependency, not a vehicle dependency.

`tests/test_tach_appearance_loopback.py` contains the bounded integration test for a host allowing local UNIX sockets. It uses only `127.0.0.1`, an explicitly synthetic structural SHP1 profile, the existing factory-feed fixture and local fake peers. The synthetic profile is accepted by the host parser; it establishes no native receiver admission. `tests/no_capture_pcap.c` provides aborting capture stubs for this test-only host build. It cannot capture or qualify factory traffic. The failed run's exact build and launch arguments are recorded in the evidence file.

## Next acceptance step

Build this exact candidate with the retained QNX toolchain, then load the revised menu in the captured HMI and exercise both new subpages through native input. Extend the existing paired menu/HUD rehearsal to mirror and observe `dashboard-style` and `tach-color` alongside its four existing preference files. Confirm complete receiver frames for each view/color, saved choices after process restarts, invalid-value behavior, shift overrides and full display restoration.

The historical `tools/v22_menu_hud/bridge.py` still mirrors only four preferences. Its earlier successful run does not cover these two new settings. Passing host callbacks or rendering the comparison board is not a substitute for that native combined test. Physical readability and installation acceptance remain subsequent steps.
