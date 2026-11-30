> **Scope correction:** The demonstrated performance text occupies the factory menu popup. It does **not** satisfy the requested full windshield area shown by the 408×132 grid. The popup runner is retained research, not the next car test for that goal. Full-area custom rendering and complete visual cleanup remain required, with V1 and receiver firmware unchanged.

> Current native-text result: [three-row windshield test](HUD-NATIVE-TEXT-CAR-TEST-2026-11-30.md) now proves normal menu selection and custom RPM updates in the full emulator. The image/video failures below remain valid for those routes.

# Booted 008 receiver: external upload and actual custom rendering

The full paired receiver now boots in QEMU and renders its cluster and windshield outputs. This supersedes the limitation that all available execution evidence came from isolated native-function replays. It does not establish a larger custom windshield canvas or car-test readiness.

The original graphics application remains byte-identical to the recovered 008 image (SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`). Emulator hardware setup includes kernel cache/flash-region adaptations, auxiliary link timing, synthetic coding and projector memory. No image-selection or binding code was patched. These accommodations and the emulator's different profile settings remain material limits.

## Executed results

| Trial | Observed result |
| --- | --- |
| External TCP creation and initialization | Native responses from the booted receiver, handle 200. |
| 408×132 performance images A then B | Upload, existence, replacement, existence, per-ID disposal and final absence acknowledged. |
| Accepted V1 graph and 150×36 custom image | Actual cluster rendering of the 6200 tachometer after a 35-second hold; withdrawal and removal acknowledged. |
| Same graph with 408×132 image | No visible performance image in the held capture. Upload acceptance does not establish widget attachment. |
| Two 150×36 custom images, one-entry and two-entry forms | Both render side by side in the cluster. Neither trial establishes windshield output or more vertical space. |
| Windshield control after lab coding correction | External B006 upload and the normal V1 graph render the custom 6200 tachometer on the emulator HUD. This establishes the small road-image route only. |
| Larger image after lab coding correction | 408×132 accepted, but no new performance image visible. |
| Normal video negotiation after lab coding correction | B009 requests cluster selection 1, 460×237. The HUD-only guard stops before transmitting performance frames. |

Four-second captures were premature in this emulator. They showed startup/service-menu content before the later actual custom drawing. Use held captures; do not treat those early snapshots as decisive failures. Initial connection-before-ready and malformed-presence attempts failed before uploading. A read-only inspection initially used the wrong physical mapping, rejected it, and still completed graph cleanup. Lab failures stay in the private record.

## Initial selection mismatch (corrected in the lab)

Runtime signal 4 is `0x00010565`, signal `0x188` is zero, and availability signal `0x1c4` is one. The native state engine is in `Navi.Off`. Native callback `0x2ca262` derives navigation selection from bit 4 of signal 4 and publishes signal `0x188`; registration associates it with event `0x7b`. Availability registration associates `0x1c4` with event `0x4af`. Input callback `0x144342` reads interface `0x14`, item 0, and maps the profile's HUD selection into the HMI.

These are internal trace facts, not car commands. The lab’s synthetic coding area 0, byte 0x31 lacked bit 6. Enabling that bit in the generated emulator coding (0x06 → 0x46 at auxiliary-image offset 0x12d939) lets the existing profile translation select HUD navigation. No selection callback or image-binding code was changed. Read-only inspection now shows signal 4 = 0x00010575, signal 0x188 = 1, availability = 1, and Navi.On. The normal external B006 control now reproduces V1-like windshield rendering. Do not apply this lab coding change to the car.

## Scope correction from the owner

The target is performance HUD content in more usable windshield area; an uploaded image is only one possible representation. Existing custom rendering, native text, and supported multi-element layouts remain candidates. The IU trident was visibly successful through the 150×36 B006 road-image route on 19 November. B00E menu experiments did not establish custom pixels in the larger area; do not conflate those outcomes. No repeated strip, rate or factory-pattern car test is proposed.

Private lab scripts, responses, pictures, build reports and exact input references are retained in `outputs/hud-full-emulator-008`. They are emulator experiments, not a car execution kit. Installed V1 and receiver firmware remain unchanged; no car connection was made.

## Profile producer trace

The graphics-side profile update is `0x13fc8e`, connected to link signal `0xc2`. The function processor publishes it through `0x10615c2` from interface `0x14`, item 0. Its source getter `0x1027bdc` reads RAM `0x4210`; setter `0x103079a` is called by translation `0x10eaeb2`. In profile-controlled mode 2, input bit 8 becomes navigation-selection bit 4. The input is held at `0xf4d8`, updated by `0x10eacf4`; wrapper `0x101fb9e` appears in the callback table. In default mode 1, navigation follows coding area 6, byte `0x22`, bit 0. These trace facts narrow the normal setting path; they are not permission to inject an internal value or to claim an external command has been demonstrated.

One two-image attempt failed on a missing second input after its first upload. The isolated emulator resource was explicitly removed and absence verified before the corrected run. Future runners must load and validate all assets before sending any upload.

## Cleanup and evidence limits

Resource withdrawal, per-ID removal and absence checks succeed. The emulator HUD still retains old pixels afterward; visual clearing is not proved. Subsequent screenshots can therefore contain stale control pixels. The original video report counts one transparent cleanup frame; zero performance frames were sent. Its subscription cleanup could renew after the TTL-zero request; the runner now disables renewal during teardown, but that correction must be tested before claiming verified unsubscribe.

A traced Rumba event numbered 0x1ee is **not** HMI desired-sink event 0x1ee: interface 0x7d/item 1 maps to HMI event 0x95 through the mapping table at 0xb1da24. The two CAN probes derived from that mistaken association provide no windshield-selection proof and are excluded from car work.

Normal small-content HUD rendering is now demonstrated. Larger custom content, ordinary HUD video selection, and visual cleanup remain separate unpassed gates. No new car execution kit is admitted by these results.

## Fresh-boot follow-through

The original performance artwork renders through the ordinary external path when resized to 150×36 (`normal-size-150x36-hud.png`). Subsequent 150×72, 300×72 and 408×132 screenshots retain the previous small drawing; those mixed runs cannot prove a fresh larger image. A separate cold boot displaying only the 408×132 fixture shows no performance artwork (`cold-perf-hud.png`). This removes the stale-small-image ambiguity for that case.

An ordinary opaque-black replacement followed by graph notification removes the small custom tachometer. However, the emulator leaves a clipped fuel-icon remnant; this is not correct full display restoration, and the workaround is not proposed for the car. The upstream renderer documents unimplemented 2D drawing and other GPU limits, but the exact cause of this artifact is not established.

The video cleanup recheck again receives selection 1/460×237, sends zero performance or cleanup video frames, withdraws the graph, removes its resource, verifies absence, sends TTL-zero unsubscribe and closes its sockets without renewal. No cleanup exception is recorded. A remote unsubscribe acknowledgment and correct visual restoration are not proved. The initial video text log survives, but its original JSON and cleared screenshots were overwritten during the recheck; the private archive labels the reconstructed initial report and separately retains the recheck.

Local preservation recheck confirms the entire graphics application still matches its original 008 hash. The generated auxiliary image differs from the pre-navigation lab image by exactly the one documented synthetic coding byte. No installed V1 or receiver file was accessed or changed.

Validation: `verify_hud_testbmp_source_008.py` passes all 256 selectors, 1,024 control records and two startup-source fixtures against pinned code/data. This independently demonstrates that the working factory-pattern callback consumes selector/RGB/enable, not an uploaded filename or resource ID. It is not an exhaustive proof that no other stock interface exists.
