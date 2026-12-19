# Dual-display startup investigation — 19 December 2026

Offline investigation in progress. Installed HUD, settings, permanent startup,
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

Observer correction: the GP application is mapped at0x10000. Earlier diagnostic04/05
user hooks used incorrect virtual/physical addresses and did not observe those
user functions; their kernel hooks did execute. Diagnostic06 onward uses the
correct application addresses. FP0x10605B8 increments diagnostic counters; its
old observer label `event-dispatch` was corrected. Neither error was used to
claim a working application route.
