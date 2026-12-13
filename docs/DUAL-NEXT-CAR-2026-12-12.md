# Dual-display next-car preparation — 12 December 2026

The installed public 2.2 application, preferences, permanent enable, firmware and car remain unchanged. This is an offline engineering checkpoint, not permission or readiness to install.

## Implemented preparation

- `trial_guard.cpp` owns a separate process session, bounds the requested run, asks the resident to stop normally, and records forced termination as unknown cleanup. It never restores a HUD automatically after uncertainty or removes evidence. One-shot directories, duplicate/stale refusal, descriptor isolation and explicit temporary preference paths are implemented.
- Fifteen real host-process cases passed. The actual resident/worker/helper also passed a 30-second deadline trial through the paired receiver: 236 cluster posts, both radio/navigation handoffs, exact final RGB restoration of both displays, and an empty owned process group. The guard ended after 30,087 ms with no host STOP request. Screen forwarding, telemetry and factory callers remain explicit fixtures.
- The target guard compiles for QNX 6.5 ARM32 LE EABI5, using `/usr/lib/ldqnx.so.2`. Its retained-library import-name audit passes. SHA-256: `784ea30c61177da6c4b523b29ccb9adb0ec293ddd6bc61eda4441c9ab8c70016`. Final native run05 executes that exact standalone binary: clean deadline shutdown took 30,152 ms, early failure 122 ms, and an unresponsive child 38,114 ms including the eight-second grace. Forced termination explicitly records unknown cleanup. These are actual QNX process/filesystem/signal operations with inert child logic, not native graphics or physical execution. The preceding run04 executed traced guard source embedded in the fixture; it remains separately retained and is not substituted for the exact-artifact test.
- The failed native controls are retained. Instrumentation identified `mkdir-trial-root` returning `ENOSYS`: the minimal emulator had no `/tmp` namespace mapping. The successful rehearsal adds a scratch directory to its copied rootfs and maps it with the emulator's own bootstrap. This does not alter original firmware and does not model the car's RAM5 capacity or permissions.
- A separate three-executable/menu upgrade controller and exact public 2.2 rollback are prepared. It retains the established inhibition marker, permanent enable, eight preference files/absences, menu-first rollback and read-only menu protection checks. The new helper may only replace absence and may only be removed with its exact hash and clean shutdown. There is no one-boot arming path that consumes permanent enable.
- Actual packaged bytes passed 94 interrupted-write/rename/sync cases plus five unknown-helper/partial-file/menu/cleanup/settings refusal cases on a real host filesystem. The expanded rollback cases select style 9 and change settings after upgrade; rollback maps only style 9 to the captured supported selection while retaining the later RPM and cluster preferences. Health, stopping and mount state are disclosed fixtures. No target transaction ran.

## Normal-boot requirement

The existing `FactoryStream::ethernet` refuses a non-cookie payload on an unobserved TCP stream with `capture began midstream`. A fresh temporary supervisor cannot simply replace the running one and claim factory arbitration from the direct TEST broker fixtures. Do not repoint sockets, fabricate a SYN, relax this check or force a factory reconnect.

The viable application qualification arrangement is the existing normal-boot path, with capture ready before factory applications send and the current factory hook preserved. The prepared combined application/menu transaction therefore retains permanent startup and requires the owner's normal restart. The separate bounded guard is useful offline containment, but is not a qualified drop-in replacement for that boot lifecycle. No startup file modification has been prepared or applied.

## Receiver qualification still open

Removing FP instruction timing puts both processor models on the host-based clock. That control passed a 90-second hold and 23-state sequence with 995 posts, but the next start failed visibly and the closed boot contains ten capture-start failures. Clock alignment alone is insufficient.

Combining that clock control with the prior atomic ready-edge hold passed another 90-second hold and complete sequence (999 posts), followed by the guarded 30-second trial (236 posts). A subsequent Independent start again failed to show its title, despite 89 posted frames. The boot had no reset request or capture-start error, but accumulated 479 SPI wait-209 reports. An acknowledgment, Screen post or absence of a watchdog reset therefore cannot substitute for observed rendering. Original receiver application and prepared inputs remain unchanged; the experiment changes only emulator clock/peripheral configuration.

The harness now rejects native supervision or capture-start errors and requires successful completion of every assertion before writing `passed=true`. Both successful windows and later failures remain separate evidence; neither successful window qualifies the whole boot.

## Current package gate

The self-contained `upgrade-kit-03` contains exact own application/menu candidate bytes, exact 2.2 rollback, the pinned sync utility and controller dependencies. All eleven controller phases execute in offline mode outside the working checkout. ZIP contents were read back and compared to every packaged file. It excludes original receiver firmware, profiles, runtime libraries and SDK files. Its manifest has `installation_ready=false`; an offline fail-on-use Remote fixture verifies that the CLI rejects `--execute` before constructing a connection object. The existing selected horizontal-only deployment remains unchanged. Kit03 updates packaging documentation over kit02; its application/controller identities are unchanged.

