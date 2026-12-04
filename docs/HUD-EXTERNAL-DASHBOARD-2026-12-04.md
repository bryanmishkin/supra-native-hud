# Externally driven full-area dashboard — 4 December 2026

Follow-up: [pending cleanup under contention and exact warning-frame correspondence](HUD-DASHBOARD-CONTENTION-2026-12-04.md). The original runs below verified uncontended cleanup; they did not establish behavior when removal or STOP encountered a held mailbox lock. The follow-up reproduces and fixes those failures, and identifies the exact uploaded frame returned after the warning.

Saved: [verified GitHub and private Drive recovery](HUD-EXTERNAL-DASHBOARD-BACKUP-2026-12-04.md).

**Passed in an explicitly modified Supra008 emulator application.** A sender outside the receiver uploaded our performance-dashboard artwork through B00E. The native render task autonomously decoded, replaced and displayed it across408×132, without per-frame debugger calls/writes, forced callbacks, focus changes or STOP cycling. This combines the previously separate external-upload and autonomous-rendering results; it is not another internally generated animation.

The physical receiver, original firmware inputs, installed V1/V2, existing V2 installation kit and V4 were not changed. **No stock binding, supported volatile loader or deployable car package is established.** The earlier stock-interface coverage conclusions remain in force.

## Measured acceptance

Private evidence root: `outputs/v3-external-dashboard-2026-12-03/`. Successful paired runs were serial: `run-g` and `run-h`. The dated directory preserves the start of this work; final execution completed4December. Each ran from a fresh copy of the eight hash-pinned emulator inputs.

| Check | Run G | Run H, with captured refuel warning |
|---|---:|---:|
| Accepted external uploads |28 |93 |
| Distinct dashboard images exactly matched |24/24 |24/24 |
| Actual full408×132 matching screenshots |143 |311 |
| Native decoded/displayed generations |28 |70 |
| Temporary decoded bitmaps released |28 |70 |
| Encoded mailbox buffers allocated/released |1/1 |1/1 |
| Owned alternate bitmap resources acquired/released |2/2 |2/2 |
| Busy-source drops / native render errors |0/0 |0/0 |
| Complete HUD and cluster restored after stale/removal/STOP |Yes |Yes |

The sender alternated IDs`0x01000008/09`, repeatedly replacing different pixels under the same ID. The first sequence contains24 distinct images plus an identical repeat of frame23. That repeat increments generation and is decoded again, so unchanged pixels are not mistaken for absent input. Later controls cover sender silence, recovery, native removal and reuse of removed IDs.

The whole408×132 crop at`(36,54)..(444,186)` in the480×240 HUD PNG matches the decoded external upload, byte-for-byte in RGB. Matching dashboard screenshots also preserve every HUD pixel outside that rectangle and the complete1280×480 cluster. Warning screenshots are checked separately against the established factory control, not classified as unchanged dashboard screenshots.

This is a correctness sequence, not a maximum-refresh benchmark: the sender waits550ms between upload completions, with roughly570ms between first-sequence uploads including encoding/transport. ACK-to-first-sampled-matching-PNG was251–675ms (median321ms) inG and247–643ms (median309ms) inH. These measurements include asynchronous GPU export and observer delay; they are **not** native draw latency, vehicle telemetry latency or a qualified shift-light response time. No30/60fps claim is made.

## External source and lifetime contract

The actual paired transport is loopback SOME/IP B00E. Method1 creates the ordinary List application handle100 using the retained known-working request; method3 uploads bitmap resources, method8 removes them and method2 verifies absence. No method4/focus request is sent. The factory-prebound List owner is not globally disposed at cleanup.

Native request handling at`0x1a9be3` retains its existing application/resource validation and converter. The added callback intercepts the successful commit call at`0x1a9c2e`, calls the original`0x2b9f89` first, and admits only its successful bitmap result for the two experiment IDs under the actual List vtable`0x61a32c`. It retrieves the resource through the real controller at application`+0x114` and lookup`0x2beec9`.

The verified native record carries kind1 at`+4`, variant2 at`+0xc`, width/height at`+0x14`, encoded length/capacity at`+0x18/+0x1c`, and inline encoded bytes at`+0x20`. Width/height are408/132. The callback requires the expected dimensions, bounded length, valid complete RLE runs/literals and exact zero padding. Existing native owner/handle rejection remains intact. **408×132 exceeds List's advertised128×128 bitmap dimensions: these are emulator research inputs, not an approved vehicle protocol.** B006 was not substituted for the demonstrated B00E sender.

