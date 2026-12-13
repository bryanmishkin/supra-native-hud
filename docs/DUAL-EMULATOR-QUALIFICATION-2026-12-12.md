# Dual-display emulator qualification — 12 December 2026

**The supervisor integration is working, and a real helper-output bug is fixed. Sustained paired-emulator qualification is still failing. This is not a car-installable dual-display release.** Installed public 2.2, the prepared horizontal candidate, settings, permanent startup, original receiver inputs and V4 are unchanged.

## Application fix and actual integration

The cluster helper inherited the worker's stdout. Its diagnostic lines entered the supervisor's strictly parsed terminal-result stream. A mode change could therefore finish native cleanup but still quarantine the application because the worker result was no longer a valid standalone record.

The child now redirects stdout to stderr before exec. The supervisor's strict result parser is unchanged. Real process tests retain four helper diagnostic lines on stderr and none on the terminal-result channel. Clean and unclean child outcomes, no acknowledgment, failed exec, descriptor ownership and a full publication queue remain checked. The queue control dropped 990 snapshots with a measured maximum 1 ms publication call; this is a host observation, not a target deadline guarantee.

Five actual resident/worker/helper runs passed 23 recorded states each:

| Run | Cluster posts | Scope |
| --- | ---: | --- |
| resident-receiver-06 | 162 | Original receiver application; read-only GP observation plugin, no debugger |
| resident-receiver-07 | 214 | Same boot; repeated complete sequence |
| resident-receiver-09 | 169 | No GP plugin or debugger |
| resident-receiver-11 | 160 | No GP plugin or debugger; peripheral ready-edge observation |
| resident-receiver-15 | 164 | Atomic GPIO-level/interrupt hold experiment; no GP plugin or debugger |

Each sequence covers Mirror, Independent Performance/Health/Custom, HUD-off cluster-only, all-off, return to Mirror/Independent, six alternating radio/navigation handoffs, withheld acknowledgment, resident restart with persisted Custom settings, and exact final RGB restoration of both complete displays. Original setting bytes and permanent-enable sentinel remain unchanged. Layout titles are compared against actual receiver screenshots; this is not a claim that every numeric frame was independently matched pixel for pixel. Telemetry, Screen forwarding and the factory caller are disclosed host fixtures. These runs do not execute the physical head unit's video-output transport or every factory warning.

## Peripheral omission and remaining failure

The original function-processor application issues native MIPI start/stop writes. The old peripheral model stored these writes but continued graphics-processor CSI0 frame events independently. A new isolated QEMU build connects the modeled MIPI source state to CSI0 events and pixel capture. Other display DMA channels and receiver instructions are unchanged. Exact native packets/callers, input hashes, the source diff and build commands are retained in `mipi-native-audit-01` and `capture-model-build-*`.

Three observed cycles cleared the activity with return 0, preserved drain return 209, stopped with IdleActivity 76 and restarted with return 0. This fixes the missing modeled connection in those tests; it does not establish a complete physical display-chip model. The earlier failure remains: clearing returned 74, a callback rearmed during stop, and the next start returned 59 with stale pixels.

Longer tests still lose native progress. In `capture-link-control-01`, after the passing resident sequence, the receiver logged repeated `gh_SPI_Wait: 209`, then supervision failures for entity 2, rendering at approximately 5 FPS after approximately 115 FPS, and two `WDGM RequestReset` messages. The guarded endurance test stopped after 26.71 seconds of source progression and 240 cluster posts. It did not complete its requested 90-second window. Raw return 209 is retained without assigning it a new error-name interpretation.

An earlier 90-second run produced 792 posts and restored both displays, but its boot also contains two native reset requests. It is **not accepted endurance evidence**. Likewise, a short successful sequence does not make the rest of its boot valid after a reset request. The harness now rejects reset-requested execution instead of accepting surviving images and cleanup alone.

## Concrete alternatives tested

| Experiment | Result / boundary |
| --- | --- |
| Existing one-edge/pending-interrupt hold option | Failed the 70-second exact factory-baseline wait; no application drawing was started. Retained as an incompatible configuration, not adopted for Supra. |
| Graphics processor instruction clock | Failed the exact factory baseline; incomplete native state and speed 0. Rejected. |
| Function processor adaptive instruction clock | Failed the exact factory baseline; repeated native SPI wait errors and no accepted application events. Rejected. |
| Original scheduling plus MIPI bridge | Passes full resident sequences, but subsequent sustained operation can trigger native supervision failure. Not sufficient for installation. |

