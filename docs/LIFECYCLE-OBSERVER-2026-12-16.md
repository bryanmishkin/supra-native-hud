# Prepared native lifecycle observer — 16 December 2026

A separate QNX observer is implemented, compiled and statically audited for the
next parked-car session. It subscribes to the existing local
`PowerStateController.DSYSNBTLifecycleInfo` 3.4 information service, attribute
`0xc0000000`. It does not use the lifecycle-control service, diagnostic reads,
MOST requests, HUD control, startup hooks or firmware changes.

**Prepared for target qualification, not already target-qualified.** The first
physical step is a brief real attachment/notification check. If that fails, the
kit preserves the failure and stops; no guessed alternative is sent. Installed
2.4.6-frame-stability, the earlier recovery-records kit, settings, permanent
startup and all concurrent worktrees are unchanged. There was no car connection.

[Exact next-car procedure](NEXT-LIFECYCLE-OBSERVER-2026-12-16.md) ·
[Prior native lifecycle qualification](FACTORY-LIFECYCLE-QUALIFICATION-2026-12-16.md).

## Native contract and new evidence

The retained factory application exports the local role at version 3.4 and
imports its Jacinto counterpart. The observer targets that concrete local export,
not a fabricated role. Previous native state decoding and notification-format
checks are reused. This turn adds six native cases executing complete CDSI IPC
connection-finalization and detach functions:

- A successful modeled IPC channel establishes the native attached flag, requests
  server-disconnect notification and calls virtual slot `+0x0c`.
- An unavailable modeled channel does not invoke the attached callback.
- Detach clears the attached flag, invokes slot `+0x10` only for an existing
  server identity, clears identities and optionally requests server-availability
  observation. No live provider is present in these tests.

These narrow the reused client's previously inferred callback-slot contract.
Broker/OS calls, registry changes, destructors, trace and synchronization boundaries
are disclosed fixtures. Actual service registration, notification delivery,
listener release and natural power transitions remain physical qualifications.
The native library remains pinned to SHA-256
`adec5e17c4f4f4826de2eeee2aa2f3c5bf27de7e8edc3e107b79fa2ca6a88c10`.
All ten dynamic symbols required by the reused client exist in that retained
library. No original OEM binary or disassembly is added to Git or the kit.

## Recorder design

`tools/lifecycle_observer/observer.cpp` is independent of the HUD worker and
supervisor. It reuses the unchanged `vendor/nbt` DSI client. The real target build
has no fixture provider or host fault-injection branches.

A guardian owns a separate native-client child. The child registers one
information subscription per attachment; it neither polls nor sends power or HUD
commands. Callbacks use a bounded nonblocking pipe. The guardian writes ordered
JSONL records with monotonic and wall timestamps, callback serial, provider
generation, event/result/attribute/native-sequence, original length and up to
32 payload bytes. Unknown or malformed information is retained and marked invalid.
Duplicate values remain separate records; initial state may be cached.

The guardian records invocation and invocation-return separately from actual
notification evidence. Native envelopes rejected before the reused client's data
callback are **not counted**: the summary explicitly reports that counter unknown.
Pipe drops, unwritten records, payload truncation, framing and output errors have
separate counters. The decoder refuses to invent missing records or state history.

Records are flushed with `fsync` after each event. A private persistent evidence
parent is required in the procedure, with a 512 KiB combined budget and 8 MiB
reserve. The executable stays in a separate temporary executable location. Full
storage, partial/failed writes, output limits and abrupt termination preserve
whatever original evidence exists; they cannot become a clean-completion claim.
The target filesystem's actual durability is still a runtime check.

An exclusive process-owned lock prevents duplicate observers. Run IDs are unique,
existing evidence is never overwritten, and inherited nonstandard descriptors are
closed before observation. Background launch survives its launcher exiting.
Stopping uses an exact owned run marker; the guardian signals/reaps only the child
it created. No factory or HUD process is signaled. `--check-idle` provides an
additional lock-based completion check before cleanup.

The child has an independent deadline if its guardian dies. The normal guardian
uses a bounded TERM/kill/reap escalation and an outer alarm. It does not destruct
native objects from the wrong thread or claim a verified factory unsubscribe on
process exit. Persistent files and an empty lock inode are the only intended
remains; there is no autostart or HUD integration.

## Offline validation

Fourteen final real-process cases passed: normal mode sequence and reconnect,
malformed/unknown/oversize information, no attachment, blocked subscription,
open failure, child crash, short writes, failed writes, reserve exhaustion,
bounded flood, detached launch/stop/duplicate ownership/descriptor closure,
abrupt process death with preserved evidence, guardian death with independent
child deadline, and unsafe-path/run refusal. These use the actual recorder with
a compiled DSI fixture, not the running factory service.

A separate test ran the existing fast HUD worker while the observer's own
subscription was deliberately blocked. Five crossings per mode had no missed
shift cue or initially dark flash frame. Worst source-fixture-to-selected-pixel
latency was **18.629 ms steady** and **12.225 ms flashing**. This is host coexistence
and isolation evidence, not physical ECU/optical latency or measured target CPU
impact. No production RPM/shift code or cadence changed. The later idle-check CLI
addition does not alter either timing path.

The target build uses retained licensed QNX 6.5 GCC 4.4.2, ARMv7 little-endian,
GNU++98, O2 and warnings-as-errors in an isolated network-disabled container.
The artifact is ARM32 EABI5 with `/usr/lib/ldqnx.so.2`; its required libraries are
`libsocket.so.3`, `libstdc++.so.6`, `libm.so.2` and `libc.so.3`. Static audit against
captured runtime libraries passes. No target execution is claimed. Exact binary,
source, build and evidence hashes are in the private kit and sanitized summary.

The first host compile rejected deprecated `sprintf` under warnings-as-errors;
hex encoding now uses bounded direct indexing. Successful intermediate runs and
all final outputs remain retained. No failed car test, new power diagnosis or
verified battery fix is inferred from these build/tests.

## Scope of the next observation

A successful first notification demonstrates the local interface can supply a
lifecycle value to this observer. Continuous capture can show logical shutdown
states and a later Application state **if the process survives**. A full HU power
cycle stops the observer; an independently launched post-wake run only establishes
current state. Startup changes to cover that missing interval are not in this kit.

The subscription's own effect on wakefulness, the physical state ordering and
energy-management warning remain unknown. Logical state recording alone cannot
establish electrical sleep or battery causality. The plan therefore keeps the HUD
unchanged and obtains evidence before proposing a production shutdown gate.

## Reproduction

```text
sh tools/lifecycle_observer/build.sh host NEW_HOST_OUTPUT
python tools/lifecycle_observer/test_observer.py --binary NEW_HOST_OUTPUT/observer-fixture --out NEW_TEST_OUTPUT
python tools/lifecycle_observer/verify_callbacks.py --input PRIVATE_PINNED_CDSI_LIBRARY --output NEW_NATIVE_RESULT
```

The archived QNX command mounts the source read-only and builds only this observer.
Use `build.sh qnx NEW_OUTPUT` inside the retained licensed SDK container; no SDK
material is redistributed. `prepare.py` requires successful target static audit,
14 passing tests and the dynamic binding audit, then makes a new, hash-verified
observation kit. `decode.py` reads original retrieved files without opening a
connection. [Sanitized evidence](evidence/lifecycle-observer-20261216.json).

[Verified private M35 archive and cumulative index](LIFECYCLE-OBSERVER-BACKUP-2026-12-16.md) retain the final kit, source and offline evidence.