The callback immediately copies accepted encoded data into its own81,920-byte native allocation. It retains no native resource pointer for subsequent decoding. A monotonic generation increments for every accepted publication, including identical bytes; removal of the currently published app/ID invalidates it. A nonblocking atomic lock protects publication/consumption. Busy uploads would be counted and skipped by this research adapter; none occurred in either run. This is a latest-frame mailbox, not a lossless queue. During the warningH accepted newer inputs without rendering them;93 accepted generations produced70 displayed generations, as expected for latest-frame handoff.

The source callback and renderer use different native GHS contexts, observed as`0x14bb8000` and`0x0b928000`. Entry trampolines capture each task's r4 and restore it for native calls. Pixel decoding is additional adapter behavior: on the normal render tick it calls the existing decoder`0x257e89` on owned encoded bytes, verifies the returned bitmap dimensions/pixel pointer, copies BGRA→RGBA into the inactive owned bitmap, and destroys the temporary native bitmap through`0x2976a1`, including its native pixel-release callback. The numeric upload record itself is never treated as a live GPU bitmap.

## Exact modified-application architecture

The original full-area rendering work supplies the real graphics context, original TestBmp callback/control lifecycle, inactive-buffer GPU destruction/recreation, shared ownership, property replacement, invalidation and cleanup. Original5c image pixels remain untouched. Independently owned5d/5f decoded allocations supply the two alternate buffers after native provider-cache detachment; the original asset package bytes remain unchanged.

Writable storage was the substantive missing implementation detail. The first attempt put a writable mailbox beside executable code in a replaced diagnostic-video region. The actual SomeIPWorker faulted at its first write. That failed result is retained, not presented as successful admission.

The working copy instead allocates1,694,752 bytes in the existing native HMI allocator and invokes the original RIC owner constructor`0x1a75e1` in that storage: original owner size`0x19dba8` plus120 bytes of adapter metadata. The original singleton location`0x2054718` publishes the resulting pointer; the native singleton getter is changed accordingly. Native service and application constructors still create and bind the original owners. InG the actual parent was`0x011529e8`, List application`0x01221a60` (parent`+0xcf078`), vtable`0x61a32c` and controller`0x01221cd8`. Runtime snapshots confirm these relationships. This is explicit owner relocation in the modified application, **not** a fabricated permissive owner or proof of external stock admission.

Private `owner-and-decoder-native.txt` and `owner-evidence.json` retain constructor, getter, allocation and destructor evidence. The image has two exact32-bit literals for the old singleton (`0x1a7a10/0x1a7a34`); that bounded literal check is not a claim covering every possible computed reference. The paired boot and admitted B00E traffic establish the tested initialization path.

`build-final/patches.json` records original/replacement bytes, addresses, inputs, compiler invocation and all11 modified regions. It extends TestBmp allocation/zeroing, replaces its tick/control entries, wraps accepted upload/removal, relocates RIC construction/getter, and places5,318 bytes of adapter code at`0xb1e200` in an unused diagnostic-video region. No dashboard pixels are embedded there. Component SHA256:

`1ea86cb74b0a4c258361cfbe5a418e8fddbc79a794875e68e0b521a25606717a`

The final build's component bytes are identical to tested buildE; the final builder only corrects manifest descriptions. Original008 input SHA256:

`4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`

This is the demonstrated change, not a claimed theoretical minimum. The relocated native owner and120-byte mailbox metadata live until emulator application exit. STOP releases transient encoded/pixel/GPU ownership but does not undo the application modification or free its lifetime owner.

## Lifecycle, warning and memory evidence

The mailbox expires after120 ordinary widget callbacks without a new accepted input. This is a tick-based policy, not a guaranteed number of wall-clock seconds. It hides custom nodes; a new valid frame resumes automatically. Native removal hides the display without reusing a stale native resource pointer. One initial START5c selects the full-area consumer; there are no intervening START/STOP/selector changes. Final STOP restores the original property and releases component-owned resources. Read-only QMP snapshots collect evidence; no debugger is attached and no QMP memory-write or call command is used.

RunH reuses exactly the previously captured refuel/CheckControl peripheral stimulus. Independent stream audit proves one exact recorded replacement, valid CRCs and unchanged remaining traffic. Across89 observed warning-active samples, both custom nodes were hidden and the render count stayed28 while accepted uploads increased28→52. All86 stable warning samples match the complete factory-control HUD and cluster. The newest available dashboard input resumes afterward without scene reconstruction or focus cycling. This qualifies **that recorded refuel control only**, not every factory warning, navigation/radio interaction or physical warning timing. Native state and asynchronous PNG exports are separate observations; export timestamps are retained.

