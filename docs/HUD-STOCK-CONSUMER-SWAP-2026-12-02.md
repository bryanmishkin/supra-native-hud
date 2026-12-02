# Stock externally driven consumer replacement

The unmodified paired receiver has an externally driven replacement path for the full-area TestBmp consumer. A changed factory selector creates a new inactive image wrapper, assigns it to the consumer, releases the previous GPU resource and creates the replacement GPU resource. It does not attempt the rejected in-place bind. Custom numeric resource/model commands also drive inactive image binding in the stock list consumer. **These remain separate source/consumer namespaces: no external custom-image admission to TestBmp is established.**

## Paired stock experiment B

All original firmware and asset files are copied unchanged. The only commands sent are bounded stock emulator-loopback diagnostic selectors/STOP and the existing B00E resource/model lifecycle. The debugger observes hardware breakpoints, register values and memory; it injects no calls, register writes, guest data, modified assets or code patches.

Twelve factory selections use `5c,5c,5d,5d,5c,5d` twice with no intervening STOP. All twelve resulting frames match their respective factory control and the two controls differ. There are eight native TestBmp binds during this sequence; unchanged repeated selections do not rebuild. A ninth TestBmp bind is observed when the subsequent list experiment activates the grid as a coexistence control.

Every observed native bind receives a wrapper whose GPU field is zero. The observed replacement sequence is:

1. `0x2981ee`: selected fixed-name bitmap lookup completes, dimensions 408×132.
2. `0x365b48`, called from `0x298244`: bind the bitmap to a new inactive wrapper.
3. `0x2982d0`: consumer image assignment is complete.
4. `0x365ce0 → 0x365d10`: release the previous GPU object; its handle becomes zero.
5. `0x365cd8`: the replacement wrapper has a nonzero GPU object and creation reports success.

The allocator reuses wrapper addresses and the GPU handle, so address equality across time is not interpreted as in-place mutation. Ordered bind/assignment/release/create events are retained in `stock-swap-observations.json`.

B also uploads eight performance bitmap resources, alternating two numeric IDs through the stock list model. Two native list binds are observed, both inactive; this B test repeats the same two payloads and does not establish visible alternation: both binds occur during initial row creation and the first four displayed frames are identical. With TestBmp active, no custom full-area frame appears. Across the whole run there are eleven observed GPU creations and eight observed successful release returns. This is not an assertion that every release or whole-system allocation is accounted for. Final HUD and cluster are pixel-exact to baseline; observer and transport errors are empty.

The initial A attempt stopped at debugger interrupt acknowledgement before a swap request. The corrected stop handshake queries the stopped state when no unsolicited acknowledgement arrives. A's outer STOP succeeds and its failure evidence is retained; it is not a receiver failure.

## External contracts and V1 reuse

The full-area selector uses the existing `A102` diagnostic routine with fixed factory selectors. It admits a selector, not uploaded bytes, a resource ID, or a package name. The image builder resolves compiled asset names. The separate numeric resource path accepts bitmap upload (method3), model selection (method11 for the Entertainment table), flush (method4), and owned removal (method8).

Installed V1's source follows a related inactive-ID lifecycle: upload an absent next ID, verify it, publish the next image reference, remove the previous ID, and verify absence (`tools/supra_standalone.cpp`). That source is inspected, not modified. Its guidance model command differs from the list model command in this experiment; they must not be conflated.

The next admission requirement is an externally writable source reachable by the full-area consumer, or a stock consumer reconstruction interface that connects the numeric registry to that image property. A successful small list swap is not the requested larger-area solution. Dependency-bearing composites remain a separate candidate and are not ruled out by these tests.

## Reproduction

From the private workspace root:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/stock-swap/prepare.py --workspace . --experiment outputs/new-stock-swap
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/stock-swap/run.py --workspace . --experiment outputs/new-stock-swap
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/stock-swap/analyze.py outputs/new-stock-swap
```

Preparation refuses an existing destination, copies original images and verifies eight protected hashes. The runner imports the experiment's captured source. The observer is read-only apart from debugger execution control; elapsed times are not production refresh benchmarks. No V1/V2, original firmware/asset or vehicle changes are made. No car-ready V3 is claimed.

## Dynamic list negative control C

Eight distinct pixel payloads were acknowledged, including deletion and recreation of inactive IDs. All eight displayed frames remained identical. Only initial row creation bound images. The visible-update assertion correctly failed; uploads alone are not success. Both displays returned pixel-exactly to baseline after cleanup. This restricts this retained-list update sequence, not every stock consumer.

## Guidance replacement positive control D

The unchanged paired emulator executes the actual V1 Guidance contract: create B006 handle200, upload an absent alternating bitmap ID, publish method14 with the next image reference, then remove and verify absence of the old ID. Graph setup happens once; there is no per-frame focus or STOP cycling. The isolated client uses synthetic performance values at230×36, not vehicle telemetry.

All85 uploads complete. Eleven sampled displayed frames match the corresponding uploaded230×36 pixels exactly at HUD position207,55. There are65 distinct source images and nine distinct sampled display images. The native observer records150 Guidance binds from0x267f18, all with inactive GPU fields. Counts are native invocations, not one-to-one frame counts. Across both factory and Guidance phases it observes158 GPU creations and155 successful handle-clearing releases; this is not whole-system memory accounting. Both final displays match baseline exactly, and transport/observer/cleanup errors are empty. Debugger observation affects timing, so this is not a production refresh-rate benchmark.

The combined evidence establishes two real stock replacement paths: fixed-name full-area TestBmp selection and numeric custom-image Guidance reference replacement. It does not establish a bridge between their resource namespaces. Named composite admission and consumer reconstruction remain concrete follow-up work; no firmware-modification necessity or exhausted-all-routes claim follows.

Reproduce D by setting `STOCK_SWAP_GUIDANCE=1` on the runner invocation. The analysis verifies sampled uploaded pixels as well as cleanup. C intentionally fails its visible-change assertion; its analysis preserves that failure.

## Verified backup

Implementation commit: `e600e87` on `v2-ux`. Private evidence: [Drive archive](https://drive.google.com/file/d/1BLffFrqJuidHyqUcrtMLkYkPkId1qJT4/view?usp=drivesdk),544082 bytes,MD5 `c376e7c25136f8b39261751c67c95b47`,SHA256 `d215d1c1aae7376132ace81278d7166fd487938f126fffd81e611d0d61de6145`. All1249 archive entries verified against their SHA256 inventory. Drive size/MD5 readback matches and permissions list only the owner. Eight protected original files remain unchanged. Firmware binaries and emulator working copies are excluded.
