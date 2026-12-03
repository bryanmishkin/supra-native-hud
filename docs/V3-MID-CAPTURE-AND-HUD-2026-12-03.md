# Mid capture activation, HUD pixels and Supra comparison

Exact BMW Mid now renders supplied red/blue cards on its HUD through the original application, following a **diagnostic runtime configuration**. This is a positive rendering control, not a stock external deployment proof. The corresponding isolated Supra008 run captures the supplied frames and renders them in the cluster; its fresh HUD output shows factory speed/navigation without those frames. The Supra full408×132 objective remains unproved and no vehicle installation is ready.

This supersedes the unresolved capture boundary in [the initial paired trials](V3-BMW-MID-PAIRED-2026-12-03.md). Original firmware inputs, installed V1/V2, startup files and physical vehicle state were preserved. No vehicle connection occurred.

## Capture-start cause, measured in exact Mid

Components remain3317 `005_012_004`,3318 `005_012_002`,3319/331A `005_012_001`,331B `005_012_000`. Application addresses below belong to this Mid build. Its application offset in `3318_full.bin` is native address plus `0x398f000`.

The original paired boot publishes link type **OABR (1)** through signalE1. The supplied external graph does not carry the embedded OABR bitmap expected by that branch. Consequently it negotiates a sink but does not reach the factory capture-on transition. Capture initialization itself succeeds: the observed return at270A14 is zero, not failure.

| Operation | Native evidence | Observed prerequisite / producer |
|---|---|---|
| Publish coding and link type |200DF2 publishes193 coding bytes as signal1 and record+C3 asE1|197-byte record arrives from function processor through1F1DF2/1F1E46; retained boot+C3=1|
| Decide graphic availability |37618/376A6; OABR helper376DC|APIX=0 accepts the bound video resource; OABR=1 checks an embedded byte vector. The supplied graph leaves that OABR graphic unavailable|
| Receive later link change |3727A stores aggregator+7E|It does not recompute availability for already-bound models. Setting APIX after binding did not activate capture|
| Factory capture-on transition |Transitions15112/15113, action1837 at62C0C|Requires PIP_Off, GS3_Kombi_On or GS3_HUD_On, and APIX_Link|
| Publish capture request |1515A2 publishes11A; subscriber1F72C2 calls270F88|Native action-dispatch return address5A527 observed after configuring APIX **before** model binding; no direct capture-start call in these runs|
| Start camera |Capture task270DFC calls270A3C|Initialized flag+6E is set; status query succeeds; not already active. Two buffers queued and driver start called|
| Welcome-video gate |270BDC/270BFA|Welcome-active byte+75=0 returns1, permitting direct start. Nonzero takes the deferred welcome path. This corrects an earlier working-note interpretation|
| Publish captured metadata |270C8C/270CC0→1F2182|Received headers and image rows change; capture task’s busy/flush flags are observed, not assumed blockers|

The emulator programs1152×480,24-bit capture with3456 bytes/row. The GPU interprets the same row storage as864×480 BGRA. In the Mid control, capture buffers at physical1194B000 and11AE0000 correspond to GPU sampler addresses194B000 and1AE0000. These are measured addresses for these boots, not portable constants.

## HUD prerequisites and their limits

The diagnostic publishes the existing coding record with navigation availability (byte20 bit2), HUD installed (byte30 bit2), and APIX (byteC3=0), then publishes projector statusD9=3 through the existing native publisher. Original values are retained and restored. These are debugger-scheduled native calls with temporary argument/register preparation. They **do not establish external configuration admission**.

Navigation availability is produced at34C22; HUD installation at22594. Projector status normally arrives through200378, the paired-link getter and recordAC; the retained emulator supplies status0. Mid's recipe supplies a remote display-module stand-in but no separate working HUD projector environment. Merely providing video input therefore does not establish a factory HUD baseline.

With those diagnostic prerequisites satisfied, the native statechart enters `TS_Navi_Switch.r.HUD`. Transition4765 and its related transitions invoke action517 at151444, which publishes22C=1 and dispatches it. The receiver then requests **selection0,277×160,scale1** itself. Action516 at151422 publishes22C=2 to return to cluster. The test does not manufacture a B009 request or directly call the sink setter.

Run10 establishes a factory-only41km/h HUD before binding the external graph. Runs07/10/11/12 show supplied red/blue cards on that HUD. Mid's capture is800×480; the negotiated input is277×160. Neither number establishes the Supra408×132 acceptance target.

## Six boundaries, with separate evidence

| Boundary | New Mid result |
|---|---|
| Receiver requests sink |Native B009 sequence1→0→1, with0 requesting277×160;22 matched Guidance replies in each passing diagnostic HUD run|
| Native capture starts |Factory action1837→11A callback→capture task; IPU camera/channel enabled|
| Intended source is consumed |Monotonic source IDs, explicit plane0 and alternating source colors are logged|
| Receiver storage changes |Read-only snapshots show matching header IDs and BGRA rows in the capture buffers|
| GPU samples changed data |Run10 replay observes827 actual shader sample callbacks covering424 distinct source IDs. Every sampled ID and first pixel matches the source log; both capture buffers feed target19419000|
| Fresh HUD contains supplied pixels |Accelerated live screenshots show both colors. Unchanged-command CPU replay produces826 custom HUD resolves and44 red/blue alternations. This is not a claimed physical refresh-rate measurement|

The CPU replay executes the recorded shaders; it does not replace textures, scene geometry or display destination. Its active images differ from the live accelerated renderer by at most one channel level on963 pixels; black baseline/cleanup match exactly. Do not describe the two rasterizers as universally pixel-identical. All GPU chunks in run10 form a complete stream with no incomplete tail.