Both runs have equal HMI in-use bytes immediately after initial activation and after the24-image sequence (G7,912,272; H7,912,048). Native original5c pixel bytes remain identical across started/after-stream/cleared snapshots, and the final property points back to the original wrapper. All temporary decoder allocations balance, both private GPU/pixel owners release and encoded mailbox storage is zeroed/freed. Whole-heap return to the pre-activation number is not claimed: first activation retains native asset/cache allocations, and the relocated RIC owner is application-lifetime storage. Snapshots are non-atomic HMI-only observations, not a long-duration or total GPU/device-memory endurance qualification.

## Controls and failed attempts retained

| Attempt | Actual boundary/result |
|---|---|
| A | Observer searched for TestBmp state before START constructed it; no upload proof. |
| B | Interpolated artwork produced larger encoded messages; native endpoint returned error9. Validation was not weakened. |
| C/D | Smaller input reached the callback; mailbox writes in read-only code storage failed. D preserved native exception PC`0xb1e298`. |
| E/F | Native owner relocation through a different allocator booted, but the observer's HMI physical-memory mapping did not cover that heap. No fabricated decoded state or rendering claim. |
| G/H | Original owner constructed in HMI native-heap storage; external source, autonomous rendering and lifecycle passed. |

Compiled callback controls also pass: valid input, identical repeat, malformed RLE, wrong dimensions, removal, reuse and unchanged wrong-handle error`0x21`. These reuse a disclosed synthetic service/owner fixture for shared native routines; they are not themselves B00E admission or graphics proof. G/H provide the actual paired B00E and display evidence. Earlier fixture mapping/return-boundary failures remain retained.

## V2 shift-light refinement

`V2ShiftPhase` now starts flashing immediately ON at threshold entry, rather than inheriting an arbitrary global125ms phase. Threshold reentry, mode changes, clock reversal and a gap over300ms restart ON. The renderer remains stateless and the worker owns its session phase. The existing V1 rendering selection is unchanged.

GNU++98/C++11 tests exercise all250 phase offsets and the reset cases; the V2 offline integration, V1 regression, factory-feed and combined-pressure suites pass. The new test is included in `environment/test-v2-offline.sh`. A separate QNX6.5 ARM target worker was built using the retained isolated SDK and passes retained-library ABI/import checks. SHA256`232ee63db8fe5980abdfa96e387836636207bbe5fca8884379d3f75e977306d0`. It has not executed on the head unit and was not inserted into the already prepared installation kit. This fixes initial flash phase, not transport/sample latency or vehicle acceptance.

## What remains for physical deployment

| Adapter operation | Existing functionality reused | New behavior demonstrated | Stock external equivalent established? |
|---|---|---|---|
| Receive and preserve input | B00E parser, List admission, native resource lookup | Post-commit copy, generation/age and owned mailbox | Upload exists; this mailbox connection does not. |
| Decode on render task | Native bitmap decoder/destructor and GHS context | Decode accepted numeric content in TestBmp's task | No established stock command connects these owners. |
| Full-area binding/update | TestBmp property, native graphics resources, invalidation | Autonomous source-to-inactive-buffer copy and replacement | No stock full-area external binding established. |
| Factory/stale withdrawal | Captured HUD request/visibility and native node/property lifecycle | Hide/resume policy and resource accounting | This adapter policy is added receiver code. |
| Activate adapter | Original native owner/widget constructors | Isolated application changes and owner relocation | No supported volatile receiver loader established. |

An unchanged physical receiver cannot acquire these added behaviors merely by installing this external sender on the head unit. Deployment still requires an independently demonstrated way to load/activate equivalent receiver-side behavior without flashing, or a stock interface proven to provide it, followed by target lifecycle/arbitration qualification. This result establishes neither. It does not prove such a mechanism impossible, and it does not imply a firmware modification would automatically solve deployment. No physical test or installation is proposed by this result.

Implementation: `tools/emulator_picture_selection_008/external-dashboard/`. Reproduction and artifact details are in its README. Actual native screenshots and sampled GIF: `outputs/v3-external-dashboard-2026-12-03/presentation/`. No expected/input frame is substituted for a receiver screenshot.
