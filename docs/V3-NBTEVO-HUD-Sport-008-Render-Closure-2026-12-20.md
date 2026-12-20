# Supra 008 / nbtevo-hud-sport render closure — 20 December 2026

**Later same-day follow-up:** [the missing checkpoints are recovered and the native interprocessor owner is now traced](V3-MOST82-RECEIVER-OWNER-2026-12-20.md). The access-gap account below describes the original run. New native IPC execution supplies no actual MOST82/C05/C04 owner; classification E remains. The modified bridge was not rerun in that follow-up.

**Externally supplied frames from the pinned open-source RLE32 encoder continuously drove the complete 408×132 HUD region in an explicitly modified paired emulator. A stock MOST HUDTerminal path is still not demonstrated.** The overall stock-path decision is **E**, at the receiving endpoint/owner binding; the positive renderer experiment is a **D-type modified-emulator bridge result**. This is not evidence that the stock route is universally absent, nor a deployable V3 package.

The new experiment produced 24 distinct full-area images, 166 matching actual HUD captures, exact four-edge correspondence, the correct newest image after the captured refuel warning, and complete restoration of both displays. It reused the proven native adapter and replaced its external image encoder with the pinned repository's implementation. It did **not** relabel the repository's C05/MOST transport as B00E.

## Evidence and checkpoint access

Labels used below are: **paired-emulator observation**, **static evidence**, **retained historical evidence**, **synthetic fixture**, **inference**, and **unresolved**. Native code executed inside the paired emulator is reported in that context, rather than as physical receiver behavior.

The supplied compatibility report, evidence ZIP, and X58 scene-selector report could not be retrieved from their Library IDs in this session. Local project/download/attachment searches, connected-storage searches, and an inventory of 1,705 ZIP files / 726,465 members did not recover those three exact artifacts. Five unrelated malformed ZIPs are recorded in the search receipt. The vendor-attribution ledger was recovered and read. The source chat's published findings were also available, but not its attachment bytes. **The three unavailable artifacts have not been independently audited here.** Their conclusions in the task are treated as user-provided checkpoint evidence.

Work continued against independently hashed retained inputs and the existing tested adapter. It did not repeat the RLE16 rejection, fixed maneuver selector, numeric upload ordering, or a synthetic MOST destination experiment. This report's fresh GPU evidence stands independently of the unavailable decoder-only evidence bundle.

## Inputs and preservation