Source input remains **file-backed modeled CSI**, not demonstrated real head-unit Ethernet video delivery. The debugger is a discovery/configuration tool here, not a V3 deployment architecture. No arbitration, endurance or car-readiness claim follows from these bounded controls.

## Cleanup and failed controls retained

- Run11 withdraws the graph and confirms the owned resource absent while keeping the diagnostic HUD configuration. The entire supplied-card region exactly matches its prior factory baseline. Five pixels at the factory speed graphic's lower edge differ by one color level; no colored card pixels remain. It stops before the native projector shutdown delay completes, so its final frame is not called an exact original-state restoration.
- Run12 waits for the shutdown delay after restoring the original coding/projector values. Its final HUD matches the original black baseline pixel-for-pixel. The intermediate configured baseline includes a transient factory “Instrument cluster” notification, so its disappearance is not misclassified as a custom cleanup defect or an exact intermediate baseline match.
- Run02 is an invalid instrumentation attempt: a diagnostic observer exception paused the guest. It does not reject the native path.
- Run08 is an invalid Supra transfer attempt: the client connected before service advertisement; the inherited recipe also selected a different input file. Run09 waits for the actual B006 offer and records the corrected capture path.
- Historical result scope strings in runs03–07 incorrectly say no register/state writes. Their diagnostic actions are present in the observations. The ledger explicitly corrects that claim; runs08 onward freeze the runner source and record the selected diagnostic modes.

All passing runs decode a real resource-absent response after removal. Process termination is separately recorded; it is not substituted for protocol cleanup. Missing/stale screenshots are explicitly unavailable, including an unchanged cluster frame during a later HUD-only phase.

## Exact Supra transfer and structural difference

Run09 uses the unchanged008 application, SHA256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`, in its own emulator state. It adds no diagnostic application publications. Existing Supra kernel/timing/coding/projector adaptations remain disclosed; this is not a physical-stock-configuration claim.

The native capture chain is action289 at2A7086→publisher1A6744 (signal126)→427594→10E91E. Off reaches10ECB0. Both were observed. Received buffer headers/colors change and supplied cards appear in the cluster. The unchanged-command GPU replay observes398 actual video shader samples covering388 distinct source frame IDs; all IDs, planes and first pixels match the source log. Deliberate simulated speed changes produce fresh HUD51/41km/h output with a factory navigation arrow. B009 remains selection1/460×237; destination1EE remains0. All22 Guidance responses match; the resource is removed and checked absent.

The comparison decodes **all15,794 Mid and10,052 Supra transition records**, with the state-name ranges validated against their indices. Mid has the navigation KI/HUD switch, GS3_HUD states, named request action and `PiPNaviHUD` consumer. Those specific structures are absent from Supra's2736-state table; Mid has3650 states. Supra retains the downstream1EE subscriber/sink machinery already tested, but that is not the missing Mid policy/consumer. The same coding bits and addresses must not be transplanted between builds.

This explains why the working Mid prerequisite set does not by itself produce Supra HUD video. It does **not** prove that every alternate Supra interface or unnamed implementation is impossible. No new external writer of1EE or full-area consumer has been demonstrated. Existing TestBmp/named-provider findings remain unchanged. No owner intervention is required for the completed experiments; additional vehicle work is not requested by this result.

## Reproduction and retention

Run from the surrounding workspace, not only the Git checkout:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/bmw_mid_emulator/capture_trial.py --root . --out /absolute/new/run-directory --observe --diagnostic-apix --diagnostic-hud
work/analysis-venv/bin/python work/supra-native-hud/tools/bmw_mid_emulator/capture_trial.py --root . --out /absolute/new/supra-directory --family supra-mid --observe
work/analysis-venv/bin/python work/supra-native-hud/tools/bmw_mid_emulator/compare_navigation_charts.py --root . --output /absolute/new/comparison.json
work/analysis-venv/bin/python work/supra-native-hud/tools/bmw_mid_emulator/replay_capture_evidence.py --root . --run /absolute/completed/run-directory
```

Private evidence root: `outputs/v3-mid-capture-condition-2026-12-03`. It contains per-run runtime hashes, compatibility-patch manifests, launch environment, helper identities, matched protocol bodies, snapshots, frame IDs, original input hashes, frozen runner sources for final runs, GPU chunks/replay and failure records. Mid runtime retains the two existing kernel compatibility patches100CB58B/10028D72. Original3318 application instructions and the protected eight Supra source files remain unchanged.

V4 independently measured the Mid red/blue screenshots and received the native activation/Supra comparison handoff. Its CarPlay and full-width cluster investigation was not duplicated. Firmware and private profiles remain outside Git.

### Verified private backup

[Drive recovery control](https://drive.google.com/file/d/1YTeDTRxGO9TsgYaHqace8KYs_uokxuMa/view) contains the four data-part links, exact checksums, restore/verify tool and this engineering report. The222,871,679-byte evidence ZIP maps2174 files onto1574 unique payloads, including isolated runtime copies, original GPU chunks, all run evidence and a source bundle at commit `ac50888`. Its SHA256 is `27e74fc2145e9d035cc5406126e737089e4d230be45d45550c617b13b4ebada9`.

All four uploaded part sizes/MD5 values match the local files. The restore tool joined the local parts, checked the full ZIP hash and verified every unique payload. The8142-byte recovery control also passed Drive size/MD5 read-back; SHA256 `75c6b058df238e4d072614a3c58a269a2ed8c78733f15534f03c871983ae855f`. Original evidence remains locally available; no source or recovery content was removed.