Ready-edge observation proves that new levels can arrive while the previous interrupt is pending. This also occurs in healthy execution, so it is not sufficient causal evidence. In the failing control, the observed GP timestamp span is 203.548 seconds while the FP virtual-clock span is 122.745450172 seconds, over 200.469528 host seconds. These spans establish divergent time domains, not an exclusive explanation for the reset. The boot recipe runs FP with fixed instruction timing and GP with a different clock basis. Simply changing one clock or borrowing another receiver family's edge-hold setting did not produce a qualified paired boot.

The remaining emulator requirement is a coherent FP/GP timing and handshake model that preserves native initialization, SPI progress and supervision throughout sustained capture and subsequent stop/restart. It cannot be closed by suppressing the watchdog, ignoring stale pixels, forcing activity state, or calling a shorter run endurance. No such bypass was made. No new receiver firmware instruction changes were made; the prior prepared kernel/peripheral accommodations remain disclosed.

## Longer initialization and atomic-edge follow-up

The first edge-hold run's final cluster exactly matched the factory baseline, but its HUD retained the native refuel warning. A second run was therefore allowed a bounded 240-second initialization window, still requiring exact factory pixels and valid supervision. It did not qualify: the factory HUD remained blank, with no custom drawing started. This was not rejected merely because a warning took longer than expected.

The existing hold option also updated the mapped GPIO level before deciding to defer its interrupt. An isolated model correction now defers the complete input event before changing either. That experiment reached the exact factory baseline and passed resident-receiver-15's 23 states with 164 posts and zero reset requests at its completion. It is not sufficient as an endurance fix: the following full-resident run16 reached Custom, then observed a native reset request 2.19 seconds into its requested 90-second sustained phase (19 posts in that phase, 72 total). Its result is false, all original inputs match, and the failed evidence is retained. There is no claim that a 90-second run passed under this model.

## Target artifacts and car decision

Later bounded preparation is recorded in [the next-car report](DUAL-NEXT-CAR-2026-12-12.md): two more 23-state passes, an actual 30-second guarded cleanup, native QNX process tests and a 94-case exact transaction rehearsal. Serial follow-up still fails native supervision/initialization. A request-line timer defect was measured and corrected in a private QEMU copy; its corrected timing did not qualify the receiver. These results supersede the earlier pending guard/transaction statements without closing the capture gate.

The fixed application was compiled using the retained isolated QNX 6.5 / GCC 4.4.2 SDK. All four artifact import/library-name audits pass against retained target libraries. ARM32 little-endian EABI5 executables use `/usr/lib/ldqnx.so.2`. Static linking evidence is not execution on the car.

| Artifact | SHA-256 |
| --- | --- |
| Worker | `6973786c55788afa37c364f4554e071b273aa1204458f660ea4f113a696a760a` |
| Supervisor | `ff931121344957bc84d6252286d2c50f834ffbcae3d92c13facb38217c508293` |
| Cluster helper | `96ea16a2b3cdcdd992252b24e51bfa21171d20fa4f98f28c18574a619b04c5c8` |
| Production menu | `6de9f4b15f33a1e1cb9949e02a9a66d33f4f459c320d01a6c2658fa0656afb17` |

`review-kit-03` updates the compiled candidate and includes exact public 2.2 and prepared 2.3 rollback components. Original `review-kit` and `review-kit-02` remain retained. These are review packages, rejected by the production installer; `installation_ready=false`. No vehicle deployment command is selected.

Beyond emulator supervision, the physical secondary Screen output → receiver transport still requires a separately authorized bounded stationary test. The complete three-executable/menu interruption/rollback transaction is now qualified on a host filesystem, with target stop/health/mount boundaries disclosed as fixtures. No physical transaction is claimed. Existing HUD startup must not be changed to discover whether this transport works. HUD-on/cluster-Factory-Only is still unsupported by the demonstrated consumer; the HUD strip mirrors to the cluster.

Fast RPM/shift logic is unchanged by the stdout fix. Prior matched host timing controls remain separate evidence (dual maximum 24 ms to selection ACK, delayed-Screen maximum 21 ms); failed native-supervision runs do not create new timing guarantees. No ECU acquisition-time or photon-latency claim is made.

## Reproduction and retention

