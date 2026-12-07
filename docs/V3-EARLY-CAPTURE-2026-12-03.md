# Early SocketIPC capture: implementation and bounded startup decision

**Superseding 7 December qualification:** [the provider-owned timed startup draft is rejected](V3-MOST-STARTUP-QUALIFICATION-2026-12-07.md). Native load-failure and pre-readiness-exit controls do not release MOST. Do not install the historical draft below. Morning log preservation remains first; gear remains separate.

[Verified engineering and private evidence recovery](V3-EARLY-CAPTURE-BACKUP-2026-12-03.md).

**Decision: an independent-recorder implementation and exact, unapplied configuration draft now exist. Installation remains blocked on target readiness-publication and startup-supervision qualification.** The native dependency tests support retaining `/opt/sys/bin/most`; the replacement-wrapper proposal is not selected. This is capture engineering, not discovery of a drawing provider or full 408×132 rendering.

Started from clean `v2-ux` `98f2d1bfaffbeb44ab0d0cbecccb0b5ab82c830a` (target-build engineering `a064e3846fd0d8396b6b2c45cd34b21f5762a709`). No unpublished/newer changes were present. All actions were local. No vehicle connection, installed V1/V2 changes, deployment, service restart, physical RAM access, receiver change or firmware download occurred. V4 files/workloads were not changed.

## Native startup behavior

Pinned HU0271A007_095_001 starter: SHA-256 `dc6bac6dd079bc414fb278c03b27b025f2537c16d32d1bca7408caf12f465d4a`. This is a retained package/input identity, not a fresh installed-binary hash match. The tests execute its original ARM instructions in Unicorn with disclosed synthetic records and inert OS boundaries. They are not a replacement state-machine model and not a QNX boot.

| Native path | Established behavior |
| --- | --- |
| XML parser `0x1123e0–0x112430` | `RequiresInterface` fills process `+0x5c/+0x60`; `RequiresTimedInterface` fills `+0x64/+0x68`. Static instruction/literal evidence; the full XML parser/main was not executed. |
| Interface parser `0x111a58–0x111ac0` | Check interval stored at `+0x14/+0x18`; availability timeout at `+0x24/+0x28`; timeout enabled at `+0x20` unless configured `-1`. |
| Admission predicate `0x1165e8` | Every required interface must be state2 AVAIL. Every timed interface must independently be state1 SOFT_AVAIL or state2 AVAIL. Idle/unavailable timed entries do not pass. |
| Timer `0x1134ac` | Uses elapsed monotonic clock and native monitor-list iteration to decrement remaining timeout, saturating at zero. Tested 500→250→0 without writing an availability flag. |
| Poll/expiry `0x115600` and interface engine `0x116698` | Expired enabled timeout on trigger−6 produces SOFT_AVAIL, then notifies dependent processes. Successful native `stat64` polling produces AVAIL; ENOENT does not. |
| Process engine `0x11745c` | PRE_STARTING uses the actual admission predicate before reaching launch wrapper `0x113aac`. RUN ignores interface availability/timeout/loss notifications; these notifications do not themselves stop or relaunch MOST. |
| Package engine `0x116c8c` | A separate synthetic one-member package executes PRE_STARTING→POST_STARTING→RUN with triggers11 then7 and a RUN member. No package callback substitution in this specific check. This is not a complete boot/package-supervision proof. |

`verify_starter_dependencies.py` records 21 admission combinations,12 interface transitions,6 launch-gate combinations, two pathspace outcomes, elapsed-timer and expiry checks, two integrated native timeout-to-launch sequences, and the separate package check. Integrated execution verifies that the new500ms timeout does **not** bypass existing interface20: when20 still has1900ms remaining, launch stays blocked until its own2500ms timeout. Required52/36 remain hard requirements. Timeouts combine as separate conditions;500ms is not blindly added to2500ms in series.

Execution boundaries are explicit. Clock/stat results, allocation, pthread scheduling and message-pulse OS calls are modeled. The process-launch wrapper is inert and returns success in the launch-gate cases; actual `spawnp` is **not** executed there. Package notification is a disclosed boundary in those cases, separate from the package-engine check. Native assertions and unknown imports fail the harness. No output claims actual target scheduling, priorities, package-wide supervision or application loading.

A native timeout is a logical event-loop timeout, **not a proven hard wall-clock deadline**. Polling/scheduling/OS delays are outside that guarantee. Existing20 is2500ms; the proposal uses500ms with50ms polling. MOST's configured heartbeat interval2 does **not** establish an allowed two-second startup delay. A system-wide watchdog deadline permitting an additional500ms wait has not been established. Therefore this report does not label the configuration safe or fail-open.

### Previously unrecovered plugin: corrected coverage

The targeted lookup found `boot/lib/libnbt_starter_plugin-omap.so` in the **existing expanded boot-image manifest**, not the SWFL FIL records. It was extracted and hash-verified:

- 159,004 bytes; SHA-256 `cfd6d589854ed7e2787d170fe33c16584a4a52d947d998704fcb3af3c9f8e488`.
- Expanded image SHA-256 `1a173f988000a07e59c3789307f6a9688614afb4a4a6d766cf60c4b7d6f96c38`.
- Manifest offsets are relative to the embedded filesystem; `extract_starter_plugin.py` accounts for its base and refuses a hash mismatch or existing output.

The plugin's exported init/process/exit paths at`0x64fc/0x5fdc/0x5fd4` were inspected. The starter calls the plugin then consumes its output through`0x112e1c` (environment array/count) and`0x1138fc` (variant state/event). The traced dependency predicate, timer and process state engine reside in starter itself. Plugin symbol/branch inspection is **not** execution of its SPI/Syset hardware initialization or a complete transitive supervision audit. It is no longer accurate to call this plugin unavailable; the earlier negative finding was limited to FIL records.

## Independent recorder implementation

`early_recorder.c` never launches, replaces or signals MOST. The original native starter retains factory process ownership, arguments, environment, priority, partition, restart policy and original dependencies. Its separate experiment service:

- Reads a private owner-only32-hex token, compares pre-open and opened file identity, then claims `<token>.consumed` exclusively. Existing/partial/stale consumed markers are not removed or retried. There is no PID-file takeover.
- Creates an anonymous pipe and launches only its own recorder child. Child arguments and inherited environment are preserved; unrelated inherited descriptors are closed before execution.
- Validates readiness against the private pipe, exact token, child PID, monotonic time and a still-live unreaped child. No process-existence-only or persistent-marker readiness.
- On QNX, publishes a process-owned `name_attach` resource only after validation. The draft starter path is `/proc/mount/dev/name/local/supra-v3-capture-ready`. Host builds report the validated pipe witness but do **not** simulate QNX publication.
- On failure/finish, manages only its own unreaped child and name attachment. It never stops unrelated processes. The consumed marker remains after capture and after failures.

**Exact unresolved native/OS edge:** `name_attach("supra-v3-capture-ready",0)` → QNX path-manager metadata at the proposed `/proc/mount/...` path → native starter `stat64` success, followed by disappearance on normal exit/crash. Retained libc exports the API and contains `/dev/name/local`; this is not execution of that kernel namespace contract. Starter checks stat success, not the contents of a marker. An ordinary touched file is not substituted for this live resource. The successful anonymous-pipe rehearsal does not establish this edge.

`passive_socketipc.c` now:

- Restricts live mode to veom0, installs the existing exact peer/port filter, verifies Ethernet datalink and nonblocking capture, creates exclusive0600 outputs, writes/flushed/syncs headers, then sends readiness. Offline mode uses the same filter/output path without any live interface.
- Enforces a default **4MiB combined PCAP + event sidecar + final-summary budget**, reserving2048 bytes for the final summary, and checks **8MiB free-space reserve** before initialization and each record. Both controls are configurable. The empty prefix claim adds no data bytes; the independent persistent token/consumed marker adds32 bytes each. Filesystem metadata and other applications are not covered by this logical-byte budget.
- Keeps executable placement outside RAM5. The retained RAM5 allocation is28MiB and `noexec`;4MiB is a ceiling, not a claim that space is available. Reserve/stat/write failures refuse readiness or end capture explicitly.
- Arms a default-disposition alarm at main entry and leaves it active through initialization and shutdown. The loop stops before the lifetime ceiling to allow cleanup. Alarm termination can leave no final summary; the decoder rejects that as incomplete. Loader time, kernel uninterruptibility and actual QNX alarm behavior remain outside host proof. The service has its own245s alarm and242s child limit after entry; readiness wait is at most2s in its cooperative loop. These are not promises of240 seconds of captured lifecycle.
- Retains loss counters, packet timestamps, delivery-time monotonic timestamps and explicit failure reasons. Any budget, crash, timeout, partial write or missing summary is incomplete coverage. A budget-limited recording cannot exclude a later drawing registration.

## Offline rehearsal and target artifacts

**28 tests passed:**13 existing recorder/decoder tests,11 new host process/resource/configuration tests, and4 static-audit controls. The changed packet-limit test explicitly requests64MiB for its host-only65,536-packet check; the target default remains4MiB combined.

New checks use actual processes/pipes and an inert independent stand-in after the readiness witness. Another check uses the actual native expiry/admission path to launch a real inert host child at the disclosed launch-wrapper boundary after missing readiness; it preserves the captured MOST argument list and an intended test environment, without claiming QNX spawnp. They cover initialized readiness, missing input, invalid readiness descriptor, failed child exec, one-shot/stale/concurrent claims, preserved arguments/environment, exclusion of an intentionally inherited descriptor65, recorder crash, byte budget, initial blocking FIFO timeout, storage-reserve rejection, partial writes, blocked shutdown, byte-exact rollback and unexpected-baseline refusal. Storage/write/sync failures use a disclosed **host-only test interposition library**; it is never linked into target artifacts or used on a vehicle. A real host file-size quota also produces partial evidence rejected as incomplete. The host stand-in does not model native starter decisions or validate QNX priority/partition inheritance.

