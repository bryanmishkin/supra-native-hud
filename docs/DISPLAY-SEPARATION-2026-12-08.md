# Performance tach display separation

8 December 2026. Offline paired receiver experiments, based on application source commit `b0ee8da3d877e0cdb908fc67763e9ee966083465`. Installed/released 2.0.1 and public 2.1 development behavior were not changed.

## Result

**The paired 008 emulator demonstrated all three visual outcomes: both displays, cluster only, and HUD only. Their control mechanisms have different qualification.**

| Desired outcome | Measured result | Mechanism and qualification |
| --- | --- | --- |
| Both displays | Complete current 230×36 tach images matched on both outputs. | Existing normal B006 RoadInfo path. |
| Cluster only | A complete 231×36 image matched in the cluster; every HUD pixel matched the factory baseline. Returning to 230×36 restored both-display placement in the same selected graph. | Normal external image requests exploit the different widget capacities. This is a geometry workaround, not a named display-destination field. |
| HUD only | Two distinct current 230×36 images matched on the HUD; every cluster pixel matched the factory baseline. | A separate emulator copy used one source-derived factory-coding data-byte change. The original graphics application and normal image requests were preserved. This is broader cluster-navigation configuration, not a demonstrated application selector or normal user toggle. |

The application still has no display-destination preference. These tests answer whether the receiver can separate the outputs; they do not deliver a production three-choice setting. A supported runtime control for HUD-only selection remains unestablished. The configuration experiment may affect factory cluster navigation and another profile bit, so it does not establish preservation of all navigation features.

## What actually ran

Three fresh paired receiver runs executed serially, with **17 captured phases and 308 successful request/response transactions**. The client used normal loopback Guidance ingress with source-rendered synthetic performance values. The actual diagnostic acquisition worker, native settings menu and physical vehicle were outside this test.

| Run | Phases | Transactions | Purpose | Result record |
| --- | ---: | ---: | --- | --- |
| 001 | 12 | 236 | Positive controls, one-entry/two-entry grouping, 231-pixel boundary and post-control | [Structural matrix](evidence/display-separation-20261208/display-separation-001.json) |
| 002 | 3 | 39 | Continuous 230 A → 231 B → 230 C, with no graph withdrawal between phases | [Reversible width contrast](evidence/display-separation-20261208/display-width-transition-002.json) |
| 003 | 2 | 33 | Same 230-pixel sources as run 002 endpoints, under the separately identified coding variant | [HUD-only configuration](evidence/display-separation-20261208/display-hud-only-coding-003.json) |

The fixtures use the current C++ HudCore, default wide Wave renderer under `SUPRA_V22`, narrow V2 renderer and production RLE encoder. The geometry derivatives append one opaque black column to a complete wide image and use the existing Python RLE codec. This does not qualify every layout, color, metric choice or shift-light mode. Production dimension guards remain unchanged.

### Acceptance criteria

Before each fresh run, both complete outputs had to match the retained successful Linux EGL factory references through six consecutive observations and an additional 15-second stability check. The client required exact baseline restoration at each case boundary.

For a strict selective-display result, every expected source image must match completely on the intended display, the entire other display must equal its factory baseline, and no target pixels outside the complete source rectangles may change. Partial or clipped images do not satisfy that result. The client searches each complete output instead of assuming a fixed crop.

Runs 002 and 003 held each phase for more than two seconds, with 14 source-correlated observations per phase. Independent audits reopened the captured images, verified source and screenshot hashes, rechecked complete source rectangles and full-display differences, and inspected the actual saved request sequence. Successful replies alone were not treated as visual proof. This is sampled emulator behavior, not a physical latency or endurance measurement.

## Cluster-only result through normal image requests

The strongest evidence is the continuous three-phase run:

| Phase | Image | HUD | Cluster | Changed pixels outside complete source images |
| --- | --- | --- | --- | --- |
| A | 230×36, `wide-016` | Exact source at (207,55) to (437,91) | Exact source at (937,87) to (1167,123) | Zero on both displays |
| B | 231×36, `geometry231-014` | Entire factory baseline, zero changed pixels | Exact source at (937,87) to (1168,123) | Zero on both displays |
| C | 230×36, `wide-018` | Exact source at (207,55) to (437,91) | Exact source at (937,87) to (1167,123) | Zero on both displays |

The factory speed display remained present on the HUD during phase B. The test did not use a full-display black image or a receiver visibility patch. Native analysis found a shared width-fit gate using the separate widget capacities; prior actual scene evidence measures the HUD row at 230 pixels. The new external result is consistent with that mechanism.

All RoadInfo bytes other than the selected resource ID stayed identical. Each update phase used resource checks, upload, RoadInfo selection, previous-resource removal and absence verification. There was no intermediate graph withdrawal. [Independent pixel and request audit](evidence/display-separation-20261208/display-width-transition-002-width-transition-audit.json).

### Preserve the initial stricter failures

Run 001 also produced complete cluster-only source placement for two 150-pixel images in one entry and for a single 231-pixel image. However, its later cluster scene added native navigation framing outside the source rectangles. Those cases therefore retained their original strict failure classification. Later ordinary both-display controls had the same framing; its presence was not unique to the geometry candidates.

