# Dual-display next-car preparation — 12 December 2026

The installed public 2.2 application, preferences, permanent enable, firmware and car remain unchanged. This is an offline engineering checkpoint, not permission or readiness to install.

## Implemented preparation

- `trial_guard.cpp` owns a separate process session, bounds the requested run, asks the resident to stop normally, and records forced termination as unknown cleanup. It never restores a HUD automatically after uncertainty or removes evidence. One-shot directories, duplicate/stale refusal, descriptor isolation and explicit temporary preference paths are implemented.
- Fifteen real host-process cases passed. The actual resident/worker/helper also passed a 30-second deadline trial through the paired receiver: 236 cluster posts, both radio/navigation handoffs, exact final RGB restoration of both displays, and an empty owned process group. The guard ended after 30,087 ms with no host STOP request. Screen forwarding, telemetry and factory callers remain explicit fixtures.
- The target guard compiles for QNX 6.5 ARM32 LE EABI5, using `/usr/lib/ldqnx.so.2`. Its retained-library import-name audit passes. SHA-256: `784ea30c61177da6c4b523b29ccb9adb0ec293ddd6bc61eda4441c9ab8c70016`. Static audit is not target execution. The first native-QNX inert-process rehearsal began but did not finish within its harness window; the failed control remains retained and is being diagnosed.
- A separate three-executable/menu upgrade controller and exact public 2.2 rollback are prepared. It retains the established inhibition marker, permanent enable, eight preference files/absences, menu-first rollback and read-only menu protection checks. The new helper may only replace absence and may only be removed with its exact hash and clean shutdown. There is no one-boot arming path that consumes permanent enable.
- Actual packaged bytes passed 82 interrupted-write/rename/sync cases plus five unknown-helper/partial-file/menu/cleanup/settings refusal cases on a real host filesystem. Health, stopping and mount state are disclosed fixtures. No target transaction ran.

## Normal-boot requirement

The existing `FactoryStream::ethernet` refuses a non-cookie payload on an unobserved TCP stream with `capture began midstream`. A fresh temporary supervisor cannot simply replace the running one and claim factory arbitration from the direct TEST broker fixtures. Do not repoint sockets, fabricate a SYN, relax this check or force a factory reconnect.

The viable application qualification arrangement is the existing normal-boot path, with capture ready before factory applications send and the current factory hook preserved. The prepared combined application/menu transaction therefore retains permanent startup and requires the owner's normal restart. The separate bounded guard is useful offline containment, but is not a qualified drop-in replacement for that boot lifecycle. No startup file modification has been prepared or applied.

## Receiver qualification still open

Removing FP instruction timing puts both processor models on the host-based clock. That control passed a 90-second hold and 23-state sequence with 995 posts, but the next start failed visibly and the closed boot contains ten capture-start failures. Clock alignment alone is insufficient.

Combining that clock control with the prior atomic ready-edge hold passed another 90-second hold and complete sequence (999 posts), followed by the guarded 30-second trial (236 posts). A subsequent Independent start again failed to show its title, despite 89 posted frames. The boot had no reset request or capture-start error, but accumulated 479 SPI wait-209 reports. An acknowledgment, Screen post or absence of a watchdog reset therefore cannot substitute for observed rendering. Original receiver application and prepared inputs remain unchanged; the experiment changes only emulator clock/peripheral configuration.

The harness now rejects native supervision or capture-start errors and requires successful completion of every assertion before writing `passed=true`. Both successful windows and later failures remain separate evidence; neither successful window qualifies the whole boot.

## Current package gate

`upgrade-kit-01` contains exact own application/menu candidate bytes, exact 2.2 rollback and the pinned sync utility. It excludes original receiver firmware, profiles, runtime libraries and SDK files. Its manifest has `installation_ready=false`; the new CLI refuses execution while that gate is false. The existing selected horizontal-only deployment remains unchanged.

The next qualification must establish repeated visible restart/withdrawal without the later SPI/capture failure, and complete the native guard diagnosis. Physical secondary Screen-to-receiver routing remains a separate stationary acceptance question. HUD-on/cluster-Factory-Only remains unsupported by the demonstrated mirrored road-image consumer. No permanent dual-display release, physical timing, all-warning coverage or road endurance is claimed.
