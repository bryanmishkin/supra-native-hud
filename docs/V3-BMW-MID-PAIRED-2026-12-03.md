# Exact BMW Mid paired execution

Update: [capture activation, repeated custom HUD pixels and exact Supra comparison](V3-MID-CAPTURE-AND-HUD-2026-12-03.md) now resolve the capture boundary under an explicit diagnostic configuration. The two original trials below remain historical evidence.

Two debugger-free paired-emulator trials reached a real stock DisplaySink request: selection 1, 460 × 237, scale 1. Both accepted their external Guidance graph and acknowledged resource removal; a subsequent resource check returned absent. Neither demonstrated external pixels on the HUD or cluster. This advances the earlier Mid reference finding of no sink notification, but does not establish a deployable full-area path.

## Inputs and execution

Exact retained components: 3317 005_012_004, 3318 005_012_002, 3319 and 331A 005_012_001, 331B 005_012_000. Inputs were staged separately to prevent automatic selection of newer versions. Host QEMU 11.1.3 ran both processors; Docker was unnecessary. The upstream Mid setup applies its two documented kernel hardware-compatibility patches to an isolated runtime copy. This is not a claim of byte-for-byte unmodified emulator execution; original firmware, installed V1/V2 and the vehicle were not modified.

The default Mid recipe omits the video inlet. Both trials explicitly supplied MINIDIG_CAPTURE and MINIDIG_CAPLIVE, feeding the existing modeled camera interface from a local file. This represents a hardware-input fixture, not proof that Ethernet alone transports pixels from the real head unit. No debugger, internal function calls, diagnostic pattern selection or injected receiver application was used.

| Trial | External operation | Replies | Sink | Cleanup |
|---|---|---:|---|---|
| 1 | Existing factory route template, detailed models bound to type-2 resource | 109 successful | Cluster 460×237 | Removed; absent; process exit 0 |
| 2 | Existing close-maneuver graph, exact allocation validated by shared PiP code | 21 successful | Cluster 460×237 | Removed; absent; process exit 0 |

Both trials supplied normal ignition, speed and engine CAN through the emulator port. Speed updated visibly; the tach remained READY. Trial 1 supplied changing HUD-plane frames; trial 2 supplied changing cluster-plane frames. The graphs produced factory navigation artwork, not our supplied colored cards. Both source scripts and all reports/screenshots are retained privately under `outputs/v3-bmw-mid-paired-2026-12-03/trial1` and `trial2`.

## Reproducible limitation

The recorded IPU1 configuration writes never set camera-enable bit 0 or capture-channel-enable bit 0. Those are the existing emulator model's prerequisites for consuming the supplied file. Thus file delivery to the host does not establish delivery to receiver memory. All eight HUD captures were 800×480 and entirely black, including baseline and cleanup. No sustained frame-rate, warning coexistence or full-area acceptance is claimed.

Related High firmware documentation identifies an additional hardware-layout prerequisite for capture and a separate coding bit for HUD navigation. These are leads to trace in exact Mid, not addresses or values to transplant: Mid has different boot metadata, coding and remote-projector context. Its supplied remote-projector blocks are stand-ins. Static names alone do not establish external accessibility.

Next decisive boundary: trace Mid's native capture-start condition and its boot/device configuration, then establish the stock HUD-navigation setting producer. A positive-control camera transfer is required before interpreting further blank outputs. Do not repeat numeric upload ordering or selector permutations as a substitute. Coordinate surface analysis with V4; its current result is cluster texture delivery, not HUD delivery.

## Integrity and reproduction

Eight protected Supra emulator original hashes were rechecked and matched. No car connection was made. Reproduction scripts live in `tools/bmw_mid_emulator/`; run only from the workspace root after the isolated exact Mid setup. They intentionally target loopback ports announced by their own emulator process. They are bounded research fixtures, not vehicle installers. An exception ends the isolated emulator; cleanup acknowledgments are reported only when actually observed. The private evidence includes setup, full transaction responses, emulator logs, source scripts and screenshots. Raw firmware and factory templates remain outside Git.
