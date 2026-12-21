**21 December update:** [Both complete fresh-boot qualifications passed](DUAL-QUALIFICATION-2026-12-21.md). The new receipt enables the bounded stationary-trial package only. The failures and disabled packages described below remain historical evidence. Installed HUD unchanged.

# Dual-display startup investigation — 19 December 2026

Offline correction implemented; repeated full qualification remains incomplete.
Installed HUD, settings, permanent startup,
original receiver inputs and other worktrees are unchanged. The existing review
kit remains disabled until fresh repeated qualification passes.

The Dec16 repeated-boot failure occurs during factory initialization, before
custom drawing. Two new bounded native observations establish that the FP's
startup SPI callback joins two independent conditions: transfer completion and
a ready-pin interrupt. In the observed failing packet it consumes the first
three 16-byte portions; the fourth transfer completes but lacks the ready
condition before native timeout/reset. This is not an application crash or proof
that the receiver cannot render two displays.

The new observation-only plugins do not write guest memory, force calls, change
native results or suppress assertions. Peripheral observation is bounded.
Observed timing may be perturbed; final qualification must run without native
plugins. These are the same prepared receiver inputs as the prior successful
run, not a claim of a completely unmodified full hardware environment.

A focused host control also reproduces an independent model coupling: the GP
transport withholds incoming request GPIO records while waiting for the ready
response after an SPI exchange. The isolated `--independent-request-wire`
option delivers request-pin records while retaining their order, 300us minimum
pulse spacing and the SPI ready/pacing checks. It never supplies an ACK. The
actual generated parser passes the control, but **request-wire-run-01 still
fails factory baseline after120seconds, before drawing**. This correction alone
is not a startup fix or an accepted qualification configuration.

Private evidence: `outputs/dual-startup-20261219`. Original receiver binaries,
private profiles and native disassembly remain local and are excluded from the
permitted development archive. Failed attempts are retained, including the
initial observer build's unavailable `/opt/homebrew/bin/pkg-config` path; the
existing `/usr/local/bin/pkg-config` supplies headers for the native arm64 plugin.

Further work is focused on the native ready publications and SPI callback
ordering. No new car trial is qualified by this checkpoint.

## Power-on wire history correction

Further observations distinguish packet reception from acknowledgment. The GP
receives all four portions, but its request state machine receives event15
(cancel) during the transfer. On failing starts, event13 follows the FP writing
request0 and event15 follows request1. The native request-mode and enable calls
both return0; no return was normalized. This inverted event sequence drops the
state out of the packet/CRC/ACK path. Diagnostic05 happened to start successfully;
it is retained as an observed timing control, not a complete qualification pass.

The GP process starts four seconds after the FP in the retained run recipe. Its
file-backed link previously replayed every earlier GPIO transition after power-on.
`--link-power-snapshot` now snapshots the complete pre-power prefix once: it
initializes the input to the last recorded level, answers earlier clocked SPI
records through the existing disabled-controller behavior, and leaves all later
records (including an incomplete boundary record) in the live stream. No native
memory, event, timer, packet ACK or application instruction is supplied. The idle
SPI response retains the existing model's zero bytes; it is not a measured
physical undriven-MISO voltage or protocol acknowledgment.

The actual generated reset helper passed five host controls: final-level
initialization without historical pulses, empty history, incomplete record
preservation, malformed level refusal and refusal if SPI is already enabled.
The first full untraced run with this correction reached native
`KSS status received, IPC_COM_READY` and entered the application suite. Full
completion and a second fresh boot remain required before enabling a trial kit.

That first full run subsequently failed. Its first 23-state sustained phase and
9-state 120-second guard phase passed with exact complete-display restoration.
The restarted phase completed another 90-second hold, then failed capture start
after a later factory handoff. The paired trace contains one
`gh_VC_StartCapture() failed` and no native reset. Strict byte correlation found
36,701 native D0/D0 acknowledgments after the initial idle exchange, followed by
436 transfers over 12.003 seconds without another acknowledgment. This is a
live-link failure after successful startup, not a full qualification pass.

The next isolated model control preserves each request-pin record while that
pin's native interrupt remains pending and enabled. It waits for the native
interrupt acknowledgment; it does not clear it or generate a packet ACK.
This explicitly models host scheduling backpressure, not physical wire timing.
It is paired with independent request-wire delivery and the power-on snapshot,
because GPIO history, live-wire delivery and pending-interrupt coalescing are
separate boundaries. Generated-code controls reproduce the old lost-edge
condition and verify pending hold, native-acknowledgment release, masked/unrelated
pin behavior and unchanged SPI pacing. Full untraced receiver qualification is
still required; isolated controls are not adoption evidence.

