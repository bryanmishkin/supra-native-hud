# Next-car lifecycle observation — prepared, not deployed

Purpose: collect the actual head-unit lifecycle information so a shutdown gate
can be based on observed factory behavior. **No HUD upgrade, HUD stop, settings
change, normal iDrive restart, startup edit, coding change or firmware operation
is part of this plan.** The installed frame-stability build remains the baseline.
The battery warning is not yet explained or fixed.

The kit contains a separate QNX observer, decoder, hashes, native binding audit
and a machine-readable `plan.json`. All target execution remains pending. This
plan is prepared offline; a new authorized parked session is required to copy or
run it. Use the existing verified connection workflow; this kit contains no
access-enablement or connection-bypass mechanism.

## First: logs and existing state

1. Save surviving HUD, watchdog, restart and battery-warning evidence before any
   restart or deliberate shutdown. Record the warning's exact text/identifier
   when available. Do not open device notification streams or clear fault state.
2. Read the current worker/supervisor and menu files listed in `plan.json`; hash
   locally and compare the pinned installed identities. Preserve all eight
   preference values **or absences**, the enable/armed/disabled states and
   `starter.cfg` bytes. A mismatch means reconcile the newer state, not overwrite
   it. An existing HUD fault is evidence, not authorization to clear it.
3. Save a brief RPM receipt/heartbeat progression and factory-display condition.
   No threshold crossing or prolonged display test is required for this observer.
4. Verify the actual native library at the resolved loaded path matches the
   compatibility manifest. The native ABI audit used retained inputs; it is not
   a fresh installed-library hash match.

## Separate temporary tool and durable evidence

Copy only the observer executable to the unique `/tmp/supra-lifecycle-<kit-id>/`
path from `plan.json`, through the established verified transfer. Verify its local
readback hash and executable permission, then run `--self-check`. It performs no
DSI/service connection. Confirm this temporary location is executable; do not place
an executable on a filesystem marked `noexec` or remount one.

Create the new mode-0700 evidence parent
`/var/opt/supra-hud/lifecycle-observer`, **outside the installed `v1` directory**,
only if absent. Inspect existing ownership/type if present; do not change another
owner's directory. Verify from current mounts that it is persistent storage and
not RAM5. The recorder alone cannot prove persistence from a pathname.

Run the packaged `--inspect-root` command. It prints the canonical root, free
bytes, UID and device without opening a service. Substitute only that canonical
root into the command arrays in `plan.json`; QNX alias paths must not be guessed.
The recorder requires a private owner directory, a new 32-hex run ID, at least
8 MiB free-space reserve plus the complete capture budget, and an exclusive
observer lock. It refuses a second concurrent recorder or an existing run.

## Brief target qualification, then the shutdown window

1. Start the **qualification** run from `plan.json` (30 seconds maximum). The
   launcher returns `LAUNCHED <run> <guardian PID> <child PID>` after output
   initialization and creation of its owned child. **LAUNCHED is not readiness.**
2. Retrieve a snapshot of `identity.json` and `events.jsonl`. Require the intended
   information-service attachment, a recorded subscription invocation and an
   actual successful four-byte lifecycle notification. `subscribe_returned` means
   the native call returned, not that a server accepted it. The first notification
   may be cached. Native service attachment/readiness is the new physical check.
3. If no valid notification arrives, the recorder stops by 20 seconds. Preserve
   the output and exact failure; do not try alternate interfaces, guessed methods
   or repeated activation. Do not proceed to a shutdown observation without this
   witness. If the HUD or factory displays change unexpectedly, request the
   observer's owned stop and retain evidence; do not restart factory services.
4. Once a valid notification is present, stop the qualification run with its
   exact `--stop ROOT RUN` command. Retrieve the original files and require the
   decoder's `local_process_completion_verified` plus `--check-idle ROOT` returning
   `NO_ACTIVE_OBSERVER`. A completion error or unknown outcome prohibits cleanup
   and another launch until reconciled.
5. Start the separate **natural_shutdown_window** run: 900 seconds maximum,
   512 KiB combined output allowance, 8 MiB reserve. Confirm its own valid
   notification; the prior run's attachment is not transferable evidence.
6. Save the Mac/car clock correlation and the owner's shutdown marker. Close the
   maintenance connection, unplug ENET and let the owner turn off, exit and lock
   the car normally. The observer is detached from SSH and needs no Mac to remain
   connected. No factory reconnect, service restart or protocol power command is
   sent. The owner need not sit at the car waiting for the recording to finish.

This is a **finite first observation**, not a promise that the entire shutdown or
wake occurs in 15 minutes. A subscription can itself affect wakefulness; no neutral
energy footprint is claimed. The observer records logical HUMode events, not
battery current, ignition state or proof that every ECU is asleep.

## Wake and interpretation

If the same observer process survives a natural wake within its window, it records
subsequent modes and any provider detach/reattach generations. If the head unit
fully powers off or reboots, **the observer also stops**. It has no automatic start
entry and cannot record the beginning of the next boot.

At the next naturally awake, authorized connection, retrieve the prior persistent
files **before launching anything new**. A missing/empty final summary after power
loss is incomplete completion evidence; preserve the flushed event prefix. Do not
call the last record the final shutdown state merely because it is last.

Only if needed, use the separately identified **post_wake_if_new_process** run.
That records current state after manual relaunch; it does not reconstruct missing
wake history. An unobserved wake remains a coverage gap. Capturing wake across a
complete power cycle would need a separately reviewed startup arrangement; none
is included or applied here.

Record modes, generations, both timestamps, duplicates, invalid events, truncation
and loss separately. Notification silence is not a heartbeat failure or proof of
sleep. An Application state after a shutdown-named state is a logical observation,
not proof of an electrical sleep/wake cycle. A 900-second duration ending without
a shutdown event cannot prove that shutdown never happens.

## Finish and remove only owned experiment files

- Retrieve original `identity.json`, `events.jsonl`, `summary.json` and `stop` if
  present. Preserve an empty or truncated file as such. Hash locally, decode a
  copy, then back up with verified readback through the private recovery workflow.
- Require the recorded child-reap outcome and an idle observer lock before normal
  cleanup. After a full HU power cycle with no completion, first establish the
  new boot/process state; do not equate missing SSH with process death.
- With completion and retrieval verified, remove only the exact run's known files
  and exact temporary observer binary. Do not use process-name kills, broad
  deletion, target `printf` or `rmdir`. Empty private directories and the zero-byte
  lock inode may remain; they execute nothing and do not alter startup. Do not
  delete the lock inode while an observer could run.
- Recheck the original installed hashes, eight settings/absences, enable state,
  startup bytes and brief RPM/heartbeat progression. No HUD rollback should be
  needed because no HUD file is changed. If an unrelated fault is present, retain
  it rather than changing the installed system as part of this experiment.

A bounded native child termination closes the process's handles. The guardian
records actual reaping, but **does not claim a factory unsubscribe acknowledgment
or verified server listener release**. That remains part of target qualification.
The independent child alarm is a fallback if its guardian dies; the outer guard
also has a deadline. File-system/kernel stalls and actual QNX alarm behavior still
need target qualification; the host failure tests are not a universal guarantee.
