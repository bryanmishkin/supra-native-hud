# Navigation image limits in exact008

The larger factory-pattern rectangle remains proven by the car photographs. This investigation does not replace that target with the menu popup or the V1 strip. No full-area custom car test or installation is ready.

## Paired emulator result

A fresh external B006 trial uploaded a 204×132 performance image. Read-only inspection of navigation publication 0x1bf found the exact 19,040 encoded bytes in the live road-image state, with dimensions 204×132. Its payload SHA-256 matches the outgoing request. The held windshield capture contains only normal factory speed; no performance artwork appears. Withdrawal, removal and resource absence checks completed. The held and cleared HUD frames are identical, and the cleared frame also exactly matches the previous normal-speed reference.

A separate 150×36 control rendered the performance artwork through the same external navigation interface. Thus this result is not explained by a completely broken connection or upload path. It does not prove coexistence under all factory states.

An earlier inspection in this session incorrectly used menu-list publication 0x18f for a navigation upload. Its null pointer and failed inspection are retained as invalid diagnostic evidence, not a failed navigation upload. The corrected inspection uses 0x1bf; the original failed runner still completed its resource cleanup. The full-size image remains an unpassed rendering case.

## Native limits

The road-image aggregator narrows width and height from 16-bit metadata to byte fields at native stores 0x2dbf5e and 0x2dbf8a. Consequently 408 becomes 152. This is different from the separate menu-list cache, whose dimensions remain 16-bit. Numeric resource acceptance alone does not establish the dimensions consumed by a given widget.

The road-image widget also checks the sum of its row widths against the supplied row capacity at 0x267ff4 and skips an image whose height exceeds the configured row height at 0x26804a. The 204×132 trial avoids byte narrowing but still does not render. No row-capacity change was applied to the emulator or vehicle. The exact live capacity was not captured, so the branch trace must not be represented as a measured capacity.

`tools/verify_hud_road_dimensions_008.py` executes the native dimension stores and width/height decisions against synthetic metadata and row capacities without instruction hooks. It verifies 150, 204, 255, 256 and 408-pixel widths and four fit/reject cases. These are bounded instruction-level checks, not a replacement for the paired emulator result.

The navigation statechart action table at 0x615314 maps its PiP show/hide actions to widget visibility control through 0x2a8fe4. Those actions do not themselves publish the independent video-destination selection. This does not prove no other stock interface can select the windshield.

## Remaining requirement

Enlarging the existing road image is insufficient. The missing capability remains a demonstrated external selection/attachment of our content to the larger area. The fixed factory-pattern selector, uploaded resource, menu popup and independent video selection must remain distinct in all readiness claims. Receiver firmware and installed V1 remain unchanged; no car command was sent.

Reproduction uses the pinned exact008 image and the existing analysis environment:

```sh
python tools/verify_hud_road_dimensions_008.py --image /absolute/path/5ffc-49800000.bin --output /absolute/path/road-dimensions-native.json
```

Private external requests, responses, screenshots, read-only snapshots and the failed-inspection log are retained outside Git. The latest car-ready status is false.