The existing licensed QNX6.5 SDK image was used in isolated, network-disabled build containers. Only the two separate sources were compiled; installed application components were not rebuilt. First service compilation exposed unavailable`O_NOFOLLOW` in this SDK; the implementation now verifies lstat/fstat identity instead. No Docker reset/prune or unrelated workload changes.

Compiler: QNX qcc6.5 / GCC4.4.2,`gcc_ntoarmv7le`, C99,`-Wall -Wextra -Werror -O2`, softfp/VFPv3-D16. Both actual outputs are ARM32 little-endian EABI5/SYSV, interpreter`/usr/lib/ldqnx.so.2`, ABI/ARM attributes matching the retained recorder baseline.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| passive_socketipc.c | source | `2a19a0169f148bb719602456a0e9ef11f7354ae062063f8cc5458ed9dd2874ef` |
| passive_socketipc-qnx |154102| `f4aa7996d84cd28806b75ecc2d12be40eb8f6363dcf2d04143211e1272d8c576` |
| early_recorder.c | source | `d55dc54d7a9ccc54a21dd9df9717960e0b35f9ca6eb0e70504016c56269b023e` |
| early_recorder-qnx |11600| `da6a96e8ef80dfbac34a84c4f70a222298856bfc3a2043a33dbe06ced9402f72` |

Recorder needs`libsocket.so.3` and`libc.so.3`; service needs`libc.so.3`. Versioned import resolution against retained target libraries has **zero unresolved strong imports** for both. Recorder audit counts72 candidate imports/216 across closure,9 unresolved weak; service42/46,6 unresolved weak. These counts are not target execution. Current loader/library identity, veom0/BPF support, capture privileges, writable reserve and namespace behavior remain runtime checks.

## Exact unapplied configuration and rollback

`prepare_early_config.py` only creates new local review files and refuses an unexpected baseline. It starts from the retained **V1-preserving** file, SHA-256`813ee236ccf33eea80842ac9da0783c95fba895acd9f8f40048a0db53904a65c`, not the pre-V1 factory file. This is not a fresh match to the installed car.

The full System-domain inventory contains124 processes,71 interfaces,80 packages and39 environment entries. New identifiers: interfaces71–73, processes124–126, package80. Other domain identifiers are namespaced; no existing System identifier is reused.

- Original MOST105/106/107 keep Name`/opt/sys/bin/most` and every original field; only timed dependency71 is added. Existing20 remains on106/107 and required52/36 stay intact.
- New interface71 is the proposed process-owned readiness publication,500ms/50ms poll.72 and73 are separate500ms aliases for RAM5 metadata and veom0; existing42/59 are not changed. The recorder's own storage/network prerequisites are timed so their absence does not create a new indefinite hard wait; existing socket36 remains required.
- New124–126 match the three original variants and run the isolated service at priority5 in interaction, with restart/termination-ignore policy. Own package80 has no consumers in the unchanged factory dependency graph. The package-completion fixture is bounded; whole-boot supervision is not certified.
- Executable proposals:`/opt/hmi/bin/supra-v3-early-recorder-qnx` and`/opt/hmi/bin/supra-v3-passive-socketipc-qnx`. Output:`/fs/ram5/supra-v3-socketipc.*`. Separate arming file:`/var/opt/sys/supra-v3-capture.armed`.

Private exact artifacts are under`outputs/v3-early-capture-2026-12-03/config/`: original bytes,`candidate-UNAPPLIED.cfg`, full`configuration.diff`, inventory/manifest and`restored-check.cfg`. Candidate SHA-256`0036bc4551eff63abd866806e2168f2760f4c5dbbe2bd5fa18174c9947e83fba`. Every unrelated parsed entry is verified unchanged. Restoration reproduces original bytes and hash exactly. Both preparation and restoration refuse unexpected inputs and existing outputs. No installer or live deployment command is included.

After a future capture, the changed startup file, extra executables, armed token and consumed marker would still persist until explicitly restored/removed. The consumed token does **not** undo the configuration; the added500ms readiness timeout could recur on subsequent boots. Exact restoration is therefore part of the proposal, not an automatic effect of recording.

## Review boundary / next useful step

The implementation, native core semantics, target builds, host failure tests and exact rollback are available for review. **Do not deploy this draft yet.** Two prerequisites remain:

1. Qualify the exact QNX process-owned name publication/removal and starter observation in an isolated QNX runtime, including crash and publication failure. No full QNX boot environment was run this turn; a host pipe cannot establish this native edge.
2. Establish the applicable whole-boot supervision deadline and confirm the proposed bounded logical delay fits it. The recovered plugin removes a missing-file obstacle, but its hardware/Syset execution and whole-boot watchdog behavior were not reproduced. No hard500ms safety guarantee is claimed.

Only after those and a fresh installed-file identity check would startup editing, binary placement, arming or a vehicle restart be separately reviewable/authorized actions. No such actions were performed. If successful recording eventually precedes both SYN directions and remains contiguous/loss-accounted through the registry window, it can recover original observed registrations. A late/incomplete recording still cannot establish provider absence. No new Supra drawing provider, receiver acceptance or visible408×132 output has been demonstrated.
