# Normal RoadInfo display consumer analysis

8 December 2026. Offline analysis of the exact original 008 graphics application, SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`, 12,870,136 bytes. Source reference: `v2-ux` at `b0ee8da3d877e0cdb908fc67763e9ee966083465`.

## Bounded finding

The normal B006 RoadInfo bitmap path has one selected coming-road payload upstream of two closely shared display consumers. This analysis found no external RoadInfo destination field, active/passive maneuver split, or road-type interpretation that justifies a HUD-only payload test. A separate native factory cluster-navigation configuration path was subsequently traced. It provides a specific one-byte synthetic lab configuration candidate for HUD-only rendering, while keeping the existing HUD selection enabled. Its full receiver result is owned by the separate boot experiment; no visual result is claimed by these isolated verifiers.

The current application `src/display_profile.hpp` records one color and five metric slots. It has no display destination property. This application preference file must not be confused with the factory HUD user profile or the SHP1 graph support profile.

## Native consumer evidence

The original image's RTTI identifies the following tables:

| Consumer | Original vtable | RTTI name |
| --- | --- | --- |
| Cluster | `0x5c77fc` | `Hmi::Widgets::NaviComingRoad` |
| Base | `0x5c928c` | `Hmi::Widgets::NaviComingRoadBase` |
| HUD | `0x5cce34` | `Hmi::Widgets::NaviComingRoadHud` |

All three tables point to the same initialization (`0x267ab6`), data callback (`0x267b70`), road setter (`0x2682a4`), bitmap draw (`0x267e36`), and row-fit (`0x267f9a`) routines. Initialization subscribes to data signals `0x1bf`, `0x1ce`, and `0x1c2` through helper `0x268e60`.

For signal `0x1bf`, the callback passes the incoming pointer to the common road setter. The setter stores it at object offset `0x15c`, supplies its text region to the common text setter, and marks the object dirty. There is no display-specific content branch in this callback or setter. For signals `0x1ce` and `0x1c2`, the same callback makes its local road parent visible only when the payload byte is exactly one. These are shared local handlers, not by themselves external per-display controls.

The cluster's draw setup at `0x265ef8` and the HUD's at `0x26a0a0` both select their own mode-specific nodes and dimensions, set the same layout flag, and enter common routine `0x267c56`. Their node dimensions may differ. Equivalent control flow does not imply equal available width or identical ancestor visibility.

`verify_road_display_consumers_008.py` independently checks the three original RTTI/vtable identities and executes 20 native callback cases plus six native layout cases. All pass. No instruction hooks or code patches are used. Objects, dimensions, and payload pointers in this check are synthetic; execution stops before rendering. The result is saved as `native-road-display-consumers-008.json`. This is instruction-level evidence, separate from the external loopback display tests.

## Central coming-road publisher

Static inspection of the original `HmiAggrNaviComRoad` code gives a single publication path:

| Native entry | Observed operation |
| --- | --- |
| `0x2db874` | Accepts model kind 40 when its model ID matches the selected road ID, then invokes the road updater. |
| `0x2db8e6`, `0x2db948` | Read the maneuver descriptor's coming-road reference at offset `0x20`, resolve that road, and invoke the same updater. |
| `0x2dba9e` | Copies the road model, builds its entry/resource content, and processes the selected road into its output buffer. |
| `0x2db7d4` | Handles notification `0x1cd`; when dirty, updates its buffer and publishes one road-data pointer as signal `0x1bf` through `0x19117c`. |

The road updater and publisher contain no display argument or separate HUD/cluster publication in this inspected path. This supports the common-payload finding. It does not exclude a separate scene-level selection mechanism elsewhere.

The existing wire codec supports values 0 and 1 for `road_type` and alignment, but the physical meaning of `road_type` is not established. Alignment has producer evidence for Left/Right, not display selection. The two entry tail bytes remain insufficiently interpreted and should retain the observed `0,0`. A sweep that labels `road_type` as current versus coming road, or treats the entry tail bytes as destination flags, would invent semantics.

## Source-supported external matrix

These cases keep the known accepted graph, resource identities, frame sequence, and cleanup discipline, changing only the stated RoadInfo/image property. The harness owns the actual execution and pixel outcomes.

| Case family | Grounding | Required interpretation |
| --- | --- | --- |
| Single current 230×36 tach | Current production rendering geometry | Both-display positive control. |
| Same tach with one black padding column, 231×36 | Original native byte-width store preserves 231; the shared row-width gate compares against each widget's own capacity. Actual HUD scene evidence measures 230×36. | Cluster-only geometry candidate if the actual cluster capacity permits it; not a semantic destination selector. |
| Two 150×36 images in one entry | Saved controlled owner contrast showed cluster both, HUD neither. | Reproduce whole-entry width/layout rejection. Requires exact cluster source-image preservation and full HUD baseline equality. |
| The same two images in separate entries | Saved contrast showed images on both displays, with the second HUD image clipped. | Positive grouping control; clipping is not a clean selective mode. |
| Genuine factory HUD navigation visibility off, if an exact external input is available | Prior owner observation removed HUD tach and factory navigation; original paired emulator also rendered the cluster road image while HUD navigation was off. | A broader HUD navigation control. Do not claim it preserves HUD factory navigation or that the owner's cluster was observed unchanged. |
| Synthetic factory cluster navigation configuration off | Exact original FP builder, graphics transport, graphics profile callback, registration, and static chart path traced below. | One-byte lab configuration candidate, not a production app destination selector or a demonstrated normal user toggle. |

No active/passive maneuver, road-type, alignment, or opaque-byte variation is justified here as a HUD-only routing test. The six-case structural receiver matrix can proceed without those guesses.

## Existing evidence references

- `docs/WINDSHIELD-POSITIVE-CONTRAST-2026-11-20.md`: only one of 89 request bodies differed between grouped and split road-entry trials; image identities and content were unchanged.
- `docs/ROAD-LIST-EXPANSION-TEST-2026-11-20.md`: exact nested wire grammar, native producer/serializer evidence, and unresolved field semantics.
- `docs/HUD-FULL-AREA-ACCEPTANCE-2026-11-30.md`: actual original 008 HUD scene dimensions, 230×36 in both measured layouts.
- `docs/HUD-ROAD-IMAGE-LIMITS-2026-11-30.md`: byte narrowing at `0x2dbf5e` and `0x2dbf8a`, independent row-width and row-height gates.
- `docs/PIP-FACTORY-TOGGLE-RESULT-2026-11-18.md`: owner-observed HUD Navigation setting also hides the tach.
- `docs/HUD-BOOTED-008-LAB-2026-11-30.md`: accepted road image in cluster while HUD navigation was off, then in both after the lab's HUD navigation accommodation.

PiP/B009 selection 0/1 is a separate route. It is not established as a destination field on this B006 road-image path.

## Separate factory cluster-navigation configuration path

The exact original function-processor image is 1,572,864 bytes, SHA-256 `1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8`. The following chain connects a coding input to the cluster navigation gate without changing the graphics executable:

| Stage | Exact evidence | Method |
| --- | --- | --- |
| Coding source | Pointer at FP RAM `0xf1e4` addresses coding area 0. Builder `0x10eb742` tests byte `0x18`, low three bits. A nonzero result enables output profile bit 1 in modes 0 and 2. | Native builder execution with exact prepared coding bytes in synthetic RAM. |
| Profile storage | Builder tail-calls `0x10307a8`, storing 16 bits at FP RAM `0x4214`. Getter `0x1027bec` reads that word. | Setter executes as part of native builder; getter statically traced. |
| FP transport | Change updater at `0x1072eb0` sends interface `0x14`, item 1. Sender `0x10615de` sends that item as link signal `0xc3`. | Static native trace. |
| Graphics ingress | Decoder `0x13fca6` fills interface `0x14`, item 1. Input callback `0x144390` reads its two-byte value and maps source ID `0x5d` to local signal 5. | Static trace plus native mapping execution. |
| Graphics profile policy | `HmiAggrNaviEnable_Process`, `0x2ccb24`, reads signal 5 bit 1 and publishes its value as signal `0x1da`. Its native reset entry is `0x2ccc2a`. | Eight native callback cases, observing publication and modeling one scalar getter. |
| Chart registration | Original initializer `0x1a0b4a` registers signal `0x1da`, value 0, as `evKS_NaviDisable` (`0x16c`); value 1 is `evKS_NaviEnable` (`0x16d`). HUD navigation uses a separate signal, `0x188`. | Parent verifier executes initializer and captures 553 registrations at `0x1911ee`. |
| Cluster visibility | Disable event moves `KS_Navi_Enable` to `KS_Navi_Disable`, raises `0x813`, moves `Logic_Navi` to Off, and raises `0x13ac`. The latter fades cluster `WS_Navi` through action `0x40a`, native entry `0x2a7cc0`. | Parent verifier's validated static chart closure, conditional on the required source states. |

**Lookup-table correction:** In native function `0x3fdc66`, the second word of each pair is the source ID and the first is the local signal. Exact table records are `(4, 0x5c)` at `0xb1da34` and `(5, 0x5d)` at `0xb1da3c`. An initial static inspection reversed these columns. Native execution now verifies both lookups. No transport or test was run on the reversed interpretation.

### Exact isolated lab candidate

The prepared auxiliary image has SHA-256 `4b56d003c0249ddaf1366c95f227001fe5948885ba7127651d409bb68f1c0018`. The coding-area descriptor in the original image locates its area table at file offset `0x12d8dc`, coding block at `0x12d908`, and area 0 at block offset zero. Therefore byte `0x18` is file offset `0x12d920`.

The candidate changes exactly that byte from `0x19` to `0x18`, clearing the low three bits while preserving the rest. Its expected SHA-256 is `4e418f8d414837c0d4bc200860bf0f9fc03843d2f98d9253f051bc8a8db2a078`. The existing HUD lab accommodation at offset `0x12d939` remains `0x46`. This analysis generated the manifest and hashes without writing the variant; the recovery/boot task creates a separate image and keeps the preimage intact.

This coding field also enables cluster profile bit 2 through the allowed-profile mask. Clearing it therefore affects broader cluster navigation configuration. It is not a tach-specific setting, and no advice to apply this coding change to a vehicle follows from the result. Other consumers of this coding field are not exhaustively evaluated.

### Native verification and initial assertion correction

`verify_cluster_navigation_profile_008.py` passes eight signal-5 callback cases plus two native source-ID lookups. The profile cases use masks `0`, `2`, `0xfffd`, and `0xffff`, across two synthetic coding-buffer conditions. Signal 4 is held at `0x10575`. Native callback output `0x1da` equals signal 5 bit 1, the held HUD profile remains unchanged, and the native guard suppresses repeated callbacks until its native reset runs. The only modeled boundaries are the publication observer `0x191178` and getter `0x191184`, which returns a synthetic zero for signal `0xed`. No subscribers, state engine, or display are executed by this check.

`verify_cluster_navigation_coding_008.py` passes 12 original FP builder cases: three cluster modes, two synthetic cluster user-profile words, and the prepared byte before/after the candidate change. It uses the exact prepared coding areas 0, 1, and 6 in synthetic RAM. No instruction hooks or executable-code changes are used. Modes 0 and 2 clear output bit 1 after the change; mode 1 already has bit 1 clear. The only profile-bit differences in these cases are within bits 1 and 2. The coding-derived HUD source and output are identical for every before/after pair, with HUD navigation still selected.

The first run of that verifier failed an assertion that incorrectly expected HUD value `0x10575` from the coding-derived default-profile builder. Native execution returned `0x105f5` from source `0x1540111`. The previously recorded `0x10575` describes the fully booted lab's selected user profile, which this isolated default builder does not reproduce. The corrected verifier pins the observed native default source/output, explicitly records this scope difference, and still requires exact before/after equality and the HUD navigation bit. This correction does not establish whole-boot baseline equality; the separately booted experiment must measure that.

Native result files are `native-road-display-consumers-008.json`, `native-cluster-navigation-profile-008.json`, and `native-cluster-navigation-coding-008.json`. The parent's registration/chart result is `native-navigation-selection-008.json`.
