# Parked Supra session results — 30 November 2026

## Session and preservation

The owner connected the Mac to the parked Supra outdoors with the engine running. The live interface, route, head-unit identity, and receiver identity were captured; the receiver matched the pinned revision 008 identity. The exact private machine captures, request journals, helper copies, photographs, and hashes are retained in session `car-baseline-2026-11-30-103955`. Its archive manifest verifies every included file (668 entries; no missing or mismatched hashes).

V1 was healthy and updating before the work. All 15 installed-file comparisons passed at baseline and after the drawing batch. V1 was paused cooperatively, then the owner performed a normal iDrive restart. Return verification passed all 15 hashes, healthy worker state, advancing heartbeat, and advancing RPM/frame samples. V1 was left running. No installed V1 executable or configuration was changed, and no V2 candidate was executed.

The first pause attempt stopped before sending a stop because the helper incorrectly expected `resident.status` to exist while the resident was running. The resident writes that file at terminal exit. The helper now treats only a successfully proven absent file as pre-stop status; an existing unreadable file remains a hard failure. The corrected helper and regressions are included in the source.

## Receiver and ordinary telemetry

- Receiver ECU 0x60 identity and SWFL 5FFB–5FFE revision 8.0.0 matched the pinned runner hash. HU ECU 0x63 returned positive F101 inventory; F197/F187/F189 returned NRC 0x31.
- An ordinary read of `22 D0 31` returned `62 D0 31 FF 00`. D031 is available through the ordinary read path. The two bytes have no validated semantics; selected manual gear and recommended gear are still uncorrelated.
- DME support pages 00/20/40/60/80/A0 were read in order with continuation gated by each support bitmap. The parked sample returned RPM 663.5 rpm, coolant 96 °C, road speed 0 km/h, oil temperature 103 °C, module voltage 14.840 V, and barometric pressure 99 kPa. PID A4 was not advertised or queried. These establish ordinary read availability in this parked sample, not calibration or driving behavior.
- The owner reported neutral, no recommended gear display, no warning/overlay before drawing, and estimated HUD brightness at 66–75%; exact brightness and HUD mode remain unknown.

## Live factory TestBmp patterns

After the read-only baseline, the owner explicitly authorized the prepared A102 RGB, grid, and measurement patterns. Each used the pinned receiver identity, pre-stop acknowledgement, start acknowledgement, bounded 30-second viewing window, and cleanup stop acknowledgement. The grid viewing window was repeated once after the first view was missed. No unlock, coding, firmware change, custom upload, or V2 execution occurred.

The owner and photographs confirm a broad RGB rectangle, a rectangular grid with three circles, and a five-row / thirteen-column measurement pattern on the windshield. The owner confirmed the patterns disappeared and both displays were normal after cleanup. The images are qualitative: they do not calibrate absolute physical pixels or prove display behavior while a warning is active.

This is direct evidence that the factory test routines can render larger fixed patterns on the installed revision 008 vehicle. The 408×132 dimensions are grounded in the firmware scene/resource trace; the photos do not prove a contiguous arbitrary framebuffer, arbitrary custom-pixel upload, independent custom-resource ownership, a full-width custom canvas, or safe coexistence with live warnings.

## Separate offline uploaded-package lead

An offline execution harness for Receiver004 parsed a synthetic CE51 package, decompressed its 408×132 RGBA pixels exactly, resolved the named asset through the native provider, and removed the registration so the next lookup was missing. The harness intercepts allocation, OS, TLS, mutex, and downstream notifications. It proves the internal provider/package path for that older receiver image only. It does not prove that the same path exists unchanged on installed revision 008, that a Supra app can register an independently owned name, or that any package can be uploaded to the receiver over the live interface. The CE51/RGBA files are offline fixtures and are not car payloads.

## Current decision and remaining work

The completed pass answers the baseline and factory-pattern questions. It does not authorize a V2 display trial. Warning arbitration, safe removal of an already-visible custom graphic, independent custom-resource ownership, and custom uploaded-image binding on revision 008 remain unproven. Preserve the V1 running installation while those gates are resolved offline.

Next vehicle work should not repeat the A102 patterns. It should be limited to any remaining read-only correlation needed for actual selected manual gear versus recommended gear, followed by HUD setting / geometry measurements and documented factory navigation, radio, and warning observations. A custom draw remains blocked until the revision-008 ownership and warning-safe withdrawal gates pass, a bounded candidate is independently audited, and that exact parked test is authorized.

## Evidence pointers

- Detailed baseline: private session `PARKED-BASELINE-RESULT-2026-11-30.md`.
- Detailed pattern outcomes: private session `HUD-DIAGNOSTIC-SURFACE-LIVE-2026-11-30.md`.
- Private archive: `car-baseline-2026-11-30-103955`, with `archive-manifest.json`.
- Offline package/provider exploration: private `hud-upload-binding-2026-11-30` directory; it contains analysis fixtures and is not a deployment package.

## Revision-008 source package location

The full Toyota S18T PSdZData archive, `Toyota S18T_PSdZData 4.51.24 Full.7z`, is retained privately in the owner's Google Drive My Drive root (7,816,282,066 bytes; modified 24 November 2026). The ChatGPT Library root separately contains `swfl_00005ffb.008_000_000.decompressed.bin` (1,572,864 bytes). The four individual 5FFB–5FFE revision-008 members have not all been re-listed from the full archive in this verification pass, so only the standalone 5FFB extracted file is individually confirmed here. The exact private file link is kept in the project owner's Drive handoff; access is granted to named collaborators only.

**Subsequent exact-008 recovery:** all four SWFL binaries and XML companions were recovered individually from Drive and decoded in this workspace. The standalone-only statement above describes the earlier verification pass. See [recovery evidence](HUD-008-DRIVE-RECOVERY-AND-EXTERNAL-COMMAND-2026-11-30.md) and [complete performance-image emulation](HUD-008-PERFORMANCE-IMAGE-PROOF-2026-11-30.md). Private firmware links remain in the owner’s handoff.
