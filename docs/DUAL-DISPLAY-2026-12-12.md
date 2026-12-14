# Dual-display development ledger — 12 December 2026

## Baseline and preservation
- Handoff read in full. Latest local and remote v2-ux: d629253413567299cd4ea94ad08f1aa5c4ff5d19.
- Isolated branch: feature/dual-display-20261212. Nine-layout 2.4.7-horizontal baseline; installed 2.2 remains unchanged.
- Other worktrees, unpublished tools/v22_settings_ux and V4 remain untouched. No vehicle access.
- Drive source folder is private. Downloaded separation evidence matches its published SHA-256.

## Feasibility evidence reused
- December 8: 231-pixel geometry reaches cluster only; HUD-only demonstration changed factory coding and is not a qualified app setting.
- December 11: stock graphics application simultaneously renders HUD bitmap and separate cluster PiP panel. The compact strip stays mirrored. Active model detachment is not reliable cleanup.
- Existing full withdrawal restores both complete displays. New experiment will test fresh cluster-only construction and controlled withdrawal/reconstruction transitions.
- No product mode or physical readiness claimed.

## Milestone 2 — actual receiver lifecycle
- lifecycle-01 refused/failed before receiver startup completed; no rendered result. Original failure retained.
- lifecycle-02 executed all transitions and exact cleanup, but captured a transient factory menu as its baseline. Rejected as an acceptance run.
- lifecycle-03 requires six consecutive complete-frame matches against the retained factory baseline before drawing. Fresh cluster-only content works; HUD is pixel-identical to factory baseline. Distinct simultaneous panel/HUD works. Seven full withdrawals restore both entire displays byte-for-byte as RGB.
- Source 460x237 input yields changed panel bounds [829,125,1243,344) (414x219). This is an emulator video input, not native Screen transport proof.
- Road-only native presentation repositions its mirrored strip and adds a native frame. Empty-cluster comparisons are therefore not the right independent panel-removal oracle. lifecycle-04 adds matched Mirror controls for exact comparison; previous failures retained.
- The source index60 in lifecycle-02/03 is the existing shift-settings preview, not tach telemetry. lifecycle-04 uses tach indices30/50.
- HUD-only with cluster Factory Only remains unsupported by the qualified application paths. Previous coding-modified demo is not an authorized solution.

## Milestone 3 — native cluster profile and dashboard components
- lifecycle-04 passed all complete-frame checks: fresh cluster-only, simultaneous displays, independent panel removal, and eight exact two-display restorations. Factory pixels outside the measured custom regions were unchanged in this fixed scenario.
- Native metadata type 8402 was the wrong profile for this receiver scene. The failed mixed-profile run remains preserved. A fresh type 4402 run, using the retained native-derived C++ metadata serializer, changed 9,141 cluster pixels for A→B; the corresponding convenience-encoded same B changed zero pixels. No receiver patches or debugger used.
- C++ Performance, Vehicle Health and Custom four-field dashboards use the existing ten metric definitions, provenance/freshness rules and unavailable values. Independent settings serialization defaults to Mirror and rejects malformed/untrusted files. No production worker/menu integration yet.
- Twenty source frames through native 4402 metadata, including repeated unchanged health frames, corresponded to changed/unchanged receiver panels. HUD input comparisons and exact full-display cleanup passed. Source-loss alone retains stale cluster pixels; explicit withdrawal remains required.
- Host video pacing median 211.52 ms, p95 226.23 ms. The 6,267 ms maximum includes intentional producer silence/withdrawal; this is not a continuous refresh bound or photon latency. Dashboard source changes were supplied once per second. Host renderer CPU averaged 0.014001 ms/frame in its component test, not target performance.
- Separate renderer and bounded Screen qualification probe compile for QNX ARM EABI5 using the retained licensed GCC 4.4.2 SDK. All strong import names resolve against retained libraries; version resolution and target execution are not asserted. Initial build/audit failures are retained.
- This is a development milestone, not an installation candidate. Continuous Screen ownership, factory handoff integration, native menu wiring and an upgrade/rollback transaction still require implementation and qualification. HUD-on/cluster-Factory-Only remains unsupported by the established road-image interface.

