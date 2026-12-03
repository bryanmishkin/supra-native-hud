# V4 video transport: composition implications for V3

## Finding

V4 provides a reusable continuously changing pixel source and a stock video consumer with alpha blending. It does **not** currently expose a new full-area HUD consumer, arbitrary destination coordinates, or a named-resource admission interface. The video frame is a pixel source; receiver scene geometry determines where it appears.

Reviewed V4 branch `v4-live-navigation` at `80e5637606f24db7a3227c4c9cbd3adf5b9b26ed`, including its latest chat evidence and local retained boot-02 trace. No newer commit was available at review. The stock map replay, host-added full-width underlay, and physical head-unit transport are different evidence boundaries:

- Stock guest replay: externally supplied video pixels rendered in the selected cluster window; 26 changing map frames.
- Full-width underlay: introduced by the host GPU replay before factory drawing, not selected by a stock external command.
- Physical HU-to-receiver video and live CarPlay second-stream negotiation: still unverified in that report.

## New composition experiment

Replayed the pinned original stock GPU commands from boot-02. The unmodified control reproduced both saved `motion-0000` captures with **zero differing pixels**. Then replaced only the existing video texture bytes, retaining the original shader, sampler, geometry, destination, blend state, and factory draw order. No full-width underlay or scene alteration was introduced.

These are **host-side texture probes of the existing stock draw**, not new end-to-end external receiver trials. No debugger, guest code injection, firmware change or vehicle connection was involved. This experiment does not prove that arbitrary headers, frame dimensions or receiver selection commands are accepted.

Bounds below are half-open screenshot coordinates, compared with the transparent-texture control:

| Video texture | Cluster pixels changed | Cluster bounds | HUD pixels changed |
|---|---:|---|---:|
| Original V4 map | 67,548 | x=829–1242, y=125–288 | 0 |
| Fully transparent | 0 | none | 0 |
| Opaque magenta below header row | 90,320 | x=829–1242, y=125–344 | 0 |
| Same color, alpha 128 | 90,196 | x=829–1242, y=125–344 | 0 |
| Color only outside requested 460×237 content rectangle | 766 | x=844–1227, y=343–344 | 0 |

The opaque source exposes a **414×220 bounding rectangle**, taller than the original map's 414×164 changed-pixel rectangle. This is available coverage inside the existing cluster consumer, not an enlarged HUD destination. Not every pixel inside that bounding rectangle is changed: factory drawing remains in place. The outside-request probe produces only a narrow bottom-edge response; it does not turn the unused 864×480 texture area into a second destination.

Alpha 128 matches the weighted combination of opaque and transparent controls within **0.746 of one 8-bit channel level**, with no pixel exceeding one level. This confirms partial-alpha composition in this retained stock draw. It does not establish new-warning priority; the factory scene already contains its warning.

All probes retain the same one video draw, target `0x13fb0000` in this boot, 1280-pixel target stride, 864×480 source texture, texture configuration `0x38f152`, and blend configuration `0x110541`. The latter selects source-alpha / one-minus-source-alpha RGB blending. The draw's destination vertices remain approximately x=829.14–1243.43, y=134.92–355.08 in render-target coordinates; screenshot coordinates have the normal vertical flip. Source texture size and target stride do not set destination extent.

The retained V4 cleanup images were checked again: both full displays match their pre-session baselines exactly. This is verification of retained cleanup evidence, not a newly booted receiver cleanup test.

## What the external interfaces expose

The emulator video adapter accepts frame dimensions, sequence, fragment offset and BGRA pixel bytes, reconstructs one current frame, and writes the emulated IPU capture input. Those datagram dimensions describe the input buffer; they are not composition coordinates. The picture header includes display identity and frame identity. B009 reports receiver-selected display, dimensions and scale, with a switch-complete acknowledgement. The existing V3 audit has already tested its single method and video destination headers; those permutations were not repeated.

The reviewed stock consumer provides:

- Continuous pixel replacement within its selected surface.
- Per-pixel transparency and partial-alpha composition.
- Arbitrary source-side composition of several performance widgets into one frame.
- Existing factory geometry, foreground drawing and withdrawal lifecycle.

The reviewed evidence does **not** expose sender-controlled destination x/y, z-order, independent concurrent video layers, or a new HUD image consumer. The adapter's single newest-frame buffer is not a multi-layer scene API. Physical transport may have further behavior; these findings do not establish its complete capabilities.

## V3 decision

Reuse V4's source-frame production, sequencing and alpha-capable composition if a stock HUD video consumer can be activated. These solve dynamic pixels, not destination binding. A performance dashboard can also be composed inside V4's existing cluster window, but that is not the requested 408×132 windshield result.

The remaining useful evidence would be a stock registration/caller or a receiver-originated B009 selection for a HUD video consumer, with its actual scene geometry. Related BMW firmware in Track A can supply new comparative evidence. The V4 breakthrough alone does not justify repeating rejected selector/header permutations or claiming full-area V3 installation readiness.

## Reproduction and preservation

`tools/v3_evidence_audit/audit_v4_video_composition.py` takes `--renderer`, `--run`, and `--out`. It enforces the boot-02 trace SHA256, matches the unmodified display captures, checks identical draw geometry across probes, verifies alpha blending, and verifies retained cleanup. It seeds the prior factory drawing before the target interval; an initial skip-only seed failed HUD matching by 2,595 pixels and was rejected rather than used as a baseline.

Private evidence: `outputs/v3-v4-composition-2026-12-02/`, with full-display PNGs and `composition.json`. Original firmware, installed V1/V2, and the physical car remain unchanged. This work needs no Docker restart or car session.