| Input | Identity / scope |
| --- | --- |
| Engineering baseline | `d629253413567299cd4ea94ad08f1aa5c4ff5d19`, isolated branch `research/v3-nbtevo-render-20261220` |
| Receiver `swfl_00005ffc` 008 application | SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e` |
| NavNBTEvoController | SHA-256 `71b2813f6ae243f3a01d8b134cc6aaddf47aa32b6b712d1202085d68e246f04a` |
| nbtevo-hud-sport | Clean pinned tree `a952156a4255cc45b859c33d9484ff01d770e33f` |
| Custom Mac QEMU | SHA-256 `5fde3edf1e1956327cf6d98ef955eec0f3c7aae584d4e204f3a6a71c55f1c6ab`, version 11.1.3, custom `minidig` / `minikss` machines present |
| HMIEmu base | `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`; pre-existing renderer/recipe changes preserved and actual file hashes retained |
| Reused native adapter | 6,166 bytes, SHA-256 `93c1c548ed88972ad874f2c454588e2f2ab9a01d02ad3764ae533deeb41a0743` |

The previous Linux/Mach-O incompatibility was an environment mismatch. The retained Mac custom QEMU ran successfully here; no generic upstream QEMU was substituted and no rebuild was necessary. A fresh 120-second boot produced HUD and cluster GPU output, exited cleanly, and left the eight prepared input images and exact application unchanged. The prepared emulator includes its existing kernel/coding/peripheral accommodations; it is not a complete unmodified vehicle environment. Its exposed interfaces include simulated CAN, power, SOME/IP and video, but no established MOST ingress. That recipe inventory is not evidence that physical firmware lacks MOST support.

The bridge ran in another disposable copy, serially after the boot control. No car connection, installation, startup change, physical RAM write, flash, or vendor contact occurred. Original inputs, installed V2, unpublished primary-worktree files, and the separate dual-display/V4 work were preserved.

## Stock endpoint and transport decision

**Retained historical evidence, revalidated without rerunning closed native tests:** the initialized exact-008 service registry agrees with the native platform-2 entries `0101`, `B00E`, `B006`, `B009`, `B00A`, `B011`. The communication audit covers 502 descriptors at GP table `0x490998` and FP table `0x113634c`: 446 receive owners and 56 null receive entries. The side-queue investigation resolves its enumerated callbacks to known check-control text, consumption, no-op or sleep behavior, rather than a bitmap endpoint. These are bounded typed-table and enumerated-service results, not exhaustive transitive coverage of every IPC or driver path.

The original retained MOST registry snapshot was rehashed: `0816d3c7c2e021dceb7071ceac7ee57ce158f930e10bf222891e98bf31270e8e`. Its 112 reconstructed rows contain no drawing FBlock `0x81` or `0x82`. This finite observation does not cover every startup registration or establish universal absence. Historical decoded/synthetic registry fixtures remain separate from original captured registrations.

The exact head-unit HUDTerminal implementation and successful native sender/initializer work do not supply the missing receiver owner. An unproductive exported-symbol lookup in NavNBTEvoController is not used as absence evidence. The necessary chain remains:

`actual MOST 0x82 destination → Supra C05/C04 parser and owner → instance/surface lifecycle → concrete HUD consumer`

No retained constructor, registration, dispatch or initialized owner establishes that chain. Consequently no speculative C05 upload was sent to an unrelated SOME/IP method, no synthetic registry row was published, and F80 handles were not guessed.

| Repository contract (static evidence) | Exact Supra boundary |
| --- | --- |
| `ImageAddBitmap` C05: FBlock 82 / instance 0; BE16 handle, x, y; four control bytes; RLE content | No actual registered receiving C05 handler/owner established |
| Type-83/bit-7 width-height prefix and padding | F80-specific source commentary is not an 008 parser contract |
| Segments up to 438 data bytes, one-based index and total, maximum 255 | No 008 receiving reassembler/completion owner identified |
| Selectable RLE32 channel order; default ABGR32 | ARGB32 selection is freshly verified through the modified bridge below |
| Asynchronous tx1/tx4 field serialization | Retained native factory initialization selects type 4; tx1 equivalence and receiving delivery remain unqualified |
| `ImageGetSize` C04 used as a queue-drain witness | No Supra C04 receiver owner or completion fence demonstrated |
| F80 handles 19/20, 250×116, frame 16 | No Supra constructor/surface mapping; not substituted for TestBmp |
| Host maximum 320×200 | Explicit host-only header change to 408×132 is required for this experiment |

**Bounded closure:** the codec's compatibility does not close stock admission. Neither a receiver rejection nor receiver-wide absence was newly proven, so classification C would overstate the evidence. The unresolved requirement is a real destination/adapter and its instantiated owner, not another successful decoder, sender queue, or selector permutation.

## Implemented experiment and exact modifications

**Paired-emulator observation, explicitly modified application:**

`external original test card → pinned OSS bitmap.c RLE32 → B00E native validation/resource commit → added encoded-frame mailbox → ordinary native render callback/decoder → inactive owned bitmap → TestBmp → fresh HUD GPU resolve`

The host compiles the unmodified pinned `bitmap.c` and `util.c`, with a small wrapper selecting `BMPF_ARGB32`. Raw/TGA/row-split/flag-inversion/literal-only/row-padding options are disabled. The copied `bitmap.h` maximum changes from 320×200 to 408×132; `host-canvas.patch`, compiler invocation, source/binary hashes and notices are retained. This is an explicit change to the host canvas limit, not an assertion that the unmodified default build emits this canvas. The repository's licenses and notices are preserved; the separately licensed plugin was not used.

The sender generates 24 original low-intensity RGB cards with alternating A/B content, a generation marker, a border and four distinct corner blocks. These are externally generated test artwork, not received vehicle telemetry or receiver-generated animation. The existing B00E client supplies them under reused resource IDs `0x01000008` and `0x01000009`. These full-size inputs exceed List's advertised bitmap dimensions and remain emulator research inputs. Native upload validation is retained.

The accepted-resource adapter was reused from the December 4 contention-corrected implementation. It copies admitted encoded data into an owned mailbox, tracks generations/removal, invokes native decoding at `0x257e89` on the normal graphics callback with the required GHS thread context, and replaces the inactive owned bitmap. No convenient synthetic native pointer replaces the actual List owner. The run observes List vtable `0x61a32c` and owner offset `0xcf078`.

The sanitized modification manifest enumerates all eleven changed regions, their lengths, original/replacement hashes and purposes:

| Region | Added behavior |
| --- | --- |
| `0x1de662`, `0x297de2`, `0x297f2a`, `0x297f56` | Extended/initialized TestBmp state |
| `0x607f8c`, `0x607f94` | Native tick and lifecycle-control wrappers, retaining original calls |
| `0x1a9c2e`, `0x1a9ede` | Accepted-resource commit and removal notification into the mailbox |
| `0x1a79b6`, `0x1a7a30` | Original RIC owner constructed in native-heap storage; singleton resolves that real owner |
| `0xb1e200`, 6,166 bytes | Added adapter in the isolated image's unused diagnostic-video region |

The prepared `full.bin` changes from SHA-256 `11070f9efedca6ca8393ae52ea2f5d05cc160a2a48b120ee3d9715b00d087f59` to `43791b71a6863c7e1675a992c592023f512c7f1cf5cba6e3ea2ee74813fe59ba`. OEM byte arrays and modified images are excluded from the distributable evidence archive.

Initial and final external START/STOP select and withdraw TestBmp. There is **no per-frame debugger memory write, injected host call, forced callback, focus cycling, selector cycling or STOP between updates**. QMP is observation-only; its commands are retained. The external-warning control explicitly substitutes one known captured refuel record in the emulated peripheral stream. It is not claimed as a stock head-unit warning command.

## Measured result

| Check | Executed result |
| --- | --- |
| Real GPU output | HUD 480×240; exact 408×132 crop at `(36,54)` to `(444,186)` |
| Original image correspondence | All 24 unique cards matched every RGB pixel; all four edge markers matched |
| Freshness | Selected GPU export timestamp follows the corresponding completed upload; file hashes match the capture receipt |
| Continuous changes | 56 accepted uploads; 166 matching display samples; 31 decoded/displayed generations with latest-frame coalescing during warning |
| Reuse/caching | Both IDs reused with different pixels; identical repeated frame accepted as a new generation |
| Other pixels | Pixels outside the owned rectangle unchanged in normal matching samples; complete cluster unchanged in those samples |
| Sender loss/removal | Stale-source withdrawal, recovery, explicit removal and resource-ID reuse passed |
| Warning priority | 106 warning-active samples; 103 stable complete factory-control matches; custom nodes hidden and render work paused while uploads continued |
| Return after warning | Generation 53 returned, rather than prior displayed generation 27; source sequence 54 / frame 13 / ID `0x01000009`, complete pixels equal received content |
| Cleanup | All 31 decoded images released; encoded mailbox buffer 1 allocated / 1 freed; two owned alternating resources released; original property restored |
| Complete display restoration | Both final complete display images equal their baseline images |
| Process/input preservation | Test processes exited; original hashes unchanged |

The warning-return RGB digest is `8d24bcab752097a10287d92a3d5daa6822c502c21420308c2e8566f78740e8cb`. The source generation was held stable while verifying asynchronous export, and returned pixels differ from the pre-warning frame. `warning-return-02-hud.png` is an actual HUD capture. `expected-*.png` files are input/reference artwork and are explicitly **not** HUD screenshots.

Heap usage was 7,182,928 bytes before activation; 7,912,304 after activation and after streaming; 7,398,888 after cleanup. The owned transient objects were released, but total heap usage did not return to the initial value. The relocated original RIC owner and native caches have application lifetime. No claim of full-heap reclamation or long-duration leak freedom is made.

The producer intentionally updates at roughly 550 ms. ACK-to-first-sampled-image intervals were 229.30–673.90 ms, median 309.92 ms; these include asynchronous GPU export and observer scheduling. They are not native renderer latency, sensor-to-windshield latency, shift-light timing, or a performance benchmark.

Only the established refuel-warning case was exercised. Navigation arbitration and every factory warning were not requalified. The diagnostic rectangle can cover factory speed pixels **inside** its owned region while active; unchanged pixels outside that region and exact restoration do not prove simultaneous ordinary speed coexistence inside it. These qualifications independently prevent presenting this as a deployment candidate.

The peripheral-stream verifier retained two pre-existing CRC/truncation episodes in both original and mediated streams. Substitution quarantined until framing recovered. It verified one complete captured-record replacement, no added CRC failures, no unrelated traffic changes and no pending bytes at exit. The run is not described as globally error-free transport.

## Failed attempts and controls

- `bridge-a` failed at host compilation because the first encoder link omitted `util.c`'s division helpers. Compiler output and input source are retained. No receiver run or admission failure occurred. Linking the pinned original `util.c` resolved it; `bridge-b` completed.
- The runtime restorer refused an existing output directory before mutation; the completed result's hash remained unchanged.
- The historical registry audit initially attempted to parse mixed text as whole-file JSON. It was corrected to parse the existing JSON records without changing the original file; the original snapshot hash is verified. This was an audit-tool parsing error, not receiver behavior.
- The final bridge wrapper additionally writes its compiler command before compilation. Its executed source snapshot is retained separately from this receipt-only final change. The frame auditor's final equivalent pixel-color check is separately revalidated against copies of the successful evidence.

## Reproduction and retained artifacts

New tools are under `tools/v3_nbtevo_render_20261220/`. They reuse the retained external-dashboard, autonomous-native, warning and paired-emulator tooling rather than replacing their ownership checks. Run from the project workspace containing `work/`, `outputs/` and the separately retained exact inputs. Use a new output path for every invocation and run paired experiments serially.

```sh
work/analysis-venv/bin/python work/supra-v3-nbtevo-render-20261220/tools/v3_nbtevo_render_20261220/restore_runtime.py --workspace . --output outputs/v3-nbtevo-render-20261220/runtime-a --seconds 120

