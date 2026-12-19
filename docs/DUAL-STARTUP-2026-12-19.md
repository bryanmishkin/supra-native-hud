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