Use `tools/dual_display_20261212/audit_qualification.py --evidence PRIVATE_EVIDENCE --output NEW_JSON` to verify closed boot logs, original input hashes and the five supervisor results. `trace_mipi_boot.py` records the isolated QEMU identity and each clock/edge option. `resident_receiver.py` tests the real application process tree; `worker_receiver.py` now rejects a logged native watchdog reset during endurance. Baseline failures are retained, including those before drawing starts.

Private evidence includes successful and failed screenshots, posted frames, process records, the clock/edge observations, native logs, source/build manifests, target artifacts and exact rollback. Firmware, profile bytes, licensed libraries/SDK files and native disassembly excerpts are not included in the distributable review archive. Original native inputs and disassembly stay in their existing local private archive. The machine-readable recovery receipt and Drive artifact index identify downloaded-and-hash-verified archives; no archival claim rests on upload success alone.

Recovery verified: [M13 private archive](https://drive.google.com/file/d/1SQpI_gQUYstNz-vglKxdCZWGgGDXBpIV/view) is69,321,473bytes, SHA-256`4218f07f4220e7dda460573c086089106cb35053104c5358f6eca59404d98f09`. Downloaded readback matched all2,589archive entries, both33-file review-package manifests and1,966nested source files. [Artifact index](https://drive.google.com/file/d/1bcl6LBd1QYQpqaWgTalPHhDZdeJ5yAhT/view) also matches its downloaded hash and covers13archives/14,035member records. [Machine-readable verification receipt](evidence/dual-qualification-private-recovery-20261212.json). Engineering source: `d76e65c798dae7d7255b48dcb00b1775be648bdf`.

## Native host and buffer-contract follow-up

The private Apple Silicon QEMU build now initializes correctly after removing an SDK-only `pipe2` assumption from its private GLib build. A real pipe/write/read/close smoke test and QEMU initialization pass. Original Intel binaries and receiver inputs remain pinned and unchanged.

CSI0 single-buffer input is source-triggered in the retained native flow: it never sets the software BUF0 ready bit. An initial blanket ready-bit requirement was therefore rejected by actual execution, despite its isolated C fixture passing. The revised model retains source triggering for single buffering, honors ready/consume for double buffering, selects EBA0/EBA1, copies pixels before EOF and honors documented GPR ready-clear controls. Ten generated-model cases pass; failed controls are retained. This is peripheral modeling, not a change to receiver instructions.

With that model and adaptive FP timing, restart-qualification-10 passed its first 23-state resident sequence (993 posts including a 90-second hold) and the guarded 9-state sequence (234 posts). The third sequence failed: Custom remained visible when Performance was expected. Capture start/stop returned success, with zero capture-start failure logs and zero native reset requests. The final FP display-output stop/restart writes are delayed by seconds to tens of seconds while GP requests continue. This does not prove a hardware timeout or an application endpoint failure. Clock/peripheral correlation continues; the stale frame is retained as a failed result. Fixed-FP-clock qualification with the corrected buffer model has not yet run.

The new normal-boot guard preserves the existing gate's early resident launch and its bounded readiness fallback. It changes only the isolated candidate supervisor; no startup-file change is proposed. Its persistent claim prevents an unreviewed second trial. Fourteen host cases cover real process ownership, deadline stop, forced/uncertain termination, stale/concurrent launch and permanent-enable/settings preservation. The revised QNX supervisor hash is `b2b87963093f61a741ecf2ac6e4aabfc805f01bf68b9d09553d5acdb185a9eb1`; static import audit passes. Native QNX guard-source execution uses inert child logic and remains separate from actual supervisor/factory/graphics qualification.

## Startup transport controls after the native guard qualification

Runs11 and12 both failed to establish the factory baseline within120seconds; neither began custom drawing. Run13 delivered GPIO events from reset rather than the model's default delayed replay, and likewise failed before drawing. The raw failures and original input identities are retained. Changing startup delay alone did not repair the handshake.

A comparison of original SPI recordings identifies a sharper boundary: the passing run10 reaches the one-byte acknowledgment after its first four16-byte transfers; run12 repeats the initial frame without that acknowledgment. Its first inter-chunk gap also crosses the model's five-millisecond ready-wait fallback. This is correlation, not proof that the fallback caused the native failure.

The next controlled peripheral revision suppresses redundant host IPC for unchanged GPIO levels, retaining initial zero/one levels and every transition. Execution of the actual generated C function reduces1200 publications/wakeups to50 while preserving all50 timestamped level events exactly. It does not change SPI payloads, receiver code, native validation or supervision. The serial receiver test remains separate from this contract test.

Run14 retained the native plugins and failed the startup baseline. Run15 removed those plugins: startup and Custom rendering succeeded, then native supervision failed during sustained operation. This comparison does not establish that a particular observer caused either failure. Run16 kept fixed FP instruction timing with QEMU `align=on`:1021posts/23states passed, then the30second195postguarded sequence passed. The second sustained run reached917posts and completed its hold, but later capture restart failed. No watchdog reset was required to reject it. Thus alignment is not sufficient.

A separately built shared-clock control leaves FP instruction time unchanged and supplies that same virtual-time progression, relative to GP boot, to GP timers/counters. It changes only a private QEMU timer object/archive; no new receiver code or validation override is introduced. Two real host processes execute the exact helper and verify source progression, the boot epoch, repeated-time preservation and independence from follower-local time. Uninterrupted execution only is supported by this experiment; pause, migration, replay and physical rates are not qualified. Paired native qualification remains separate.

## Shared-clock and completion-queue controls

Shared-clock run17 never established the factory baseline. The original receiver repeatedly retried IPC_COM_READY/KSS-status startup; no custom drawing began, and no native reset/capture-start failure was logged. Matching timer progression is therefore insufficient and this build is not adopted. Its successful two-process clock helper test is separate from this failed native boot.

The existing ready-edge hold also blocks the single input stream, including later SPI completions. Original generated `link_poll` execution reproduces this head-of-line blocking with an already pending ready IRQ: the SPI transfer stays waiting. The separate bounded-queue candidate consumes the exact16byte completion, preserves the pending IRQ/level, then delivers deferred levels1/0/1 in order after acknowledgment. Overflow explicitly aborts the emulator; no reply, IRQ acknowledgment or receiver return value is fabricated. Inert IRQ/SPI boundaries are disclosed. The retained run10 has12 pending-IRQ/active-SPI observations; a completion follows the first held event18 log lines later. Runs15–17 do not show this same overlap, so the defect is not established as the universal failure cause.

`capture-model-build-17` changes only the private emulator's event scheduling and retains every original receiver input. Physical GPIO edge queuing is not claimed. The first host test had an incorrect manually transcribed decimal word oracle; corrected explicit hexadecimal words pass, with both attempts retained. Native paired qualification is separate.

The actual supervisor's embedded120second guard is now integrated in the receiver harness via `build-host-08`. Only host paths are substituted; the production120second deadline and8second grace remain. The worker/helper are exact copies of build-host-06. Production preprocessing with the host-path macros absent matches the prior source byte-for-byte; the target supervisor has not changed. Integrated execution is pending, not inferred from the inert guard fixture.

Run18 passed999posts/23states, then failed native capture restart at the second factory return in the embedded120second-guard sequence. Its harness failure requested early stop; the guard recorded clean child/group cleanup at13.080seconds. This is **not** a completed120second deadline or successful graphics qualification. Run19 used the completion-queue correction: its90.072second hold completed826posts, but later capture restart failed after seven recorded states (892totalposts). The queue control is insufficient.

Run20 retained those settings and enabled existing QEMU timer configuration/write tracepoints. The receiver configured GPT source1 at66MHz with prescaler0, matching its66MHz startup report. No frequency correction is justified. Repeated runtime timer writes produced15MiB of observation data; the boot never established the exact factory baseline. This is an observed failure, not an untraced performance result. Future low-volume clock controls exclude generic timer-write tracepoints.

A reduced lifecycle observer is prepared: only native capture-control, start/stop and clear/drain returns, with no ordinary frame callbacks or object reads. Its host timestamps can be compared directly with the existing FP native MIPI-write timestamps; no guest writes, breakpoints, injected calls or changed return values are used. The first build had a duplicate local variable declaration and is retained; the corrected build passed. Observed execution and untraced acceptance remain separate.

[M21 source, clock/queue controls and runs14–18](https://drive.google.com/file/d/14I97TNr9XaZ3aTsQJvpxlsboUCF5J7W7/view) passed downloaded verification:1,749manifest entries and the complete2,003-file Git source archive match; source `b7a7baa`, ZIP SHA-256`8dbb2fb6b5fa95a121a7b5b426b4c62a414139907207945bcedeed59944aa1b4`. The[21-archive index](https://drive.google.com/file/d/1vcvR1MdixjTWtfONxCQLZa_hKuo9w0GJ/view) matches downloaded bytes. Runs19 onward are later evidence.
