# Factory lifecycle shutdown and wake qualification — 16 December 2026

The factory lifecycle information contract is now exercised through native
subscription, state parsing, caching, forwarding and consumer decisions. The
existing CDSI client also constructs matching notification commands and extracts
the expected state payload through its native IPC receive implementation. These
are separate bounded native executions with disclosed fixtures, **not a running
head-unit service connection**.

A test-only supervisor adapter stops the actual host worker, verifies its exit
and resource cleanup, suppresses new work while quiescent, and launches a fresh
worker on qualified experimental wake. All 13 final process scenarios passed.
After wake, five steady shift crossings had a maximum modeled delay of
13.517 ms; five flashing crossings had a maximum of 17.059 ms. Neither run missed
a crossing or started with a dark flash frame. These are source-fixture-to-selected
pixel measurements, not ECU acquisition or windshield latency.

**The battery warning is not fixed or causally explained.** The lifecycle adapter
is not enabled in production or packaged for installation. Actual service
attachment/disconnection, natural vehicle state transitions, shutdown deadlines
and electrical sleep remain unqualified. Installed 2.4.6-frame-stability and the
previously prepared 2.4.6-recovery-records package remain unchanged. No car access,
settings/startup change, firmware modification or installation occurred.

## Native information interface

The retained OnOffHuOmapApp initialization imports
`PowerStateControllerJacinto.DSYSNBTLifecycleInfo`, version 3.4, and exposes
`PowerStateController.DSYSNBTLifecycleInfo`. This is information/notification
usage, separate from lifecycle-control commands. Prior import initialization
evidence is reused rather than presented as a new live registration.

| Executed original code | Result and fixture boundary |
| --- | --- |
| Generated state reader and response dispatch | Attribute `0xc0000000`, successful result `0x202`, four-byte little-endian HUMode. Component/instance mismatches reach the native assertion. Base event headers, class conversion and storage are modeled. |
| Proxy response/cache | Caches the mode, marks data valid and notifies the observer. Framework observer storage is modeled. |
| Real ProfileManager connect callback | Requests the lifecycle attribute through the generated native proxy and framework notification boundary. The connection event is supplied by the fixture. |
| Real ProfileManager mode consumer | Treats modes 2, 3, 36 and 37 as profile-active; rejects wrong result/attribute. Profile-active is **not** an ignition or driving classification. |
| Jacinto-to-local bridge callback and publisher | Forwards valid changes; suppresses equal valid values and invalid source data. It is change-driven, not a periodic freshness witness. |
| Generated factory stub | Request `0x101` subscribes, `0x102` removes the listener, `0x100` does neither in this handler. A registered-interface fixture permits listener creation and a cached state response; an unregistered fixture does not. Actual listener storage, registration status lookup and send boundaries are modeled. |
| CDSI set/clear notification | Native code constructs the corresponding request types with command 7 and the lifecycle attribute. Stream construction, send and destruction are boundary fixtures; no I/O runs. |
| CDSI IPC receive | Actual native receive logic extracts result, attribute, sequence and the four-byte payload from complete synthetic IPC records. OS read/receive and buffer-reset allocation are modeled. |

The 57 native application cases and 13 CDSI cases pass. Four short-payload controls
reach the native refill boundary with unavailable input modeled there; they do not
qualify every OS-level truncation behavior. The CDSI tests cover complete records,
not an integrated broker/client/server session. Native factory stub execution and
CDSI construction/receive were invoked separately; do not call this automatic
end-to-end subscription delivery.

Recovered mode names include Application (2), Entertainment (3),
ReadyForShutdown (6), SleepDelay (7), PreparePointOfNoReturn (8), Exit (9),
PowerDown (14), TempShutdown (34) and Goodbye (38). All 39 named values and the
exact native input identities are retained in private results. A name does not
establish which transitions the installed car emits or how long it remains there.

The client framing concern is narrowed: the examined CDSI notification and IPC
payload boundaries are compatible with this attribute envelope. What is **not**
established is actual broker attachment, published service availability, listener
ownership and disconnect delivery for our client in the running HU.

## Experimental policy and process integration

