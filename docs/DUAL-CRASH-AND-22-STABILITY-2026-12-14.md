# Dual trial investigation and 2.2 stability — 14 December 2026

**One avoidable display dropout is reproduced and corrected offline. The two
iDrive reboots are not explained by the retained evidence. The dual-display
trial remains suspended. Installed public 2.2, settings, startup, factory inputs
and the car are unchanged.**

Work is isolated on `fix/dual-trial-stability-20261214`, starting at
`ecbdde9279904f896dc7ae447b65c844fca81450`. This is an engineering correction,
not a released or vehicle-qualified upgrade. Separate V4 and other worktrees
are preserved. [Machine-readable results](evidence/dual-stability-20261214.json).

## Dual-display reboots

The original trial journals were verified against the M28 private manifest.
They contain worker **pre-return snapshots**, not supervisor-confirmed exits:

| Trial | Last recorded worker reason | Snapshot / newest RPM receipt | What is missing |
| --- | --- | --- | --- |
| Generation 38 | `cluster_configuration_changed` | 48,200 / 48,198 ms | Parent-reaped worker outcome, guard completion, pre-reboot system trace |
| Generation 39 | `diagnostic_transport:reply stuck` | 59,354 / 59,353 ms | Same |

In the repeat, the diagnostic request was dispatched at 56,209 ms, exceeded
its reply deadline at 56,308 ms, and the diagnostic reader stopped at 59,360 ms.
RPM remained fresh. The owner reported an automatic iDrive restart while still
in Mirror, without another menu selection. Therefore selecting Independent is
not necessary for the failure. Neither trial demonstrated independent physical
cluster output or successful completion of the 120-second guard.

Source inspection finds that the cluster helper and its Screen operations start
only under `dual.independent()`. Mirror does not launch it. The guard sends signals
only to its owned resident/session; its nominal stop is at 120 seconds, followed
by an eight-second grace period. No direct head-unit reboot operation exists in
that guard. The preserved factory handoff still forwards to the original sender.
These observations do not prove that the surrounding native services were unaffected.

Two focused tests execute the actual host-built production feed and dual worker
with explicit DSI/display fixtures. Changing Mirror to Independent exits the
current worker as `cluster_configuration_changed`, with cleanup verified; the
next independent worker is deliberately not launched. A lost diagnostic reply
exits as `diagnostic_transport:reply stuck`, with cleanup verified. Neither test
launches a cluster helper. This establishes the intended application exit paths,
**not** the behavior of the native QNX service, guard, factory starter or entire
head unit. The physical reboot was not reproduced.

No parent `worker_exit` or `resident_terminal` record survives either trial.
That leaves the interval from worker completion through parent handling and
system restart unresolved. RAM-based guard files were lost. Later watchdog
messages in the saved system log belong to the subsequent boot and cannot be
promoted into a cause of the prior reboot. The retained core counter alone
identifies neither a process nor a cause. Available memory snapshots do not
establish an out-of-memory event.

The next useful evidence is a **read-only retrieval of already-existing crash
records**, if still retained: inventory and copy regular files in `/fs/sda1/dump`
and relevant `/var/opt/sys/persistence/early` and `normal` records, with metadata,
hashes, boot/time correlation and `/var/opt/sys/core.counter`. These paths were
inventoried, but their contents were not retrieved before restoration. Do not
open watchdog/process-problem device nodes, clear records or run another trial
to obtain them. No vehicle collection is performed or authorized by this offline
work. A future trial also needs reboot-surviving guard/parent evidence; this
turn does not claim to have qualified that instrumentation.

## Installed 2.2 run analysis

All 346 original collector stdout/stderr files match their recorded hashes.
The collector retained 173 requested reads, 22 absences and no read failures.
Generation 29–37 is attributed to 2.2 by installation chronology; individual
trip records do not carry executable hashes. Earlier generations and historical
fault snapshots are not counted as failures of 2.2.

Detail and critical journals overlap. The analyzer deduplicates worker exits
by generation, resident PID and worker-start sequence, retains every provenance,
and rejects conflicting outcomes. Terminal records are similarly reconciled.
All nine included generations parse without errors, but rotation, dropped
records and short retained windows prevent complete-drive claims. Unset boot
wall clocks are not real 1999 trips.

| Unique recorded worker reason | Count | Interpretation |
| --- | ---: | --- |
| `factory_navigation_request` | 95 | Factory handoff; the label does not identify every requesting UI or prove a visible fault |
| `RPM stale` | 7 | Old rendered frame despite fresh RPM cache, detailed below |
| `bitmap pool in use` | 7 | Refused ownership conflict; not permission to overwrite factory resources |
| `admission_denied` | 11 | Refused factory lease; not independently a crash |
| `display_transport:read reply recovered` | 2 | Exact late reply drained, verified cleanup and 250 ms retry scheduled |
| `diagnostic_transport:reply stuck` | 1 | Lost diagnostic reply; RPM remained fresh, cleanup/recovery recorded |

Two distinct resident terminal events report `factory transport closed`, with
cleanup proven. Existing behavior inhibits this boot without creating a permanent
disabled marker. Their finite records cannot distinguish ordinary factory shutdown
from an unexpected service loss. Relaxing that ownership protection is not justified.

