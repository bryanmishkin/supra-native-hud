# External OABR bitmap lifecycle and Supra boundary

The new investigation found and exercised a real external bitmap interface in exact BMW Mid. B006 resource type 11/tag 12 carries compressed artwork, independently of the type 2 video descriptor. Six successive externally uploaded images render in the Mid cluster without a debugger. The same six-frame sequence renders on the Mid HUD after the existing diagnostic coding/projector setup. Supra 008 rejects this resource with protocol error 0x28 before image conversion. **Stock external 408×132 Supra HUD binding remains unproved.**

This report follows commits `ac50888` and `ab5bd9e`. It does not repeat their video capture controls or interpret diagnostic Mid configuration as Supra deployment. The car remained disconnected; original receiver inputs, installed V1/V2 and startup files were not changed. Eight protected source/runtime hashes match the retained baseline.

## Newly traced external path

Exact Mid input is3318 `005_012_002`, retained full-image SHA256 `9cd48479fd3f7d008252000c5dcb4b39c5f07f3457b53c2b0a8747cf46b30b7e`. Native addresses map to full-file offset `address + 0x398f000`.

| Boundary | Actual native operation |
| --- | --- |
| External request | B006 method 3; resource kind11; union tag 12; repeated identity, dimensions and a bounded encoded byte vector |
| Registered handler | Service table565904 slot24 →55980; connected application/handle lookup556D6 |
| Application admission |3EB86 → primary virtual34 →42F8E; Mid permits1/2/3/7/**11** |
| Serialized content | Union reader23C9D4, HgBitmapImage reader2687F6; converter4704E/type 11 branch470C8; dimension copy45AB8 and byte copy45C10 |
| Ownership and lookup | Manager4A688 allocates its type 11 pool; interface560FA4 slotE4 →431D4→43184→4A66E checks the stored resource kind |
| Graph attachment | Detailed maneuver type 7 carries the high-guidance resource ID at payload offset18.3759E/37618 retrieves it; OABR branch376A6→376DC bounds and copies encoded data |
| Publication |36C12/36D54 swaps the pending image buffers and publishes203. Upload or successful lookup alone does not force this publication |
| Consumer |DCFCE checks width/height against its bound scene rectangle; DCCF4 invokes native RLE32 decoder1F0940, then constructs/replaces the Candera bitmap |

The native capacity is0x8514C encoded bytes. The external packet uses repeat/literal RLE32 packets with1–127 pixels per packet. The corrected ABGR wire order becomes RGBA texture bytes. Native decoding of277×160,408×132 and460×237 controls reproduces the intended pixels exactly and preserves output guards. This decoder coverage does **not** mean every rectangle can be displayed by every consumer.

## The missing graph and refresh conditions

The initial valid uploads were present in the registry and reached typed lookup, but no bitmap event was published. Exact read-only observations ruled out a missing resource:376F0 returned the owned object and37716 returned the supplied encoded length.

The decisive additional field was the detailed maneuver enum. The old video graph used mode 1.375BC..375E4 enables the embedded-image readiness flag for modes3/5. An external mode 3 graph produced the first visible bitmap; no native state was forced for that cluster result.

Replacing either the same resource or alternating two resource IDs still left the first visible image retained.36E9C additionally requires the same-stage refresh condition: the description's `previous_joined` flag and valid stage metadata. The latter arrives through the existing **model 30/tag 4, B006 method 9** parser47876/478CE→469C4, not through an invented bitmap extension.

The final bounded test uses the two advertised type 11 IDs0B000000/1, detailed mode 3, a synthetic joined-description context, and the two advertised model 30 slots1E000000/1. On each update it uploads the inactive resource, changes the graph reference, and sends the position notifications. No focus or STOP cycling occurs between frames. Synthetic position values are(0,0), orientation0; these are test inputs, not established physical coordinate units. The receiver applies them to scene transforms. The model 30 picture-ID field is copied into stage metadata; the inspected consumer does not look it up as an image resource.

This is an externally supplied synthetic navigation graph. It is not proof of a natural factory route, general warning arbitration or a deployable performance application.

## Paired execution results

Private evidence root: `outputs/v3-oabr-graphic-2026-12-03`.

| Run | New condition tested | Result |
| --- | --- | --- |
|01 external;02 observed;06 lookup | Type11, old mode 1 | Upload/query/typed lookup pass; graph publication gate prevents custom pixels. Each completes32 matched transactions and resource-absence cleanup |
|03 Supra admission | New type 11 request | Receiver returns error envelope81/code28. The original runner incorrectly expected a success envelope and stopped before its absence check; retained as incomplete cleanup evidence |
|05 corrected Supra admission | Correlate and accept the protocol error envelope as evidence | Five matched transactions; upload rejected0x28; resource remains absent; no graph activated |
|04 Mid diagnostic HUD, mode 1 | HUD consumer selected with the otherwise inactive graph | Native sink0 requested; no custom bitmap published; clean withdrawal/restoration |
|07 debugger-free cluster, mode 3 | Traced readiness flag | First custom bitmap renders; same-ID updates remain visually retained |
|08 diagnostic HUD, mode 3 | Same first-image path on HUD | Native decoder and GPU HUD output show supplied bitmap. No continuous update claim for this run |
|09 debugger-free cluster, alternate IDs | Change actual resource reference | First image renders, but unchanged-stage publication gate still prevents repeated refresh |
|10 debugger-free cluster, metadata/joined condition | Complete external refresh sequence | Six successive visible A/B images,49 matched transactions, both owned resources absent after cleanup, process exit0 |
|11 diagnostic HUD, corrected colors and complete refresh | Same external sequence with277×160 content | Six fresh HUD captures alternate red/blue;49 matched transactions; both resources removed; original HUD baseline restored exactly |

Run 10's six captures alternate about78,000 colored pixels in the factory cluster image region. Run 11's six fresh HUD captures alternate32,896 red and32,901 blue pixels in the measured colored interior x413–666,y172–303. The consumer rectangle is277×160; the visible colored interior is smaller because the factory scene masks/softens its edges. Neither measurement is the Supra 408×132 acceptance target.

Run 11 returns the complete custom region exactly to its configured factory baseline. Five pixels at the separate factory graphic's lower edge differ by one channel level. After original coding/projector restoration and the native shutdown delay, the whole HUD matches its original black baseline pixel-for-pixel. The cluster cleanup is not described as a pixel-exact initial-screen restoration: normal startup warnings and factory state changed during these runs. Protocol cleanup and removal of supplied colors are recorded separately.

Unchanged-command GPU replay confirms `blank → B → R → B → R → B → R → blank` in run10 and `blank → R → B → R → B → R → B → blank` in run11. Their streams have no incomplete tail and zero CSI video shader samples; the images are supplied through the new bitmap parser. Run 10 has no debugger and no file-backed video input. Run 11 uses debugger-scheduled native calls only for the disclosed initial/final coding/projector configuration; source images, binding and repeated refresh use external B006 requests. Read-only breakpoints observe the native lifecycle. No application instructions are changed. Existing paired-emulator compatibility adaptations remain disclosed in each manifest. These bounded trials are not endurance, throughput, all-warning or physical-vehicle acceptance tests.

The first encoder used ARGB wire order and displayed red/blue swapped. Run 11 fixes the external encoder to ABGR. Legacy reproduction remains available through the codec's explicit pixel-order argument. Early helper sources were not all copied into each run; complete request bytes and frozen runners are retained. Run 11 additionally freezes the encoder and position helper and saves source PNGs. The earlier static first HUD image preceded the old phase timestamp, so the runner correctly withheld it as a fresh phase capture; replaying the unchanged recorded GPU commands recovers its actual HUD resolve. Run 11 measures freshness from graph activation.

## Why this does not transfer to Supra 008

Exact Supra application SHA256 is `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`, native base10000.

- Guidance predicate2BB14C permits1/2/3/7 and excludes11. The new paired request confirms an actual outer error 0x28 and subsequent absence.
- Generic converter2BC4A6 retains a type 11 branch at2BC4F8, with dimensions2BC0C0 and bytes2BC1FA. That retained conversion code is behind application admission; its presence does not establish an external interface.
- The corresponding interface slot619DE8+E4 points to3930F1, a shared error placeholder. ARM3930F0 calls392DD0 with error13; it is not Mid's typed getter and must not be described as a successful zero-return implementation.
- Supra fetch2B6916 does not contain Mid's OABR encoded-image copy branch.

This establishes a specific incompatibility of the newly proven Mid bitmap route. It does not establish that every other Supra consumer, service or named-provider alternative is impossible.

The independent [Supra destination producer investigation](V3-SUPRA-DESTINATION-PRODUCER-2026-12-03.md) closes the concrete generated action, guard and registered callback candidates. It records native callback execution, resource ownership and the exact remaining boundaries separately from the paired bitmap result.

## Targeted High and Rolls-Royce comparison

The comparison uses exact retained original application sections, with structurally validated transition/action tables and null holes. It is not another marker inventory.

| Exact image | Native HUD producer | Resource admission |
| --- | --- | --- |
|High005_010_007, SHA f1990d2192b0e9510d6e438fcac054878bb1b67ae076985641a5eb9d721bec3b|Action479 at415058 publishes22C=1 through1BEB30, then dispatches1BEB38. Action478 returns value2. Table88AB60 has2098 referenced actions in2158 slots|437A94 permits1/2/3/7; its20-byte predicate matches Supra |
|RR008_000_000, SHA ee9b30e134c6da33dcfadcebc44bfbc9c538b8fe17b189a3d47d53ef64afb17c|Action21 at1CF46E publishes216=1 through1BEB7E. Action20 returns value2. Table69F3B4 has1175 referenced actions in1219 slots|330A08 has the same resource predicate |

Their actual HUD-switch transition prerequisites and native action instructions are retained in `outputs/v3-cross-consumer-2026-12-03/native-edges.json`. These results identify the producer counterparts and show that the Mid bitmap extension is not automatically shared by every BMW-derived build. Numeric signals and resource kinds are not transplanted across images. The separate, larger model-admission predicate must not be confused with resource admission.

## Reproduction

Use the existing isolated runner; it does not connect to the physical car:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/bmw_mid_emulator/capture_trial.py --root . --out /absolute/new/run --embedded-bitmap --bitmap-width 460 --bitmap-height 237 --maneuver-type 3 --alternate-bitmap-id --bitmap-position-refresh
work/analysis-venv/bin/python work/supra-native-hud/tools/bmw_mid_emulator/capture_trial.py --root . --out /absolute/new/hud-run --embedded-bitmap --maneuver-type 3 --alternate-bitmap-id --bitmap-position-refresh --observe --diagnostic-hud
work/analysis-venv/bin/python work/supra-native-hud/tools/v3_cross_20261203/compare_edges.py --root . --output /absolute/new/cross-edges.json
```

The current encoder has corrected colors; earlier runs with the legacy encoder are reproduced from their retained request bytes or the explicit legacy codec setting. No installed V1/V2 transport, arbitration, recovery or startup code was edited for these experiments.