Observer correction: the GP application is mapped at0x10000. Earlier diagnostic04/05
user hooks used incorrect virtual/physical addresses and did not observe those
user functions; their kernel hooks did execute. Diagnostic06 onward uses the
correct application addresses. FP0x10605B8 increments diagnostic counters; its
old observer label `event-dispatch` was corrected. Neither error was used to
claim a working application route.

The combined pending-edge model also failed its first full factory-baseline
check before custom drawing. Diagnostic11 exposes an initial pending GPIO
interrupt before the first live edge and later succeeds under observation;
that success is not qualification. Read-only GPIO access observation is now
correlating the initial interrupt and native driver decisions. The review kit
remains disabled.

## Native request-pin ownership

Diagnostic12 adds bounded, read-only peripheral register observation. The
application's request-mode call configures GPIO1 ICR1 bits0–1, clears EDGE_SEL
bit0 and enables IMR bit0. The request owner therefore configures GPIO1.0.
The inherited G30 High emulator recipe instead supplies `MINIDIG_REQ=1.4`.
GPIO1.4 has a separate kernel SPI chip-select handler; that handler reads the
inverse of its input level. The earlier description of an "inverted event
sequence" is an observed cancellation sequence, not sufficient proof of absolute
electrical polarity. These distinct native owners must not be conflated.

The explicit `--request-pin 1.0` experiment routes the existing FP request wire
to the pin configured by the native request owner. Receiver code and assertions
are unchanged. Diagnostic13 starts and reaches455 native acknowledgments before
its observation limit; this is a diagnostic control, not full qualification.

The first untraced run with this wiring completed its90-second hold and11 states
before the emulator's outer wall-clock limit expired. It recorded no receiver
reset or capture-start failure. The Mac's power log records sleep/wake activity
during the run; the process launched at10:51 and closed at11:43 Chicago time.
This interrupted run is retained as incomplete, not accepted. The repeat uses a
process-owned idle-sleep assertion, retaining the900-second emulator limit and
all existing native supervision and test deadlines. Lid closure/system sleep
still invalidates an interrupted run; no timeout was relaxed.

The next untraced boot reached both displays but failed the unchanged-worker-count
check after Health selection. Retained logs show `rpm_transport:factory feed
stale`, clean cleanup and automatic recovery. Its simulated source contains a
374ms sample gap, beyond the unchanged300ms eligibility policy. This is an
observed host-source starvation failure, not proof that changing layout restarted
the worker. The source publisher previously shared the Python interpreter with
video forwarding and screenshots. It now runs as a separate bounded process,
retaining the100ms simulated cadence, original sample timestamps and unchanged
worker binaries. Real-process controls pass owned STOP, bounded expiry, atomic
publishing, parent CPU contention and refusal to overwrite evidence. Complete
qualification also checks every source generation and maximum publication gap.
The failure is retained; no freshness rule or restart assertion was relaxed.

## Current decision and exact continuation

All three GPIO1.0 untraced boots reached native readiness and began visible
dual-display tests without a logged receiver reset or capture-start failure.
None completed the required whole sequence. Native-pin03 reached four states
with the independent publisher, then host sleep caused a40,552ms source gap.
The native startup evidence has improved; it does not yet qualify the complete
emulator configuration or car trial. The review package remains disabled.

The Mac must remain open and awake for two complete fresh runs. Its power log
records clamshell sleep followed by repeated45-second network maintenance wakes;
an idle-sleep assertion cannot prevent those system sleeps. No host power policy
was changed. No more full runs should begin under that condition.

Use the existing `qualify_restart.py` with the final `request-hold-clock` QEMU,
`--request-pin 1.0 --fp-clock original --baseline-timeout 120`, retained hold,
live-from-reset link and shared clock. Keep the Dec16 final/normal host binaries,
original baseline/reference,90-second holds and120-second trial deadline. Invoke
under a process-owned `caffeinate -i` assertion. Run twice serially into new
directories, then require `qualify_stationary.py` to admit both complete results.
The qualification now also checks actual simulated-source timestamps and
publisher identity. It cannot accept a stale source or a partial successful run.

Only after both runs pass may `prepare_upgrade.py --stationary-qualification`
produce a bounded trial package. Preserve the Dec16 exact rollback, original
eight settings and permanent startup; no target binary rebuild is needed for
these emulator/host-fixture changes. A physical session still requires separate
authorization and starts with log collection. Whole-HU reboot cause, physical
Screen routing and battery sleep are not resolved by this work.

[Machine-readable results](evidence/dual-startup-20261219.json).

[Verified GitHub/Drive recovery](DUAL-STARTUP-BACKUP-2026-12-19.md).
