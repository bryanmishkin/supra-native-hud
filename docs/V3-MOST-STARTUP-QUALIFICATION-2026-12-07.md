# MOST startup qualification — native failure found, draft rejected

**The current early-start arrangement is not qualified for a car session. Its provider-owned timed dependency can block MOST indefinitely when the added recorder service fails to load or exits before readiness.** This is a newly executed native counterexample, not merely an outstanding checklist item. The existing candidate must not be installed. The configuration generator now refuses normal generation; explicit offline reproduction remains available for evidence and rollback checks.

Started from clean `v2-ux` checkpoint `a12e1f08e324f5bd8de3871d90908b5703bbe63e`. All work remained offline. Installed repaired V2.1, its rollback, original firmware/startup inputs and V4 were unchanged. No vehicle connection, deployment, service restart, forced reconnect, live-interface capture or startup edit occurred.

## 1. Actual QNX readiness publication

A disposable QNX 6.5 SDK **x86** guest booted under QEMU with no NIC, inside a network-disabled container. This is a new operating-system execution result, not the previous host-pipe rehearsal or a modeled `stat` return.

The standalone probe executes `name_attach`, another process's `stat64` against `/proc/mount/dev/name/local/supra-v3-capture-ready`, duplicate registration, `name_detach`, child exit and child SIGKILL:

| Check | Observed result |
|---|---|
| Before registration | `stat64` fails, ENOENT |
| After child registers the name | `stat64` succeeds |
| A second process tries the same name | Registration fails, EEXIST |
| Explicit detach and normal child exit | Metadata disappears, ENOENT |
| Register again, then terminate the owning child | Metadata disappears, ENOENT |

Runtime identifies `QNX 6.5.0`, `2010/07/09-14:42:57EDT`, `x86pc`. The final log has both case-pass markers and `QNX_NAME_PROBE_PASS`; the boot script then reaches its end. The outer emulator's deliberate 15-second timeout is not a guest test failure. The verifier requires the individual assertions and end marker, not merely that timeout status.

**Scope:** this qualifies the proposed namespace behavior on the retained SDK QNX runtime. It does not identify or boot the installed ARM kernel, reproduce head-unit scheduling, exercise veom0/BPF, or establish full-boot supervision margins. The original ARM recorder already has a separate, limited live execution record; that does not convert this x86 probe into ARM execution.

Reproducer: `tools/most_startup_qualification/run_qnx_name_probe.py`, with `qnx_name_probe.c`, `qnx-name.build` and `build_name_probe.sh`. It requires the existing local SDK/runtime image and a new private output directory. The private Dockerfile adds only the distribution QEMU package to the retained licensed SDK image; no new QNX download, license import or giant firmware archive is involved. Source/runtime/binary hashes and ELF information are retained privately. Earlier unsuccessful direct-kernel boot and uncreated-disk attempts are retained separately from the accepted floppy-image boot.