## Milestone 4 — larger dashboard and actual native Screen
- 460x237 source dashboard exercised through stock paired receiver: 120 stages, 1124 active sends, exact paired HUD matches, zero factory changes outside measured custom regions, exact complete-display cleanup. Active host send gaps median112.433ms/p95132.301ms/max261.469ms at nominal10Hz. Source changes were once per second; these numbers do not establish photon latency or per-frame displayed refresh.
- Default head-unit emulator Screen configuration exposed one display. A disposable copy using retained secondary-display/pipeline configuration exposes primary1440x540 and secondary800x480. Original inputs remain unchanged; this is a configured emulator, not a physical validation.
- Original native QNX Screen operations created an owned secondary window, posted30 frames and released the context in screen-native-05. Earlier01 launcher failure,02 single-display refusal,03 successful inventory and04 startup timeout are preserved. No receiver patches, debugger, vehicle access or installed-file changes.
- Native My Vehicle callback source and generated menus now implement independent cluster modes/layout/field persistence. Host callbacks pass owner/focus validation, all40 slot choices, file failures and preservation of all eight HUD settings. Native menu visual execution is pending. HUD-on/cluster-FactoryOnly remains unavailable.
- Production worker/supervisor integration, continuous producer ownership, real menu execution and install/rollback qualification remain pending. Native Screen posting and receiver rendering are separate demonstrated pieces, not yet a connected production application.

## Milestone 5 — production integration and native menus in progress
- Integrated separate cluster producer into worker/supervisor under an explicit build flag. The parent publishes bounded nonblocking snapshots; existing single diagnostic owner serves the union of selected metrics. New cluster preferences have their own namespace; absent settings retain Mirror. No installed files or firmware changed.
- Five QNX artifacts compiled in isolated SDK build-runtime-02: supervisor, worker, cluster producer, production menu and observation-only rehearsal menu. These are development builds; final static audit and integration qualification remain pending.
- Real host process tests found ENOBUFS on a full datagram queue and terminal acknowledgment being overwritten by peer closure. Both defects fixed; final pass-04 publishes without blocking (maximum1ms in this host run), reports990 dropped snapshots, checks inherited descriptors, missing executable, unclean/no acknowledgment and stale messages.
- Sixteen real loopback TCP/UDP controls pass for the continuous DisplaySink client, including fragmented/combined records, source validation, lease expiry, disconnect, and zero-duration continuous ownership. This is a transport fixture, not physical service acceptance.
- Actual native HmiMain3D displays the cluster pages and accepts knob selections for Independent, Health, Custom and custom upper-left Road speed. Read-only observation records canonical persisted bytes. An owned emulated HMI restart has been requested; post-restart persistence is not yet asserted.
- Paired receiver execution of the combined production worker/producer is next. No vehicle-loadable installation qualification claimed at this milestone.

## Milestone 6 — integrated native service and persisted menu evidence
- Native HmiMain3D knob actions saved Independent/Custom with upper-left Road speed. Its owned emulator restart retained the exact canonical preference bytes in 19 subsequent observations. Dashboard Off survived and was reenabled through the native action; seven other preferences remained unchanged.
- Integrated worker/producer run05 completed all six bounded cases and restored both complete displays. A native service Offer bundle exposed a strict-parser bug; the parser now validates and ignores complete Offers without granting or extending a lease. Nineteen transport controls pass. Prior failed runs are retained.
- Pixel audit of 152 integrated/endurance images found zero changed factory pixels outside the previously measured custom regions. The earlier visual suggestion of missing factory text was incorrect; RGB originals and hashes settle it. The original M04 audit did not contain this assertion; the new audit explicitly adds it.
- Run05 nevertheless failed configuration-to-visible correspondence: received Health/Custom bytes differed, but screenshots retained a previous Performance panel. Counter-seed control06 did not cure it. Fresh receiver run07 displays Health then Custom through one continuously running worker; subsequent run08 displays Performance with oil temperature. This intermittent lifecycle boundary remains under investigation; successful cleanup alone is not acceptance.
- Native Screen execution, host-boundary integrated worker/receiver execution and physical video routing remain separate claims. No vehicle-ready dual-display installation package is claimed.