`src/lifecycle_gate.hpp` is a side-effect-free policy with no production caller.
`tests/lifecycle_resident.cpp` requires `SUPRA_TEST` and the `test-only` argument.
Its private `LIFETST1` socket is an explicitly synthetic lifecycle channel, not a
factory protocol or a vehicle observer.

- Unknown startup state never grants display admission. The experimental policy
  allows only Application (2); this is a deliberately narrow **test policy**, not
  a qualified ignition mapping. It does not copy ProfileManager's active set.
- Each connection generation begins invalid. Provider loss, invalid result,
  malformed payload or unknown mode removes admission. Old-generation and
  duplicate callbacks cannot wake a worker. Callback serials are local ordering
  tokens; they are not claimed to be the factory's notification sequence contract.
- Zero RPM is valid and never acts as the shutdown trigger. Unchanged lifecycle
  state is not expired by an invented heartbeat timer.
- Shutdown denies new acquisition before asking the existing Resident/worker
  cleanup to stop. It requires process completion and a verified complete outcome;
  a CLEAN handoff acknowledgment alone is insufficient. Uncertain cleanup prevents
  restart and retains the fault.
- Wake requires a new accepted Application state, a verified prior cleanup and
  fresh idle commits on both factory-display lanes. It starts a new worker/cache;
  retained RPM and an old factory lease cannot authorize the new session.
- Once stopped and not in Application, the test adapter stops heartbeat/status
  rewrites, writes lifecycle status only on change and waits on owned sockets with
  a 250 ms maximum wait. This is quieter supervision, not proof of zero CPU use or
  head-unit sleep.

The test reuses the actual Resident, worker, factory arbitration, diagnostic
ownership and result validation. DSI is a recording fixture; display transports
are loopback servers. The host test skips real BPF capture (`cap == null`). It does
not prove the target supervisor has released every capture/service resource or
that its remaining observation channel allows the HU to sleep. Native stop/send
calls also do not acquire a universal deadline merely because the harness has an
outer exit deadline.

## Final offline results

| Scenario | Observed result |
| --- | --- |
| Ordinary shutdown, valid zero RPM, provider loss, invalid/unknown/truncated state, factory-active wake, blocked optional send, lost diagnostic reply | Stops the actual host worker, verifies cleanup, stops fixture telemetry, holds heartbeat bytes/mtime unchanged while quiescent, rejects stale wake, then starts a fresh worker. No owned loopback display resources remain. |
| Shutdown during startup | Passes with 449.624 ms from accepted shutdown command to observed completion, including the disclosed 300 ms startup delay fixture. |
| Uncertain removal acknowledgment | Worker completion is unverified; adapter exits with fault and does not restart. No forced cleanup claim. |
| Steady shift after wake | Five crossings, maximum 13.517 ms, 246 RPM/pixel correlations, no misses or initially dark shift frames. |
| Flashing shift after wake | Five crossings, maximum 17.059 ms, 245 RPM/pixel correlations, no misses or initially dark shift frames. |

Other final successful stop observations were 13.146–25.827 ms, measured after
the synthetic command was acknowledged through observed completion. These are
host observations, not guaranteed native shutdown deadlines. All timing criteria
were p95 at most 25 ms and maximum at most 50 ms for the measured shift cases.
The existing 10 ms fast RPM cadence, callback wake, freshness checks and first-on
flash behavior are unchanged. Independent baseline-worker controls also passed
(steady maximum 16.399 ms; flash maximum 13.045 ms); small differences between
runs are not claimed as a performance improvement.

The C++98 policy self-check passed on the host and compiled with retained licensed
QNX 6.5 GCC 4.4.2, ARMv7 little-endian, using the isolated network-disabled build
container. The resulting policy-only ELF is ARM32 EABI5, interpreter
`/usr/lib/ldqnx.so.2`, with `libstdc++.so.6`, `libm.so.2` and `libc.so.3` dependencies.
The established static audit against captured runtime libraries found no missing
dependency names or unresolved strong imports. **No QNX execution or target
lifecycle subscriber is claimed.** Binary SHA-256:
`089f15ad3a7d553ac312c78c6def141e43f96e323587e07461bf00bfd3bf2425`.