Cluster placement also changed from y=87 early in run 001 to y=272 later. Run 002 stayed at y=87 and satisfied the stricter zero-extra-pixel criterion. The record preserves this state-dependent layout rather than replacing the first results with the cleaner follow-up. [Initial placement analysis](evidence/display-separation-20261208/display-separation-001-placement-analysis.json).

Run 002 deliberately used an observation goal. Its original top-level `cluster_only_demonstrated` field remains false because that field counts cases explicitly declared with a cluster-only goal. Its phase classifications are `both`, `cluster_only`, `both`; the independent sequence audit establishes the result. No original result file was rewritten to change that metadata.

## HUD-only result under an isolated factory configuration

Run 003 used the same complete 230-pixel source images as phases A and C of run 002. Both sources matched exactly on the HUD, with zero changes outside their rectangles. The entire 1280×480 cluster image matched the factory baseline during both phases. The original client reports `hud_only_demonstrated: true`.

The independent cross-run audit verifies identical baseline images, client, profile, codecs and fixture identities; identical initial request bodies; identical non-resource RoadInfo fields; no graph withdrawal between the two updates; and complete cleanup on both displays. [HUD-only pixel and request audit](evidence/display-separation-20261208/display-hud-only-coding-003-hud-coding-variant-audit.json).

### What changed in this run

Only a fresh copy of the prepared function-processor image changed. At file offset `0x12d920`, byte `0x19` became `0x18`. That clears the low three bits of coding area 0, byte `0x18`. The exact change and input identities are recorded in the [mutation receipt](evidence/display-separation-20261208/display-hud-only-coding-003-configuration-variant-applied.json).

| Identity | SHA-256 |
| --- | --- |
| Prepared function-processor image | `4b56d003c0249ddaf1366c95f227001fe5948885ba7127651d409bb68f1c0018` |
| One-byte configuration variant | `4e418f8d414837c0d4bc200860bf0f9fc03843d2f98d9253f051bc8a8db2a078` |
| Original graphics application, unchanged | `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e` |

The source trace connects this coding condition to cluster profile bit 1, interface `0x14` item 1, graphics signal 5, cluster-navigation signal `0x1da`, and the cluster navigation statechart. HUD navigation selection has a separate signal. The native builder can also clear cluster profile bit 2 after this change. Other consumers of the field were not exhaustively evaluated, and factory navigation content was not exercised in this test.

This is evidence of HUD-only receiver capability under a distinct factory configuration. It does not identify an ordinary app command that switches that configuration at runtime. It is not an installation procedure or a vehicle coding recommendation. [Native implementation trace and isolated-test boundaries](HUD-DISPLAY-CONSUMER-ANALYSIS-2026-12-08.md).

## Integrity, cleanup and test corrections

All three runs withdrew the graph, removed owned resources, verified resource absence, and restored both complete displays exactly. Runs 001 and 002 kept all eight prepared runtime images unchanged. Run 003 kept its eight scoped runtime inputs unchanged during execution, with only its declared one-byte configuration difference relative to the preserved original baseline. All original prepared inputs remained unchanged.

The graphics application actually embedded in the booted full image was compared byte-for-byte with the exact original application, not only with a separate reference filename. The 12,870,136-byte slice matched the original SHA-256. [Embedded application identity](evidence/display-separation-20261208/prepared-graphics-program-identity.json).

The host uses HMIEmu revision `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`, QEMU 11.1.3, the previously recorded destination-clear correction and the Linux EGL adapter. Ten generated GPU parity controls passed before the receiver tests. These host changes are recorded separately from the unchanged graphics application and the one-byte coding variant. Across the three receiver runs, all 36 renderer-statistics samples had zero waiting pieces, no renderer fallback or draw errors were recorded, and no GPU chunks remained at shutdown.

The native checks cover 20 callback cases, six layout cases, eight profile cases, two source-ID lookup cases and 12 coding-builder cases. A separate original initializer execution recorded 553 registrations, and a validated static chart trace followed the four-event cluster-disable closure. Synthetic inputs and intercepted publication/getter boundaries are identified in each result; these checks are not substituted for full receiver execution.

Initial test-development mistakes are retained privately and described in the tool documentation: an unexecuted-in-receiver frame draft omitted initialized segment flags; an early registration assertion assumed every value pointer was image-resident; a static source-ID table read reversed its columns; and an isolated default-profile test initially expected the boot-selected profile value. The corrected checks distinguish their native/default scope, and the full receiver tests independently establish the visible outcomes. None of the rejected draft frames or reversed source mappings was used in the receiver experiments.

## Engineering consequence

Both-display rendering is the existing application behavior. Cluster-only image placement is now demonstrated through the ordinary image transport, including a reversible live graph update. HUD-only rendering is demonstrated under the separate factory configuration, with a supported runtime application control still unresolved.

Any product destination preference must preserve these distinctions. The present changes add tests, source traces and evidence only. No production width guard, metric preference, native menu, worker, startup file, installed artifact or vehicle configuration was changed.

Reproduction tools, exact plans, native verifiers and audit commands are in [the experiment directory](../tools/display_separation_20261208/README.md). Public records contain sanitized results and identities. Original inputs, wire captures, complete receiver screenshots, failed attempts and the working runner checkpoint remain in the private recovery record.