The next qualification must establish repeated visible restart/withdrawal without the later SPI/capture failure. `qualify_restart.py` runs a 90-second sustained sequence, a guarded deadline sequence, and another 90-second restarted sequence serially on one owned boot. The optional host plugin is observation-only; untraced acceptance remains separate. Failure snapshots retain both actual receiver displays and the last supplied frame. Physical secondary Screen-to-receiver routing remains a separate stationary acceptance question. HUD-on/cluster-Factory-Only remains unsupported by the demonstrated mirrored road-image consumer. No permanent dual-display release, physical timing, all-warning coverage or road endurance is claimed.

## Closed serial controls and supported decision

The QNX rehearsal finished and its emulator exited before these receiver runs. No paired boots overlapped and no concurrent HMI emulator ran during them.

| Closed control | Result |
| --- | --- |
| `restart-qualification-01`, read-only native observation plugin | No factory baseline within 70 seconds; no dashboard drawing started. |
| `restart-qualification-02`, no native plugin | Completed the 90-second Custom hold, then failed native entity-2 supervision during handoff after 19 recorded states and 981 posted frames. No reset request was required to reject this run. The failure screenshots and posted source frame are retained. |
| Request-hold observation control | Eight of 102 request-level changes were shorter than the model's intended 300 µs hold; minimum 269 µs. A wake callback could bypass its timer-only hold. |
| `restart-qualification-03`, persistent request-hold model | All 1,647 observed level changes met the hold (minimum 309 µs), but the factory baseline still did not appear. No dashboard drawing started. The fix is a verified model-timing correction, not a qualified capture solution or physical timing claim. |

**The dual-display installation is not ready.** The specific remaining prerequisite is coherent paired FP/GP SPI/ready/request timing that reaches factory initialization and continues through capture stop/restart without native supervision failure. The controls above show that absence of a reset request, successful uploads, a good initial image, and one corrected timing defect are insufficient. This does not prove an application-caused car fault or establish that all possible emulator repairs are exhausted.

There is also no qualified midstream launch of a fresh supervisor: its packet monitor requires the observed factory TCP beginning. The tested deadline guard cannot be advertised as a drop-in car launcher without integrating that normal-boot admission requirement. No replacement boot wrapper or startup modification is selected. A physical Screen inventory alone would not resolve these lifecycle gates and is not presented as a dual-display installation.

Keep the package gate false. After these prerequisites are met, the separately authorized car session must pull logs and verify the exact installed 2.2 identities/settings first; use the preserved normal-boot application architecture; verify the actual empty secondary Screen output and native receiver routing; then test distinct visible panels, factory handoff and exact restoration with a finite owner deadline. Unknown cleanup requires preserving evidence and the exact rollback, not automatic relaunch. None of that procedure was executed on the car here.

For offline package inspection only, run `python3 -I PACKAGE/hud-upgrade/tools/dual_display_20261212/upgrade.py preflight --kit PACKAGE`. The reviewed candidate deliberately rejects `--execute` while `installation_ready` is false. Original inputs, installed 2.2, settings, permanent startup and unrelated worktrees remain unchanged.

## Verified private checkpoint

[M17 exact target-guard execution and final source](https://drive.google.com/file/d/1-OtDQDCV8XD3VgMPnnvanYrW68XV4wch/view) was downloaded back: SHA-256 `152fe0eb3b51fc1c0b716e8c084d0c38dcf1eaea06742c0526c7f9ce002cb002`; all 20 manifest entries and 1,980 nested Git source files verified. Source is `e0fc4226866958988fe3729265e603e9ae4e44c4`. The [17-archive artifact index](https://drive.google.com/file/d/1mdPKkBL-c1RB52-1rTD9LNAAAW9x1jmD/view) also matches downloaded bytes. These final retention records do not change the installation gate.

[M16 source, packages and evidence](https://drive.google.com/file/d/1uIR9M096QwspY5hsd3gO4VqpLUOm8eTI/view) was downloaded back: SHA-256 `88783b092c6ec4644b85b71de9626e8443ca5b7b2e652380316da73e6816ce40`; all 716 manifest entries, both nested 57-file upgrade packages and 1,978 nested Git source files verified. The [M16 artifact index](https://drive.google.com/file/d/10kuUp-QVdOJl1P3mwBeBbhUZI0GuKa3Y/view) also matches downloaded bytes. It contains the serial failures, corrected request-hold control, native run04 and 94-case transaction results. The exact-artifact run05 is the subsequent final checkpoint. [Readback receipt](evidence/dual-next-car-private-recovery-20261212.json).

[M15 source, packages and evidence](https://drive.google.com/file/d/1Zct8xrPHUENgmtaUnsUrK3ERTinHZjma/view) was downloaded back: SHA-256 `93e507e09d8742c0a34e7015bb3c568341b49ab0b0a6d7d6769b54c2245cbe93`; all 1,398 manifest entries and 1,975 nested source files verified. [M15 artifact index](https://drive.google.com/file/d/1j6xnhfBeffl08JuBIXhenILHX_PEoNs6/view) also matches downloaded bytes. This checkpoint precedes the expanded 94-case and successful native-guard results; their subsequent retention is recorded separately.