## Milestone7 — integrated endurance, failure boundary and review kit
-90s continuous production-worker/producer run used an actual local admission socket and refreshed supervisor heartbeat fixture:822 cluster posts,845 HUD uploads, exact final two-display baseline. Layout updates remained visible. A prior90s parked-mode attempt correctly refused before drawing; the30s parked limit was not weakened.
-57 active-window simulated shift crossings matched: baseline ACK median12/max18ms, dual14/24ms, and a250ms cluster Screen delay12/21ms. Initial failed baseline port control is retained; the baseline was changed only at its disclosed host loopback port boundary. Production acquisition/optical latency are not measured by this fixture.
-Existing cooperative factory handoff returned CLEAN in32.729ms. Screen failure after10 posts and650ms delayed posting both released the child, withdrew owned resources and restored both complete displays. Unknown-child/no-ACK/unclean outcomes still cannot claim CLEAN. Existing supervisor quarantine semantics remain unchanged; no claim of automatic recovery from every child failure.
-Native Screen window identity corrected from an arbitrary process caption to the retained qualified numeric ID268444457. Original QNX Screen execution posted30 frames with that identity and released the context. Target worker/supervisor/helper/production menu all compile; final transitive library/name audit passes. Physical video-output routing remains unmeasured.
-Stale-panel diagnosis narrowed: boot04 logged6 native gh_VC_StartCapture failures over9 starts. Fresh boots05/06 logged none during observed capture sequences. Replaying the old SD-failure producer followed by corrected Health/Custom did not reproduce the retained-pixel failure. Trigger/recovery remain open; no receiver patch or fabricated success flag.
-Final saved-pixel audit covers21 integrated test directories, with no factory-region changes outside measured custom regions.44 actual paired screenshot samples are retained with hashes/timestamps and derived GIF sequences; these are emulator telemetry fixtures, not live-car recordings.
-The review kit is target-compiled development output with exact2.2/2.3 component rollback. It explicitly refuses installation readiness. Native capture recovery, complete target output routing, integrated supervisor mode changes and a three-component upgrade transaction remain qualification gates. Existing release/installation selection remains unchanged. See the full review report.
-All owned emulator processes stopped normally; originals remain unchanged. No vehicle connection, startup change, deployment, firmware modification or new diagnostic owner.

## Verified retention
Milestone7 was downloaded from Drive:41,806,471bytes, SHA256 `4be57e15083e3070668bdd8fbccd921e32e12c99d7ea14284610d16a77a986f2`. All5,315 ZIP entries verified; nested review-package checks passed and1,181 source snapshot files matched Git blobs. The final closed emulator logs contain capture start/stop counts9/9,9/9 and7/7, with failures6,0,0 respectively. The earlier capture-count report sampled still-running logs; the final report pins the stopped logs. [Recovery receipt](evidence/dual-display-private-recovery-20261212.json).

## Capture failure follow-up