Public reference material used to construct the disposable guest: [QNX's QEMU test-target guide](https://community.qnx.com/sf/wiki/do/viewPdf/projects.core_os/wiki/QEMUAndNeutrino) and [QNX 6.5 dinit documentation](https://www.qnx.com/developers/docs/6.5.0SP1.update/com.qnx.doc.neutrino_utilities/d/dinit.html). These explain the guest boot arrangement; the results above come from our execution.

## 2. Exact installed starter: the missing failure path

Input is the original December 4 installed starter copy, SHA-256 `dc6bac6dd079bc414fb278c03b27b025f2537c16d32d1bca7408caf12f465d4a`. It matches the earlier retained package input. This is an installed-byte match from that collection, **not** a fresh vehicle identity check.

New `verify_provider_timer.py` executes original ARM instructions from the provider's process-state entry `0x11745c`, through native launch `0x113aac`, provider registration, timer-list operations, timer arithmetic and monitor traversal. It extends the earlier tests backward to registration rather than pre-inserting the readiness interface into the monitor list.

Relevant native chain:

- Launch receives the process-creation result at `0x113e60`; `0x113e88–0x113e90` checks for `-1`.
- Only the successful branch calls provider-interface registration `0x11397c` at `0x113ea4`.
- Timed provided interfaces at process `+0x74/+0x78` are registered through `0x11657c`, then list insertion `0x108d68`. This is what makes the timeout eligible to run.
- The failure branch `0x113ed4` reports failure and returns without that registration. With IGNORE_ALL-style fixture policy the provider can even enter process state3 while the required interface remains unmonitored; process-state success is not readiness success.
- Native provider termination calls the same registration/status operation with desired state3 (`0x115a00`). The interface evaluator `0x115600` only takes the availability-timeout branch for desired state2. The normal monitor walk removes the unavailable/terminated provider's entry in the tested before-readiness case.

| Native execution case | After 600 ms and 5 s of modeled monotonic progression | MOST admission |
|---|---|---|
| Provider executable cannot load; process creation returns −1 | Interface remains IDLE, no monitor entry, **500 ms still remaining** | Denied |
| Provider starts, then exits before readiness | Monitor removed; interface remains IDLE, desired3, **500 ms still remaining** | Denied |
| Provider remains alive but never publishes readiness | Native monitor expires to SOFT_AVAIL; timeout reaches0 | Permitted |
| Provider publishes readiness | Native metadata poll moves to AVAIL | Permitted |

For both permitted cases, a subsequent provider exit leaves the already-running consumer in state3 with **zero additional launches**. This preserves the earlier post-start lifecycle result, but does not fix pre-start failures.

The failure is structural in this proposed arrangement: the unavailable recorder has no independent running timer. Merely waiting longer, increasing 500 ms, changing the capture byte limit, or improving child cleanup cannot make an unregistered timer expire. A missing/failed recorder must not introduce that new indefinite factory-start dependency.

### Fixture boundaries

Two synthetic process records and interface/dependency records disclose the provider/consumer relationship. The actual native process-creation wrapper at `0x10d70c` returns a modeled PID or −1; it does not spawn a target program. The eventual factory launch is inert. Clock/stat inputs, libc string/memory operations, ordinary logging, OS wakeups and inherited package-notification boundaries are disclosed. Unknown imports/assertions fail. No interface availability flag, successful launch branch or timer-list insertion is forced. Monitor expiry is driven by the original list walker, not by calling the interface evaluator on an interface absent from the list.

This is decisive evidence against the **current configuration's provider-owned timed dependency**, not an emulation of every package/variant or proof that all possible startup arrangements are impossible. The earlier native report accurately established timeout behavior **after the monitor was inserted**; its scope did not cover this registration failure.

## 3. Implementation guard, rollback and storage

`prepare_early_config.py` now refuses by default before writing any output. `--reproduce-rejected-draft` exists solely to reconstruct the same historical candidate and byte-exact rollback offline. Its manifest sets `installation_eligible: false` and records rejection. No deployment procedure is generated.

The original retained baseline remains `813ee236ccf33eea80842ac9da0783c95fba895acd9f8f40048a0db53904a65c`. Explicit reproduction retains candidate `0036bc4551eff63abd866806e2168f2760f4c5dbbe2bd5fa18174c9947e83fba` and restores the baseline byte-for-byte. The previously verified private kit is preserved, not rewritten. This report supersedes its installation eligibility.

All11 focused host process/readiness/failure/rollback tests pass with the new refusal control. Four native provider schedules and two post-start exit controls pass their expected assertions; two are deliberately **negative qualification results**. The new QNX guest probe passes normal detach and crash cleanup. No installed application or capture binary was rebuilt or replaced.

Storage review remains separate: the retained RAM5 snapshot has9,871,360 free bytes, not an assumed28 MiB allocation. The old4 MiB capture ceiling plus8 MiB reserve and256 KiB headroom cannot fit it. A512 KiB combined evidence ceiling plus the same reserve/headroom would require9,175,040 bytes and leave696,320 bytes in that historical snapshot. That calculation is **not** a boot-growth allowance or approved capture profile. No startup duration is approved; there is still no original connection-opening/last-registration timing evidence. The unchanged manual15-second pilot is not a startup substitute. This turn does not rebuild or tune a rejected startup service simply to produce another artifact.

## 4. Qualification decision and remaining requirement

**Do not stage the existing early-start draft at the next visit.** The proposed dependency fails the required missing-recorder and early-exit cases. The replacement-wrapper idea also retains its previously identified replacement-executable load failure; no claim of failure isolation is made for it.

A defensible replacement must establish the readiness deadline independently of successfully loading or keeping the experimental service alive, while preserving factory process ownership and existing dependencies. No such independent native deadline has been established in this arrangement. Making an existing factory provider own the additional timer would be a different dependency/package change and requires its own lifecycle and supervision proof; moving the label alone is not a qualified fix. An unordered extra startup process avoids the added dependency but does not establish readiness before the connection, so it cannot be advertised as the requested complete-startup method.

This is an **offline design prerequisite**, not something to resolve by trying the rejected configuration on the car. Target-runtime checks and a separately reviewed startup transaction would still follow any corrected design. This turn establishes neither an approved full-start capture procedure nor a new graphics provider or408×132 receiver capability.

## 5. Next-car order is unchanged

1. **Morning incident logs first, before restart or new experiments:** follow [read-only log preservation](V2-1-INCIDENT-LOG-PULL-2026-12-05.md). The owner reported unavailable boost throughout the approximately9 a.m. December5 rides and intermittent performance-row loss; factory speed stayed visible. No new logs or cause were established offline.
2. **MOST factory startup capture before any gear diagnostic traffic, only after a different launch arrangement is qualified.** Until then, clearly defer this objective rather than substituting another midstream recording or a reboot of a manually started process.
3. **Separate DME gear check:** retain its own collector, timestamps, evidence and decision. Do not enable a mapping or alter repaired installed V2.1. A separately agreed gear-only visit does not complete MOST startup coverage.

Private evidence is under `outputs/most-startup-qualification-20261207/`: exact runtime logs, pinned native results, source/build identities, failed attempts, rejected configuration reproduction, storage calculation and preservation manifest. SDK/firmware/profile/runtime bytes stay outside Git. [Verified GitHub/private Drive recovery](V3-MOST-STARTUP-QUALIFICATION-BACKUP-2026-12-07.md).
