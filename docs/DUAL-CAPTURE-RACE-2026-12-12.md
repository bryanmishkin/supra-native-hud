# Why successful cluster rendering later failed — 12 December 2026

**A capture-shutdown race is now reproduced and traced through the original receiver application and kernel.** A callback can rearm capture after the shutdown operation fails to clear its activity. Shutdown nevertheless reports success. The next start encounters the still-waiting activity, fails, and leaves the previous panel visible. This explains why a fresh boot can render correctly while later starts fail.

This is an offline emulator diagnosis, not a vehicle repair. Installed public 2.2, the prepared horizontal candidate, V4, original inputs and vehicle state are unchanged. No receiver application instruction, native return value or guest data was patched. Read-only debugger stops and an observation-only host QEMU plugin affect scheduling; this experiment does not establish that the physical receiver has the same failure rate or trigger.

## Decisive native sequence

Run `capture-rootcause-09` starts Performance and Health successfully. During Health shutdown, the trace records the following sequence. Times are relative to the failed activity-clear return, measured on the host; they are not hardware timing guarantees.

| Time | Observed original code behavior |
| --- | --- |
| 0 ms | The activity-clear operation returns 74, `ActivityIsNotSuspended`. The port is stopping, state 2. |
| +0.548 ms | The same capture activity enters the native asynchronous-receive path again while the port is still stopping. |
| +1.484 ms | Rearming succeeds. The activity is now 59, `WaitingForSend`. |
| +23.748 ms | Capture stop returns 0, but the port is stopped while its activity remains waiting. |
| +3875.550 ms | The following capture start returns 59. It does not start DMA/capture. |

All three saved Custom screenshots still contain the Health panel title, despite new Custom frames being posted and forwarded. The complete HUD and cluster return to their original factory baselines after withdrawal. The failed capture is distinct from visible-resource cleanup.

The same persistent failure was reproduced in runs01 and08. Run08 independently observes the activity waiting both after the first nominally successful stop and before the next rejected start. The original unobserved boot04 has matching start-failure/stale-panel symptoms, but lacks these native-return observations; its precise interleaving cannot be retroactively asserted.

## Why normal retries do not recover it

The pinned original graphics application has three relevant decisions:

- Capture start reaches its port and arms the asynchronous receive before enabling capture. A nonzero result returns immediately, leaving the port stopped.
- Stop only clears/drains the activity when the port was running. It ignores the clear and drain results, then marks the port stopped. Once a failed start leaves that port stopped, subsequent STOP calls skip the activity-clear work entirely.
- The capture task remembers the requested state even when start fails. Repeating On does not retry. Off/On permits another attempt, but does not clear the orphaned waiting activity in this reproduced state.

The receiver publishes PiP active/address state before capture success is known. Therefore a positive service response, correct uploaded pixels and successful withdrawal can coexist with an old visible panel.

Native ownership is resolved: the capture handle supplies the real port object, whose activity handle and event are passed into the kernel. The trace follows that same resolved activity through clearing, rearming and rejection. No synthetic permissive owner or replacement pointer is installed.

For reproducibility, the port start is at`0x10c696`, stop at`0x10c130`, wrapper at`0x10e8da`, and task loop at`0x10ef64`. The activity-clear boundary is`0x3a2364`/SVC`0xBE`; the report describes its observed role, not an asserted exported API name. The separate native `ResetActivity` name references another veneer and must not be conflated with it. The asynchronous receive guard at kernel`0x408bdd22` rejects an already-waiting activity. Original error descriptions establish 59=`WaitingForSend`, 74=`ActivityIsNotSuspended`, 76=`IdleActivity`.

Pinned application SHA-256: `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`. Kernel SHA-256: `39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4`. Existing peripheral/kernel emulator accommodations remain disclosed separately; the original graphics application is unchanged.

## Tests and failed controls

- Original task execution: three cases establish failed-start latching, repeated-On behavior and Off/On retry eligibility.
- Original stop execution: five cases cover stopped/stopping/running ports, the observed 74 result, and modeled clear/drain errors. Three original kernel guard-block cases distinguish waiting states from idle. OS/peripheral boundaries in these bounded Unicorn cases are explicit fixtures; the decisive race itself comes from the fully initialized paired emulator.
- More detailed observation sometimes prevents the race. Runs02/04/05/06/07 have successful native starts; this is not evidence of a repair. The low-overhead shutdown trace in run09 captures the74→rearm→59 chain.
- Short handoff controls also retain one separate producer-initialization failure, with no video posts and exact cleanup. It is not counted as a capture-start failure or a successful rendering case.
- A new pixel-verification tool rejects the old stale-panel run05 and reproduced runs01/08. It accepts the clean06/07 controls. The integrated run09 now exits nonzero when Custom retains Health, even though protocol and cleanup checks pass.
- The initial plugin compile error and an initial verification-script path error are retained. Their corrected runs are separate evidence. No failed control is relabeled as success.

Run01 predates automatic observer-source copying. The decisive08/09 runs retain their exact observer source, and09 pins the separately copied and hashed plugin build. Do not attribute the final tool version retroactively to every earlier experiment.

The pixel guard compares actual native titles and complete final displays. It is not every numeric pixel, a source-to-photon measurement or a substitute for full-frame correspondence checks. Use `worker_receiver.py --title-reference PRIVATE_REFERENCE_RUN` for layout acceptance; its final message now explicitly describes transport/cleanup scope.

## Consequence for the candidate

The independent surface is real. The reliability blocker is a capture lifecycle failure after earlier success, not proof that the surface or layout never worked.

There is no demonstrated stock external command that clears this orphaned activity. Blind Off/On retries are disproven for the reproduced state. Keeping one capture session across layout changes already works and avoids unnecessary restarts, but cannot replace mandatory factory handoff and clean withdrawal.

The next supported investigation is source-quiescence fidelity: the native wrapper requests upstream capture-off before this stop, while the emulator's IPU model generates periodic frame events whenever its capture registers remain enabled. Establish the expected upstream-off/clock behavior before changing that model or claiming a vehicle workaround. A model change that merely forces the error away would not qualify the application. No receiver patch, forced success or indefinite capture lease is selected.

The review kit remains `installation_ready=false`. Physical Screen-to-receiver routing and the complete dual-display installation transaction are separate outstanding gates. The car does not need to be connected to retain or reproduce this diagnosis.

[Machine-checked causal sequence and evidence hashes](evidence/dual-capture-race-20261212.json) · [Dual-display review](DUAL-DISPLAY-REVIEW-2026-12-12.md) · [Development ledger](DUAL-DISPLAY-2026-12-12.md).

Implementation and evidence checkpoint: `091b08ed9bad06e02c76340fc7f075b9eac33868` on `feature/dual-display-20261212`. [Private verified evidence archive](https://drive.google.com/file/d/1rUt6P67C3KAd9dRrZToNmUeF68oMauQK/view) · [Verified artifact index](https://drive.google.com/file/d/1aTHnDuzQDM-VpugO3LdwcvtILI7NVGKL/view) · [Readback receipt](evidence/dual-capture-private-recovery-20261212.json).
