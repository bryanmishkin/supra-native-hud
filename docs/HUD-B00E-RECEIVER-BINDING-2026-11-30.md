# Receiver-side bitmap binding follow-up

This is offline emulator evidence from unchanged main receiver008, not a full-area HUD result or an admitted car test. Installed V1 and receiver firmware were not changed.

## Carousel failure localized

Hardware-breakpoint observation during external B00E uploads separates two routes:

- With uploaded bitmap `0x01000009` in Carousel content fields 2 and 3, native `0x2b13de` receives that ID twice. Its native type dispatch accepts text type3 and composite-text type10; bitmap type1 falls through to failure. The first observed run reached upload handler `0x1a9be2`, acknowledged resource presence, and did not reach watched bitmap cache insertion, lookup or decoder during the observation window.
- With the same bitmap in the first/icon field in a fresh focus sequence, native `0x2b12a0` receives the ID, calls cache insertion `0x2b2f10` with width128 and encoded length15672, and the Carousel renderer calls cache lookup `0x2b365e` twice from `0x23ec48`. No watched RLE decoder call occurred. This proves external upload can reach the image cache; it does not establish visible drawing.

The inspected Carousel renderer first maps the resource through preinstalled-icon lookup `0x256e18`, wrapped by `0x23ec94`. When that lookup does not resolve a built-in icon, its custom-cache lookup is used to choose a diagnostic, not to construct a bitmap. The found-resource diagnostic explicitly identifies a non-preinstalled Carousel icon. Both branches return to the item loop without decoding the uploaded pixels.

This corrects the old producer-side inference in B00E-CONTENT-BINDING.md: the head-unit producer can return a bitmap in those content fields, but this receiver's Carousel aggregation does not accept it as text content. Producer capability and receiver rendering support are separate.

## Targeted next branch

The native generic table aggregation distinguishes columns0 and4 as bitmap references; columns1 through3 go to the text-content function. The relevant branch is `0x2b19fa` through `0x2b1a12`. Therefore a fourth-index (fifth-column) image with the text columns absent is a concrete receiver-backed experiment, distinct from the failed content-column substitutions. Any resulting table image is still a bounded widget unless full-area rendering is separately demonstrated.

The subsequent loopback experiment uploaded the same128×128 bitmap, preserved the captured table metadata, cleared row text references and assigned the image to column4. All14transactions were acknowledged, including removal and absent-after. The screenshot remained a factory table frame without performance artwork. A repeat trace observed upload and one lookup from `0x24724c` using ID0, not the uploaded ID. That trace ended when the240-second emulator watchdog shut down, after client cleanup; its final JSON was not written. This is not proof that column4 can never render. The exact conversion from transmitted table fields to the renderer's selected row remains to trace.

`verify_carousel_bitmap_gate_008.py` separately executes seven native content-type rejection cases and ten custom-ID icon-map cases, with a successful preinstalled-icon mapping control. Resource-type lookup is explicitly synthetic for the rejection cases; the icon mapper runs without interceptions. Text-success paths and full rendering are not claimed.

The first instrumentation attach timed out; another client started too early and its create connection closed. Neither is counted as receiver rejection. Successful later runs and those failed attempts are retained separately.

## Selection registration check

`verify_hud_sink_lifecycle_008.py` now includes eight registration/publication/dispatch cases in addition to its eight existing sink cases. Registering through `0x2b7e90`, publishing event0x1ee through `0x1910f0`, and dispatching through `0x1aa16e` produces selection0/277×160 only for payload1. Publication without registration does not request the HUD; publication alone before dispatch does not request it. Payload0/2/255 controls leave the synthetic cluster-selected fixture unchanged.

This extends the internal causal proof through the real dispatcher. It does not identify an external publisher, supply a video frame, or establish full-area custom rendering.

Private evidence is in `outputs/hud-b00e-draw-trace-2026-11-30` and `outputs/hud-destination-registration-2026-11-30`. Debugger pauses perturb timing; native objects in the registration test are synthetic. The paired emulator retains the previously documented auxiliary-processor setup adaptations. No claim that the entire paired emulator is byte-identical to the car is made.

## External table image now draws; measured destination is28×28

The follow-up supplies captured selection models0x70 and0x71 before focusing Entertainment0x66. Native `0x2b0ce8` then applies the table, `0x2b1638` selects its visible window, and `0x2b1992` converts the rows. The observed selection was row6. Without those controls the previous bitmap-only experiment did not reach this population step. This is a specific omission in that experiment, not a reason to repeat all earlier table tests.

Column4 reaches the bitmap cache, but the active HUD table icon consumer uses column0. Putting the resource in column0 reaches `0x2b365e` with our actual ID, native bitmap attachment `0x257f4c`, and RLE decoding `0x2d4860`. These are hardware-breakpoint observations of an externally sent model, with no synthetic callback, memory write, or selection override.

Both a128×128 version and the original408×132 performance image draw as tiny table icons. The full-image run calls the decoder with width408,height132; the exact observed A payload length is15568 (`0x3cd0`), and B is16520 (`0x4088`). The source dimensions survive to bitmap attachment. A separate read-only attachment trace captures target dimensions **28.0×28.0**, with scale callback `0x257c03`. That target comes from the existing widget geometry; it is not the upload's dimensions.

The two original performance images were sent in separate upload/focus/withdraw/remove cycles using distinct IDs. Their held HUD captures differ by20pixels, confined to the tiny icon locations. This is not proof of same-ID refresh or readable performance information. Increasing the source size does not acquire the larger surface. The408×132 diagnostic also exceeds the128×128 resource dimensions advertised by this list profile; runtime acceptance in the emulator does not authorize sending it to the car.

Three stabilized cases (128×128 column0, full A, full B) each have16correlated transactions, presence0→1→0, and zero changed pixels on both HUD and cluster after cleanup compared with their own pre-test captures. The initial column4 case and the separate fresh-boot geometry run have baseline differences during startup (2443HUDpixels and75401clusterpixels); those are **not** counted as pixel-exact cleanup passes. Their protocol removal and absent-after acknowledgments still pass. Decoder breakpoints perturb timing, so this remains diagnostic evidence rather than car acceptance.

`tools/analyze_table_bitmap_capture.py` rechecks retained request/reply correlation, the required selection controls, resource presence/removal, table fields and full screenshot differences. It does not equate the popup's changed-pixel rectangle with artwork bounds. The two source packets, scripts, screenshots and debugger traces are retained privately under `hud-table-selection-trace-2026-11-30` and `hud-table-geometry-2026-11-30`.

The native neighborhood identifies the observed consumer as `HmiWidgetKIListHud2D`. The other inspected cache consumers include `HmiWidgetKIList2D` and `KITable2DBase`; those names alone do not prove their display destination or provide an external full-area selector. Next work must establish a larger externally selected destination, rather than promote this28×28 binding as the408×132 goal. No car kit or installation is admitted. V1 and receiver firmware remain unchanged.