### Frame age is different from RPM-cache age

All seven `RPM stale` exits had a valid newest RPM receipt only **0–21 ms old**.
The frame's source receipt was **322–479 ms old**. Recorded stages were two
`inactive_upload`, three `selection_ack`, one `render`, and one
`setup_sample_check`. This is not evidence of lost RPM callbacks in these seven
cases. It is evidence that the drawing/setup path retained an older sample while
newer RPM arrived. Receipt age still does not establish upstream ECU acquisition age.

The old `inactive_upload` label spanned several operations. It does not reveal
which individual call stalled. The new stages distinguish inactive presence
query, upload and uploaded-resource confirmation. Validated calls taking at least
100 ms now record method, sequence, timing and byte progress in the existing
bounded journal. This measures the whole call, not pure network latency. No
per-frame filesystem synchronization or new hot-path timer is added.

### Implemented narrow correction

After the read-only inactive-slot presence query returns its exact valid reply,
an unsent frame older than 100 ms may be rebuilt from a **genuinely newer, valid
RPM receipt** no older than 300 ms. The complete image is rendered again using
that receipt's value and timestamp. The old pixels are never relabeled fresh.
This performs no additional RPM request and changes no polling cadence.

This applies before upload only. Source loss still withdraws. Delays after upload
or selection still enforce the 300 ms frame limit. An uncertain write, lost reply,
factory takeover or unknown cleanup is not retried as though ownership were known.
The new fix therefore does **not** claim to eliminate all seven historical exits.
In particular, setup/render and post-upload delays remain separate failure cases.

A loopback peer delayed one complete inactive-query response by roughly 350 ms
while changing RPM arrived every 10 ms. The prior worker exited `RPM stale`;
the corrected worker rerendered from the newer receipt and completed normally.
Both clean up all owned resources. Three negative controls freeze the source,
delay the uploaded-resource reply, or delay selection: all still withdraw.
An initial test delayed the removal-confirmation query instead; that unsuccessful
reproduction is retained rather than silently discarded.

The two field `read reply recovered` events and the diagnostic recovery show that
parts of 2.2's recovery are working. They do not establish uninterrupted operation
or explain the dual candidate's system reboots. Shared optional sending remains
a separate known concern; no unqualified replacement feed is merged here.

## Validation and remaining limits

| Executed offline check | Result |
| --- | --- |
| Evidence overlap, conflict and partial-record checks | 8 passed |
| Final frame-age interleavings | 5 passed; baseline failure retained |
| Mirror mode-change and diagnostic-stall worker exits | 2 passed |
| Display recovery: handoff, STOP, lost/malformed replies, ambiguous writes, factory activity | 6 passed |
| Diagnostic recovery: lost/late reply, STOP during retry, uncertain cleanup | 4 passed |
| Fast RPM / steady and flashing shift cue | 44 crossings, no misses or first-OFF frames; maximum 18.344 ms |
| Revised QNX worker | Compiled; static ARM32/LE, interpreter, dependency and strong-import checks passed |

Timing uses the actual production feed/worker, a modeled DSI source and loopback
selected-pixel correlation. It is neither native provider qualification nor
optical windshield latency. The paired receiver does not reproduce the complete
HU MOST/starter environment. No new physical or full-system crash qualification
is claimed.

Only the worker was target-built, using the retained licensed QNX 6.5 SDK,
GCC 4.4.2 ARMv7 little-endian configuration, isolated container and no network.
SHA-256: `ab7370d201307d6fc8e29e4cdac66fed4d2e1339e3ef90ad42a55d2d9e25875d`.
The 390,395-byte executable uses `/usr/lib/ldqnx.so.2`; required names are
`libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, `libc.so.3`.
Dynamic native service loading and actual QNX execution remain untested for this
artifact. It is built from the isolated engineering branch, which also contains
prior horizontal-layout work; it is not a drop-in release or approved trial kit.

Installed 2.2 and its exact rollback remain unchanged. Do not rearm the failed
dual package, publish this as a reboot fix, or require another risky trial merely
to recover the already-existing system records.

## Verified private retention

Implementation commit dc468a33ba87b5b24d37a4d421d9b4509cb03c09 is pushed. M29 preserves
385 permitted evidence/source entries, including failed controls and the compiled
worker. The downloaded archive matches SHA-256
50df5951d295877f8992ce4ae46bd02255aabe735235ccbaa91d562d1a585023; every member and the nested Git source archive
were verified. Original vehicle evidence remains in linked M28. Firmware, profiles,
SDK/runtime libraries and credentials remain excluded. The cumulative index now
contains 29 archives and 30,702 members; its downloaded bytes match.

[Private M29 evidence](https://drive.google.com/file/d/11Vr_4ETUcnwekRnqgIzlsLk1CIo9RAqX/view?usp=drivesdk) · [Private artifact index](https://drive.google.com/file/d/16RsD2Dw--GPMF7Cqdt9yRCBeXb8d6CHq/view?usp=drivesdk) · [Verification receipt](evidence/dual-stability-private-recovery-20261214.json).
