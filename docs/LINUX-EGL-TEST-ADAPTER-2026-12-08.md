# Linux EGL adapter for paired receiver tests

The opt-in Linux EGL adapter enabled HMIEmu's existing OpenGL renderer to complete the paired 008 receiver tests on 8 December 2026. Ten generated-surface parity cases passed before the receiver positive control and configurable-metric replay. The [recorded parity result](evidence/linux-egl-parity-20261208.json) contains the exact expected and observed pixel hashes for every case.

The adapter changes host context creation in `hmiemu/run/vivgl.py` and adds `hmiemu/run/egl_context.py`. Shader translation, GL drawing operations, texture handling and receiver ingress continue through the existing implementation. No receiver firmware, prepared image, native application logic or worker handoff guard is changed by this adapter.

## Source identity, patch order and attribution

Use HMIEmu commit `4323d0bd9c0cc57b5239618a5ed2f24f325939c6` and apply these patches in order:

1. [Existing Vivante destination-clear correction](../tools/emulator-patches/vivante-destination-clear.patch). This fixes destination multi-pipe clear coverage and includes its own regression tests.
2. [Linux EGL context adapter](../tools/emulator-patches/linux-egl-context.patch). This adds the explicit Linux context option; it does not include or replace the destination-clear correction.

The EGL patch SHA-256 used for the recorded tests is `10f34e8bf26917d17b4bcc098a0c11baaae965f2a3490004599557cc7b30b128`.

The patch includes context from [HMIEmu](https://github.com/st1ng/HMIEmu), licensed under the [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0). Its original LICENSE and NOTICE apply; the patch does not relicense upstream source.

Required Notice: Copyright HMIEmu contributors

## Context and host requirements

The Linux branch requires `HMIEMU_HOST_EGL=1`. Without that opt-in, the existing context selection remains in effect. The adapter loads `libEGL.so.1` and `libOpenGL.so.0`, selects Mesa's surfaceless EGL platform, creates a 1 × 1 pbuffer and requests an OpenGL 4.1 core context. It does not open an X11 or Wayland display connection.

The recorded host reported:

| Interface | Observed value |
| --- | --- |
| EGL | 1.5 |
| OpenGL | 4.5 Core Profile, Mesa 25.0.7-2+deb13u1 |
| Renderer | llvmpipe, LLVM 19.1.7, 256 bits |
| Renderer selection | `LIBGL_ALWAYS_SOFTWARE=1` |

These are observations from the test host, not minimum package-version requirements or a claim of dedicated GPU execution. The parity runner requires Python, NumPy, the two patched HMIEmu renderer modules and the added EGL module. Firmware is unnecessary for the generated-surface checks.

## Apply and check generated surfaces

Start with a clean checkout at the pinned revision. Set the two checkout paths for the local workspace:

```sh
HUD_REPO=/path/to/supra-native-hud
HMIEMU_CHECKOUT=/path/to/HMIEmu

test "$(git -C "$HMIEMU_CHECKOUT" rev-parse HEAD)" = \
  4323d0bd9c0cc57b5239618a5ed2f24f325939c6

git -C "$HMIEMU_CHECKOUT" apply --check \
  "$HUD_REPO/tools/emulator-patches/vivante-destination-clear.patch"
git -C "$HMIEMU_CHECKOUT" apply \
  "$HUD_REPO/tools/emulator-patches/vivante-destination-clear.patch"
git -C "$HMIEMU_CHECKOUT" apply --check \
  "$HUD_REPO/tools/emulator-patches/linux-egl-context.patch"
git -C "$HMIEMU_CHECKOUT" apply \
  "$HUD_REPO/tools/emulator-patches/linux-egl-context.patch"

python3 "$HUD_REPO/tools/emulator-patches/test_linux_egl_parity.py" \
  --hmiemu-root "$HMIEMU_CHECKOUT" \
  --output new-linux-egl-parity.json
```

The [portable parity runner](../tools/emulator-patches/test_linux_egl_parity.py) enables the two environment variables for its own process and refuses to overwrite an existing result file. For an existing bounded receiver procedure, explicitly set `HMIEMU_HOST_EGL=1` and `LIBGL_ALWAYS_SOFTWARE=1` in that procedure's environment. Keep receiver experiments serial and retain their normal ownership, readiness and cleanup checks.

The public runner parameterizes the paths used by the recorded lab runner. The fixtures and comparisons are the same ten cases; packaging the portable CLI did not add a new parity or receiver execution.

## Recorded validation

The [parity JSON](evidence/linux-egl-parity-20261208.json) preserves all ten passing outcomes and both hashes for each 16 × 64 RGBA surface:

| Generated cases | Count | Result |
| --- | ---: | --- |
| Single-pipe clear with transparent, white, opaque colored and translucent colored inputs | 4 | Exact RGBA equality with NumPy |
| Two-pipe destination rectangles with the same four colors | 4 | Exact RGBA equality with NumPy |
| Patterned RGBA copy to display and internal texture destinations | 2 | Exact RGBA equality with NumPy |

The clear cases also set a partial color mask before resolve, checking that the existing clear operation restores the required write mask. These controls validate the exercised context and surface operations. They do not cover every shader or substitute for receiver integration.

The subsequent receiver runs used the retained prepared 008 baseline, including its existing documented setup accommodations:

| Integration observation | Recorded result |
| --- | --- |
| Original NumPy-fallback control | 85 submissions and 362 successful replies; visual cleanup failed because the renderer still displayed earlier frames |
| EGL stock positive control | 85 submissions and 362 successful replies; all 11 saved metric frames matched their source pixels on both displays |
| EGL stock cleanup | Zero changed pixels on both complete displays; all eight prepared runtime images matched their retained identities; no queued GPU chunks remained |
| Final configurable-metric replay | All 39 complete 230 × 36 HUD frames matched their generated source pixels; 179 successful protocol transactions |
| Candidate cleanup and readiness | Both full displays restored exactly; all eight runtime images unchanged; fresh factory baseline matched six consecutive samples and remained exact through an additional 15-second wait |

The first failure is retained in the [renderer-lag audit](evidence/receiver-stock-render-lag-20261208.json). Thirty-six unprocessed GPU chunks remained at the end of that run. Its cleanup capture contained an earlier submitted metric frame, so successful replies were insufficient evidence of current rendering.

The retained Mac factory images and Linux EGL factory images were not byte-identical: the observed differences were bounded by two channel levels. Their exact cause was not isolated. Candidate readiness therefore used the independently established same-host positive-control reference; candidate frame matching and within-run full-display cleanup remained exact comparisons. No existing worker reference guard was changed.

## Limits

The demonstrated route is normal external Guidance ingress to the retained receiver application. The metric replay uses synthetic formatter inputs and generated bitmap frames. It does not establish live DME or DID availability, native menu acquisition, QNX worker execution, complete worker handoff, physical HUD latency or vehicle acceptance.

Original firmware, profiles, native libraries, raw captures, complete receiver screenshots and the private run-orchestration workspace remain outside public Git. The main metric report includes only sanitized crops of our synthetic bitmap content. The committed patch, generated-fixture runner and sanitized parity hashes contain none of the private input bytes.
