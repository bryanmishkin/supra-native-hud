# Repeated full-area updates and cleanup — 2 December 2026

## Accepted emulator result

`outputs/v3-double-recreate-2026-12-02` passes **32 consecutive, distinct 408×132 frames** through the actual paired008 HUD scene. Every53,856-pixel crop at(36,54) equals its generated source exactly. The fixture changes simulated RPM and frame number on every update. Both complete displays return pixel-exactly to baseline after cleanup. Private buffer owners and GPU-use references are released before the final STOP. All eight pinned original/isolated firmware and asset image hashes are unchanged.

This satisfies the controlled-emulator repeated-update and cleanup test. It **does not prove a stock external binding or a deployable car implementation**. The harness supplies pixels and invokes existing native functions through the emulator debugger. It changes no firmware instructions or image files. V1/V2 software and the physical receiver are untouched.

The run is deliberately paced at approximately one update per second. It is not a maximum-rate benchmark or a proof covering every hardware-presented frame. The lossless WebP replay contains the32 actual full scene captures, displayed at one second per capture; it is not a separate UI mockup.

## Working sequence

1. Select factory TestBmp5c once. Retain its bitmap and native image wrapper, and acquire a second408×132 factory bitmap through the native provider. Supply custom pixels to these two independently owned bitmap buffers.
2. Perform all application-memory mutations and calls at the verified TestBmp callback at0x297fe2. Validate the executing008 instructions, widget identity and bitmap allocation identity. Save/restore the exposed register packet and CPSR around each controlled call. Select the native graphics context using0x19fb74 before graphics operations.
3. Retain a private shared-pointer owner and one private GPU-use reference for each buffer. The visible image has an additional native use; the inactive image has exactly the single private use.
4. For each new frame, verify the target wrapper is not the visible property value and its GPU-use count is1. Release **only that inactive GPU resource**, update/read back its CPU pixels, then recreate its GPU resource. The native bitmap and wrapper remain allocated.
5. Invalidate the render target through0x19fcfc, assign the prepared inactive wrapper to the image property with the native shared-pointer assignment, and run the normal property preparation check. Resume the existing scene. Compare its complete408×132 output to the source before proceeding.
6. Alternate the two buffers for32 distinct frames, with no focus operations, TestBmp selector changes or intermediate STOP.
7. Restore the initial image property, allow the scene to settle, release the two private GPU-use references and private shared-pointer owners, free the scratch ownership storage, and restore the original bitmap's CPU pixels. Final STOP clears the scene; compare both complete display captures to baseline.

The wire record contains exactly three diagnostic operations: setup STOP, one5c START, and final STOP. The update loop itself uses no diagnostic STOP or selector cycling. The actual GPU resources are recreated; this is **not** a claim that their lifetimes persist across all frames. Handle values can be reused by the allocator.

## What failed before this pass

- `v3-scheduled-updates-2026-12-02`: moving all pixel access into a verified widget callback did not resolve the second in-place GPU upload timeout.
- `v3-context-updates-2026-12-02`: selecting the native graphics context as well did not resolve that timeout.
- `v3-double-buffer-2026-12-02`: two retained buffers with direct in-place GPU uploads produced three consecutive exact frames, then timed out on the next upload. Native use counts confirmed writes targeted the inactive image. This run is not accepted.
- `v3-double-recreate-2026-12-02`: replacing the inactive GPU resource before each swap avoids the observed stall and passes32/32 exact distinct frames plus resource/display cleanup.

These results do not establish the underlying cause of the direct-upload timeout. The accepted algorithm avoids that failing operation on previously rendered resources. Historical failed runs and their cleanup errors are retained as failed evidence, not folded into the success count.

## Reproduction and checks

Research sources are under `tools/emulator_picture_selection_008/testbmp-persistent/`:

- `scheduled_probe.py` / `run_scheduled.py`: verified task-boundary experiment.
- `context_probe.py` / `run_context.py`: native graphics-context experiment.
- `double_probe.py` / `run_double.py`: direct-upload double-buffer experiment.
- `double_recreate_probe.py` / `run_double_recreate.py`: accepted inactive-GPU-recreation experiment.
- `analyze_double.py`: independent screenshot, uniqueness, buffer-state, cleanup, wire-sequence and image-hash checks.

From the parent workspace, create a fresh experiment directory containing `work/supra-mid`, copied from `outputs/hud-full-emulator-008/supra-mid` without generated `run/` or `out/` directories. Use the existing private emulator dependencies and pinned manifest. Then:

```sh
TESTBMP_SETTLE_SECONDS=95 work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-persistent/run_double_recreate.py --workspace . --experiment outputs/double-recreate-new
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-persistent/analyze_double.py --experiment outputs/double-recreate-new --original outputs/hud-full-emulator-008/supra-mid --manifest outputs/v3-testbmp-runtime-h-2026-12-02/asset-substitution.json
```

The accepted report requires32 exact, distinct images in order, two distinct bitmap/wrapper allocations, inactive-buffer use-count checks for every frame, explicit owned-resource release, zero changed cleanup pixels on both displays, unchanged hashes, no errors, and the exact setup/start/final-stop sequence. A successful native return or a screenshot matching the already-visible frame is insufficient.

## Remaining implementation boundary

The missing production piece is still a supported external operation that supplies and selects custom full-area content, or an explicitly authorized runtime integration that performs the demonstrated native sequence. No such integration is installed or claimed. Factory warning/navigation arbitration, maximum refresh rate, long-duration resource behavior, and physical-display acceptance remain separate tests. A successful V2 handoff does not establish TestBmp arbitration. This result does not authorize or require receiver firmware modification.

## Saved evidence

[Private Drive archive](https://drive.google.com/file/d/1BstgpM-vGOrodV1rsjPw3e_-Rq12HoP7/view): `v3-double-buffer-success-2026-12-02.zip`,3,713,465 bytes; SHA256 `1d509dcaf1e5ae76fdc55192a7d03688c76a594440361b5208dbb9c010301997`. Includes all four comparison runs, successful32-frame captures, lossless replay, analyses, native-call logs and research sources. Firmware images are excluded.