- Reproduced first-start success followed by error59 in capture-rootcause-01 and08, with actual stale title pixels. Native task and stop tests prove failure latching and skipped activity cleanup after a failed start.
- capture-rootcause-09 traces the decisive native race: clear returns74, callback rearms during stopping, stop returns0 while activity remains59, and the next capture start returns59. Custom retains Health in all three active screenshots; exact full-display withdrawal still passes.
- Detailed traces sometimes alter occurrence. Clean controls are retained alongside the failure, including a separate short-handoff producer-initialization failure. Read-only debugger stops and the host plugin are observation tools, not acceptance performance claims.
- Added a native-title acceptance guard so the integrated harness rejects this stale-panel result instead of ending on transport/cleanup success. No production source, receiver instruction, original input or installed build changed.
- [Diagnosis, evidence boundaries and remaining recovery requirement](DUAL-CAPTURE-RACE-2026-12-12.md). Private checkpoint M09 was uploaded/read back during investigation; the final checkpoint and updated index retain the later traces and native tests.

M10 recovery verified: 51,647,583 bytes, SHA256 `72160efedf253a46716fab49f65fe91167194fc2ca93c777d5285ee13ccc3be5`; all 2,784 ZIP members and 1,958 nested source files match after downloaded readback. The updated 10-archive/10,267-member index also matches its downloaded SHA256. Engineering commit `091b08ed9bad06e02c76340fc7f075b9eac33868`. [Verification receipt](evidence/dual-capture-private-recovery-20261212.json) · [Private artifact index](https://drive.google.com/file/d/1aTHnDuzQDM-VpugO3LdwcvtILI7NVGKL/view).


## Emulator qualification checkpoint (in progress)

- Original FP native MIPI start/stop code writes the display-chip output-control register. The old emulator stores those writes but continues CSI0 frame events independently. An isolated QEMU build connects those two peripheral models; receiver application bytes remain unchanged.
- Three observed cycles now clear the capture activity successfully (0), retain the drain return209, stop with IdleActivity76, and restart successfully. Performance/Health/Custom title comparisons and complete two-display restoration passed. This is not yet acceptance: an unobserved repeated-transition run still recorded one capture-start failure. The peripheral connection alone is therefore insufficient qualification.
- Actual resident/worker/producer integration found a separate application bug: helper stdout contaminated the worker's strictly parsed terminal record, causing quarantine on configuration changes. The child now redirects stdout diagnostics to stderr before exec. The strict worker result parser is unchanged. Process-boundary controls pass, including four retained helper diagnostics, clean/unclean child outcomes, no-ACK/exec failure and nonblocking queue drops.
- Corrected target artifacts built in build-runtime-05; the complete retained-library name/import audit06 passes. These are compiled artifacts, not installed or target-executed qualification.
- Continued work tests the native FP-to-GP stop timing without debugger pauses and the supervisor's mode/factory/restart sequence. Both successes and failures remain retained. No vehicle or other worktree changed; installation selection remains unchanged.

## Qualification follow-through

- Four full supervisor sequences (06/07/09/11) pass 23 states each, with 162/214/169/160 cluster posts, six acknowledged factory handoffs, preserved settings/permanent enable and exact complete-display restoration. Source and fixture boundaries are explicit in the current report.
- Read-only edge tracing found pending interrupts during both healthy and later-failed operation. It does not establish the failure's root cause by itself. The failing control spans 203.548 GP seconds versus 122.745450172 FP seconds over 200.469528 host seconds.
- The subsequent requested 90-second run was stopped by the new native-supervision guard after 26.71 seconds/240 posts. Native SPI return209 preceded entity2 supervision failure and reset requests. The earlier 792-post run also contains reset requests and is rejected as endurance qualification.
- Existing edge-hold, GP instruction-clock and FP adaptive-clock controls fail the exact factory baseline; no dashboard drawing was started in those runs. These alternatives are retained, not adopted. No additional watchdog suppression or receiver instruction change was introduced. The pre-existing emulator watchdog action setting does not make a logged software reset request acceptable.
- Target build05/audit06 contains the tested helper-output correction. Review-kit-02 preserves exact2.2/2.3 rollback and settings/startup requirements, with installation_ready=false. Coherent paired timing and sustained capture, physical Screen routing, and the combined installation transaction remain separate gates.
- [Current report and hashes](DUAL-EMULATOR-QUALIFICATION-2026-12-12.md). All owned paired boots closed; original inputs remain unchanged. No vehicle or other worktree modified.

## Final bounded qualification follow-up

- Extended the second edge-hold initialization window to240seconds because the first run reached a correct cluster while retaining a native HUD warning. The second run still never matched the full factory baseline; its HUD stayed blank. No custom drawing started.
- Corrected the emulator hold option to defer the mapped GPIO level together with its interrupt. This original i8-oriented option previously exposed a future level before accepting that edge. The change is opt-in and remains only in a private QEMU copy.
- Resident15 then passed all23states with164posts and no reset request. Resident16 subsequently failed after2.19seconds/19posts in its requested90second Custom hold, with a native reset request. It is rejected. Five successful short lifecycle sequences therefore do not qualify sustained operation.
- Review-kit-03 includes the corrected target artifacts, exact baseline rollback and the final report. It remains installation_ready=false; physical transport and combined permanent-install transaction are not promoted. All owned emulator boots are stopped.

M12 and M13 private recovery archives and the13-archive artifact index are verified by downloaded readback. M13 includes2,589entries, both updated review packages and1,966Git-matched source files. [Verification receipt](evidence/dual-qualification-private-recovery-20261212.json). The final checkpoint is documentation/retention only; no installation readiness or native-supervision failure is waived.

## Bounded next-car preparation and serial decision

Native QNX guard clean/early-exit/hang cases now pass, as do 94 interrupted exact-package transactions and five refusals. The self-contained controller verifies all eleven phases offline. The first failed native guard controls are preserved; the successful run supplies only the missing temporary-filesystem namespace in the disposable emulator. No production guard behavior or installed files were bypassed.

Serial receiver controls still fail: one before baseline with a native observation plugin, one after 90 seconds and 981 posts during a handoff, and one before baseline after a newly verified emulator request-hold correction. The correction enforces the model’s existing 300 µs deadline across wake callbacks; 1,647 level changes then respect it, but initialization remains unqualified. The exact next prerequisite is paired native startup/handshake/supervision qualification, followed separately by physical secondary Screen routing and a normal-boot bounded trial arrangement. The package remains execution-disabled. [Current report](DUAL-NEXT-CAR-2026-12-12.md) · [Sanitized evidence](evidence/dual-next-car-qualification-20261212.json).

The final native run05 executes the exact normal target guard binary, with 30,152 ms clean shutdown, 122 ms early failure and 38,114 ms forced/unknown-cleanup containment. Earlier embedded-source execution remains separate. Package execution is independently refused before any Remote object exists. M16 source/packages and its artifact index were downloaded and verified; final run05 evidence is retained in the subsequent checkpoint.

## Resumed car-readiness engineering

The goal remains active. Native ARM64 host runtime now passes its pipe and initialization checks; original FP timing rendered981posts through a90secondhold but later failed capture restart. Native capture-buffer/GPR contracts and a normal-boot trial guard are under qualification. Failed runs and disproven single-buffer gating are retained; see [current evidence](DUAL-NATIVE-HOST-2026-12-12.md). No vehicle work occurred.

## Startup and SPI follow-through

Run23 closes the actual embedded120second deadline in one paired boot:1,033posts, nine states, child exit0, exact full-display restoration, unchanged permanent enable and no forced termination. First sequence991posts/23states passed. A later capture start failed after the restarted90second hold, so the complete test remains rejected. Runs20–22 are failed factory baselines, not graphics tests.

A new transfer audit retains original acknowledgment evidence and refuses missing/truncated alignment. The actual paired SPI register implementation also demonstrably retains interrupt state across disable, unlike the retained upstream QEMU soft-reset contract. The optional correction passes focused generated-C controls; run24 tests its paired effect separately. Pixel-progress checks now distinguish continued helper posts from a frozen receiver image and avoid the one-second source/sample alias. [Report and scope](DUAL-SPI-STARTUP-2026-12-12.md). No vehicle work or installation selection occurred.


### Serial completion and fresh-boot mismatch

- Run32 passes55states/3,109posts, both90s update holds, actual120.116s guard and exact restoration of both full displays. Identical fresh boot33 fails before custom drawing, after104 acknowledgments. Both outcomes are retained; the stationary gate remains closed.
- M25 was uploaded and downloaded back:2,331 manifest entries, both61-file upgrade packages and exact source9c19b4c verified. The25-archive index matches downloaded bytes.
- Consolidated the current next-car handoff, separating120-second trial qualification from permanent activation and documenting both candidate and rollback restarts. No vehicle operation occurred.
- Read-only native FP IRQ observations exposed missing enable-set/clear alias behavior in the peripheral model. An actual Thumb-driver/extracted-C test reproduces the old bad query/masking and verifies the corrected aliases/pending ownership. Model24 changes only that emulator behavior; run34 is the first complete paired control. The original noisy trace and all failed boot evidence remain retained.

## Repeated native lifecycle qualification completed

The external-interrupt correction passes runs 34 and 35, two fresh boots using the same model24/shared-clock07 binary. Together they complete 110 states and 6,112 posts, four 90-second changing-image holds, two actual guard deadlines (120.075 / 120.068 seconds), factory handoffs and restart. All 12 complete HUD/cluster cleanup images match the original baseline. There are zero native capture-start, SPI-wait209 or supervision errors; no receiver patch, debugger or forced callback is used. Original inputs are unchanged.

`qualify_stationary.py` independently verifies both closed runs, exact application identities, identical model/configuration, visible progress, deadline/result ownership and pixel restoration. All nine checks pass. The resulting receipt qualifies only the bounded stationary-trial/recovery controller, not permanent activation or physical routing. Earlier successes without a passing repeat and all failed controls remain retained. [Current handoff](DUAL-NEXT-CAR-2026-12-12.md) · [Sanitized measurements](evidence/dual-repeated-stationary-20261212.json).

The selected `upgrade-kit-09` is built from source snapshot `8060729` and carries the exact repeated-run receipt. All twelve offline CLI phases, all three checksum manifests, ZIP readback and 110 interrupted bounded-trial/rollback cases plus 14 refusal controls pass. Permanent activation remains refused. The separate read-only Screen inventory and exact installed2.2 menu/runtime rollback are included. [Machine-readable trial selection](DUAL-NEXT-TRIAL.json) · [Package validation](evidence/dual-trial-package-20261212.json). The production deployment selection remains unchanged.

M27 is retained privately and verified after download: all2,301 manifest entries, both complete nested packages and exact Git source snapshot match. The27-archive machine-readable index also matches downloaded bytes. [Recovery receipt](evidence/dual-final-trial-private-recovery-20261212.json). All owned paired boots are closed; installed2.2, settings, startup, firmware and concurrent work remain untouched. The next step is the separately authorized120-second stationary routing/runtime trial with exact2.2 restoration, not another emulator inventory or a permanent-install claim.

## Physical trial — 14 December 2026

Two authorized normal-boot trials showed Mirror but ended in owner-reported unexpected iDrive restarts. The repeat failed without an Independent selection. Original persistent trip generations 38/39 and failed observation attempts are retained. RAM guard completions were lost; no automatic clean-stop claim is made. Reviewed post-reboot recovery restored exact 2.2/menu/settings/permanent enable, and the owner confirmed the restoration restart. The candidate is suspended pending a reboot-resilient trace and native exit/recovery diagnosis. [Full report](DUAL-CAR-TRIAL-2026-12-14.md).

M28 private recovery is verified by downloaded readback: all 2,996 manifest entries and the exact committed source archive match. The cumulative 28-archive index is verified and marks the candidate suspended. [Receipt](evidence/dual-car-private-recovery-20261214.json). No further vehicle action occurred after confirmed 2.2 restoration.