## Preserved failures and corrections

1. The first startup-stop process case sent a signal before the worker had
   installed its handlers. It left no valid result. The corrected rehearsal denies
   acquisition and waits for verified normal exit; the original failure remains.
2. The first stub execution used an incorrect 12-byte modeled address copy. Native
   call/stack layout establishes eight bytes. Correcting this fixture, without
   changing native code, exposed the expected lifecycle attribute and cached reply.
3. The first policy import audit used an incomplete library directory missing
   libc. The retained captured-runtime catalog resolves the dependencies. Both
   audits are preserved; the initial result was not a target loader failure.

## What remains before an installable battery correction

The next implementation boundary is a **normal lifecycle subscriber connected to
the actual service broker**, with registration, callback generation, invalidation
and detach ownership verified. The bounded native fixtures establish its message
shape but do not supply a running broker or the installed service environment.
The existing receiver emulator does not reproduce that full HU environment.

Then qualify the natural Application → shutdown → wake sequence, whether the
information subscription itself affects sleep, the target capture/observer resource
closure, native stop time and factory launch supervision. Only that evidence can
select the production allowed-state set and recovery policy. No arbitrary mode
injection, service restart, forced reconnect or zero-RPM substitute is proposed.

The battery warning additionally needs its exact identity and energy/sleep evidence
to distinguish an application keeping activity alive from a battery, charging or
other ECU issue. The warning's disappearance after engine start is an observation,
not that diagnosis. No causal battery conclusion follows from these host tests.

The previously prepared recovery-records upgrade remains the next existing
stabilization kit, with its own target checks outstanding. This work adds no
vehicle-ready lifecycle package, changes no rollback baseline and does not reopen
the suspended dual-display trial.

## Reproduction and retention

Run native checks with the pinned private inputs and the retained Python environment
containing Unicorn and pyelftools:

```text
python tools/verify_power_lifecycle_native.py --input PRIVATE_OnOffHuOmapApp --output NEW_NATIVE_JSON
python tools/verify_power_dsi_boundary.py --input PRIVATE_libsys_dsi_colibry --output NEW_DSI_JSON
```

Build the host Resident/worker with the exact archived `build-command.json` and
`worker-build-command.json`; they use the test DSI boundary and `SUPRA_TEST`.
The source snapshot and final source identities accompany the commands. Run:

```text
python tests/lifecycle_process_recovery.py --worker HOST_WORKER --resident HOST_LIFECYCLE_RESIDENT --profile PRIVATE_PROFILE --native NEW_NATIVE_JSON --reference PRIVATE_RPM_REFERENCE --out NEW_OUTPUT --cases normal,zero-rpm,startup-stop,provider-loss,invalid,unknown,truncated,factory-active,blocked-send,lost-diagnostic,uncertain-cleanup,timing-steady,timing-flash
```

The process runner refuses existing output, unknown/repeated cases and timing
cases without a pixel reference. Native input hashes are checked before execution.
Final process evidence used the preceding native result, with identical 57 native
cases; final wording-only result changes distinguish transport evidence from
application evidence. Earlier source identities, failed controls and all final
commands/results are retained, not overwritten to imply a clean first attempt.

Native input SHA-256:

| Input | SHA-256 |
| --- | --- |
| OnOffHuOmapApp | `8761d0e00068a55121ece9c872e02ffb84fe98099b3fd7941342ff788a645f7a` |
| SysMoCCA framework | `140ee2e9816b91b58f6b0d81df6a609e533035892710c54c4e520147a548ff15` |
| CDSI library | `adec5e17c4f4f4826de2eeee2aa2f3c5bf27de7e8edc3e107b79fa2ca6a88c10` |

Original OEM binaries, native disassembly, private profiles and licensed SDK files
remain local. Sanitized results and project-owned sources/builds are retained
through the verified private recovery workflow. [Machine-readable summary](evidence/factory-lifecycle-20261216.json).
[Verified GitHub/Drive retention](LIFECYCLE-BACKUP-2026-12-16.md) records the
engineering commit, downloaded archive/index hashes and complete member checks.
