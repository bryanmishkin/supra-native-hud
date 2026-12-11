# Horizontal bar + gear: emulator verification — 11 December 2026

**The requested functionality is verified offline.** The actual native QNX menu selects style 9, saves its settings, and restores them after the HMI application restarts. The existing HUD worker sends the resulting graphics into the unchanged paired 008.000.000 receiver firmware. Actual receiver output shows the horizontal bar, gear and detached shift cue in the existing 230 × 36 region.

This is not one uninterrupted automated pass: 27 main stages were captured; the final reopening assumption reached Home, so ordinary controller input completed reentry. An independent three-stage Off/On/Off run then verified visible restoration before shutdown. Both the failed assumptions and successful evidence are preserved.

## Verified behavior

| Check | Evidence and result |
| --- | --- |
| Native selection | My Vehicle → Performance HUD → View → Horizontal bar + gear selects style 9. The actual native checkbox and receiver pixels were captured. |
| Saved settings | Style 9, shift light enabled, flashing, 6,700-RPM threshold, 85% software brightness, Red cue and White tach survive HMI application and host supervisor restart. Seven saved files and the absent legacy `tach-color` state are retained exactly across all eight observed preference paths. |
| Gear | N, R, 1–6 and unavailable-data dash each match the expected complete receiver image. The invalid gear case leaves the tach and cue present. |
| RPM and cue | 4,250 and 6,000 RPM have no cue at the original 6,500 threshold; 6,500 activates it. Disable removes it, enable restores it, and flash produces both visible phases. Raising the threshold to 6,700 suppresses the cue at 6,500; 6,800 activates the saved red cue. |
| Scoped settings | The Horizontal bar + gear settings page is reachable. Brightness, cue color and tach color alter both saved bytes and the actual receiver pixels. |
| Reopening | After the application restart, Back returns to Home in this laboratory configuration. Ordinary controller input through My Vehicle reopens the native menu with Horizontal bar + gear still selected. The confirmed capture is separate from the earlier unsuccessful one-click attempt. |
| Factory preservation | The custom canvas is at `(207,55)` in the 480 × 240 HUD scanout. All active stage captures have zero changed pixels outside that region. Dashboard Off restores complete HUD and cluster images exactly to their pre-test baselines. |
| Cleanup | Both supervisors and receivers exit cleanly with no remaining custom resources. The independent final on/off run waits for and captures the restored receiver output before stopping. All seven receiver firmware input hashes remain unchanged. |

The pixel analysis finds **2,534 complete-frame sample matches across 25 active stages**. Each match connects observed native saved bytes, an accepted wire upload and the full 230 × 36 receiver crop. Expected images use the production renderer and its existing BGRA-to-RGB wire conversion. Reference images are comparison data; the delivered images originate from receiver scanout.

## Actual images and clip

Private evidence is retained at `outputs/horizontal-bar-native-2026-12-11` in the current workspace. Its `presentation` folder contains:

- `horizontal-selected-hud.png`: unedited full 480 × 240 output, initial palette, gear 3 and lit cue.
- `native-shift-cue-3x.gif`: 58 successive captured phases after restart, saved White tach/Red cue/85% brightness; 3× nearest-neighbor enlargement of the native region.
- `native-gears-3x.png`: the nine captured gear states; labels sit outside the enlarged HUD pixels.
- `horizontal-reopened-confirmed-menu.png`: actual native QNX menu showing the retained selection.
- Exact 230 × 36 crops, full cluster captures, settings screenshots, and final restored HUD/cluster images.

GIF color conversion was checked pixel-for-pixel. Playback illustrates recorded scanout samples; it does not measure display refresh or vehicle latency. Native menu captures retain the existing lab's lower-edge rendering artifacts.

## What actually executed

The native menu uses the production callbacks inside an **offline rehearsal library**. Its additions observe real saved bytes, request initial focus through the native framework, and trigger one guest HMI application restart after Dashboard Off. Controller actions change settings; no direct action callbacks or guest preference-file seeding are used. The library is not a deployment artifact.

The production worker/supervisor source runs as host builds, with controlled RPM, the existing diagnostic gear decoder, and simulated factory ownership. Only complete rounds of observed native preference bytes are mirrored into the private host worker directory. The receiver's function-processor and graphics-processor firmware execute unchanged under the retained custom QEMU/HMIEmu setup.

Receiver HMIEmu is based on `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`, with its retained graphics-emulation correction for destination-pipe clear rectangles in `vivgl.py` and `vivrender.py`. Native head-unit emulation uses the retained exported source tree, ANGLE/shader adaptations, controller bridge and isolated writable storage. That export has no Git metadata; exact source and executable hashes are recorded. These accommodations are not receiver firmware changes or new drawing interfaces.

## Preserved failures and test corrections

1. Initial launch arguments and the retained linker container's workspace mount needed local corrections before the native menu ran. Shared original wrappers and inputs were preserved.
2. A separate startup entry helper conflicted with the native focus event. That run was stopped cleanly; subsequent input had one owner.
3. An early comparison helper treated BGRA bytes as RGB. Correcting the reference conversion produced exact matches; the production renderer did not change.
4. The first main pass stopped after saving 85% brightness because its test incorrectly required a parent-page label on a deeper page. The assertion now uses the observed saved style. Native controls reset values before the repeat; the failed prefix is archived separately.
5. The repeat's final one-click reopening assumption reached Home. Controller input through My Vehicle confirmed reentry and retained settings. The original timeout, cleanup and last scanout are retained. That last scanout had not refreshed after teardown; it is not represented as proof of visible cleanup. The separate final on/off run supplies that proof with matching firmware and binaries.

The revised navigation sequence was exercised through ordinary controller input, but the entire revised long sequence was not rerun unattended. Functional verification and unattended harness completion remain separate claims.

## Reproduction and remaining limits

The source tools are `tools/v22_menu_hud/run.py --horizontal`, `horizontal_steps.py`, `horizontal_expected.cpp`, `analyze_horizontal.py`, and `export_horizontal.py`. `--horizontal-completion` performs the bounded saved-state on/off confirmation; `finalize_horizontal.py` verifies this specific assisted evidence chain while retaining the failed automation status. `tools/horizontal_menu_rehearsal.cpp` selects style 9 for the existing restart observer. Exact build/launch commands, manifests, native input records, saved-byte observations, requests/replies and raw captures remain private. [Sanitized evidence](evidence/horizontal-bar-emulator-20261211.json) records the identities and measured outcomes.

No target worker was executed on QNX in this run, no full head-unit power cycle or physical car behavior was tested, and no installation or publication occurred. Physical deployment still requires reconciling the candidate with current stabilization work and qualifying a matched update/rollback that handles saved style 9. This follow-up changes test tools and documentation, not production drawing or menu logic.
