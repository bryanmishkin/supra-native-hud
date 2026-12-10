# Offline stability correction — 10 December 2026

Follow-up: [RPM recovery and the matched next-session kit](RPM-RECOVERY-2026-12-10.md) supersede this report's pending RPM-recovery item and target binary identities. The tests and intermediate artifacts below remain retained evidence.

The reproduced callback-timing and cached-source defects are corrected and tested offline. Once a diagnostic session has selected the factory provider, temporary unavailability no longer redirects it to Ethernet. Separate critical-event retention now preserves compact diagnostic failures, factory withdrawals, worker exits and RPM exit state independently of routine samples.

These changes are **unreleased and not installed**. Public2.1.1 is the exact previously installed handoff repair; it does not include this work. The vehicle, saved settings, permanent startup, original inputs, V4 and held Ramp kit remain unchanged.

## Changes and boundaries

- Native diagnostic callbacks retain queue, dispatch-selection, receipt and caller-return timestamps, provider generation and rejected-reply count. Pressure, manual gear and optional metrics validate against callback receipt. Sample age remains request-start time. Dispatch-selection is not a measured driver-send timestamp.
- Complete pressure pairs and individual gear/extra readings carry their original transport provenance. Cached samples retain their original timestamps and freshness ceilings while the route is busy or unavailable. Cross-generation or mixed-source pressure pairs are rejected. No stale-value grace or larger freshness limit was added.
- After factory selection, the reader waits for that route to become eligible instead of attempting Ethernet and adding unrelated connect failures/backoff. Before any factory provider has been observed, the pre-existing fallback remains. Queued/sent ownership, late-reply draining and poisoned-generation guards remain intact.
- A timed-out request with no final reply can still leave diagnostics unavailable. This change does not invent a drain witness, clear the outstanding request or prove recovery from permanent provider silence. Provider loss clears visibility at the original freshness limit; it does not refresh cached values.
- The native RPM feed records request/reply counts, last request, last valid reply, last parseable MOST callback, poll progress, send start/end, in-flight state, subscription/registry state and resets. A snapshot is retained at worker exit. `last_any_callback_ms` includes non-RPM MOST messages; `last_valid_ms` is RPM-specific. Matching Status messages have no request nonce, so the counters do not prove one-to-one request/reply attribution.
- RPM polling, its single pending request,300ms stale-source withdrawal, shift-light suppression and factory priority are unchanged. The five retained morning RPM exits remain an unresolved road cause. New observations distinguish stalled poll/send/receive progress on a future occurrence; they do not retroactively recover the missing7:30 event.

## Retention

Each of16 resident-session slots now has two256KiB detail segments and two128KiB critical segments, plus its existing start/lock records. The maximum journal segment allocation increases from8MiB to12MiB; the8MiB free-space reserve is retained. Detail rotation cannot remove early critical events. Critical events can themselves rotate, old session slots are reused, contention drops are counted, and writes are not power-loss durable. No complete-drive guarantee is made.

The existing file lock is supplemented by a nonblocking process-local mutex: POSIX record locks alone do not serialize threads in one process. Writes remain bounded, with no per-event fsync. Critical factory records are written after replying to the handoff requester. Diagnostic failure/recovery records use the existing coalescing, and route-state observations are rate limited. Collection now includes both critical segments from all16 slots. The new worker and supervisor must be qualified together; an old supervisor does not allocate these new files.

## Offline results

| Check | Result and scope |
| --- | --- |
| Production reader regression | Timely callback plus late caller accepted; immutable source age; cached source preserved during provider loss; optional-metric timestamp propagation; genuinely late reply rejected |
| Native feed implementation with recorded DSI boundary |30 diagnostic replies; actual queue/callback timestamps; timeout isolation; wrong source/ECU and reconnect poisoning controls preserved |
| Actual fast-RPM implementation with modeled DSI | Pending/reply/error/detach/wake controls and new exit-state counters passed; no added queued retry |
| Actual host worker with modeled MOST/RPM and loopback renderer |15 cases passed: defaults, all extras, missing provider, wrong ECU, invalid gear, slow provider, STOP during wait, measured default/extra/mixed timings, late recovery, provider loss, Ramp, delayed caller, factory yield |
| Delayed-caller case |21 ambient replies arrived60–65ms after request; caller returned117–124ms after request. Boost and gear remained valid, with no failure records. These are host-fixture timings |
| Complete-pixel rendering checks |150 slot/layout combinations,13 colors, existing freshness limits and settings persistence passed. Gear and speed provenance are tested independently of the boost source flag |
| Trip journal | Detail/critical rotation independence and caps,16-slot reuse, real process and thread contention, reserve refusal, partial writes, invalid index and symlink refusal passed |
| Collector |13 read-only collection/provenance/failure tests passed; both critical files included |
| Supervisor evidence |2 actual host-supervisor coverage-failure cases retained exact event/terminal evidence and preserved permanent enable |
| Supervisor lifecycle |2 radio/navigation withdrawal-return cycles, unacknowledged-idle suppression, explicit cleanup and uncertain-cleanup quarantine passed. This control uses the actual host supervisor and a TCP diagnostic worker variant with modeled endpoints; the15 cases above cover the factory diagnostic worker |
| QNX build/static audit | Both affected binaries compiled with retained QNX6.5 GCC4.4.2, ARMv7 little-endian EABI5, interpreter `/usr/lib/ldqnx.so.2`; required library names and strong imports resolved against retained target libraries |

QNX artifacts were **not executed on the head unit or in a QNX runtime**. Host renderer tests do not establish native receiver rendering, road endurance, ECU source age or physical display latency. No install transaction or new upgrade archive is claimed here.

Worker SHA-256: `fffd0c9a5038c5366a57c8d94f6ac3fae6fd4e6f993d5450f3204a161eb9f989`.

Supervisor SHA-256: `695972df6b4bc30b0ddfae5b9d99130d106419f1981c2ee11d107eb1d3bdaa84`.

Failed controls are retained privately: Docker was initially closed and was opened without reset/prune; the host journal fixture initially ran an assertion before allocation, then created files with0644 permissions that the production ownership guard correctly refused; the first legacy supervisor harness invocation omitted its existing manual-gear fixture flag. Corrected fixture runs passed without weakening production checks. All original logs and prior negative controls remain available.

## Next decision

The next candidate can incorporate these two binaries after a matched upgrade/rollback transaction is prepared and reviewed. Preserve the installed2.1.1 pair until then. Obtain new critical records during ordinary use after separately authorized qualification. Do not describe the unresolved lost-reply/RPM cause as fixed or the held Ramp archive as containing these changes.

See [source incident analysis](STABILITY-ANALYSIS-2026-12-10.md), [sanitized verification](evidence/stability-fixes-20261210.json), and [current release](RELEASE-2.1.1.md).

Private recovery is complete: owner-only Drive metadata and a downloaded archive readback matched all526 manifested members. [Verification receipt](evidence/stability-fixes-recovery-20261210.json).