# Prepare an isolated copy with the existing accepted adapter (exact build is pinned above).
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/autonomous-native/prepare.py --workspace . --experiment outputs/v3-nbtevo-render-20261220/bridge-b --build outputs/v3-dashboard-contention-2026-12-04/build-b

AUTONATIVE_BUILD="$PWD/outputs/v3-dashboard-contention-2026-12-04/build-b" AUTONATIVE_LINK_PROXY_CONFIG="$PWD/outputs/v3-nbtevo-render-20261220/warning-config-b.json" EXTERNAL_WARNING_CONTROL=1 TESTBMP_SETTLE_SECONDS=95 /usr/bin/caffeinate -i work/analysis-venv/bin/python work/supra-v3-nbtevo-render-20261220/tools/v3_nbtevo_render_20261220/run_bridge.py --workspace . --experiment outputs/v3-nbtevo-render-20261220/bridge-b --source work/nbtevo-hud-sport-20261220

work/analysis-venv/bin/python work/supra-v3-nbtevo-render-20261220/tools/v3_nbtevo_render_20261220/verify_frames.py outputs/v3-nbtevo-render-20261220/bridge-b
```

These are recorded run identities, not instructions to overwrite the completed directories. The warning configuration's arm path must identify the new experiment. The retained captured stimulus is a private prerequisite; its digest and the explicit mediation boundary are preserved. The bundle is intentionally not self-contained firmware or an installation package.

The evidence archive includes source snapshots, compiler logs, exact launch commands, structured acceptance and coverage records, actual before/during/after images, a short sequence assembled from actual HUD images, all patch-region hashes, cleanup checks and an archive-member SHA-256 index. Private firmware, kernel images, SDK material, original vehicle captures and memory dumps stay outside the distributable archive. The GIF is a palette-converted presentation; original PNGs and wire correspondence are authoritative.

## Physical-deployment requirement and stopping decision

The renderer already works when supplied a real native bitmap with correct ownership and invalidation. The demonstrated adapter adds the missing connection from accepted uploaded resources to that consumer, plus generation/lifetime handling and buffer replacement. Existing evidence does not establish a stock external mechanism for those added operations or a supported physical activation/loading method for this adapter.

The specific unresolved stock edge is **a real MOST FBlock 82 destination and receiver C05/C04 owner/consumer binding**. Fresh source/configuration or original registration/receiver dispatch evidence could justify a targeted endpoint experiment; another synthetic destination or encoder demonstration cannot. The inaccessible December 20 bundle is an additional audit gap, not evidence for or against an endpoint.

**Decision E for stock rendering; successful modified-emulator result only. No stock external full-area Supra route has been demonstrated.** This closes the requested renderer portion and identifies the exact remaining boundary without claiming mathematical impossibility or assuming firmware modification would automatically solve deployment. Installed HUD software and the car remain unchanged.
