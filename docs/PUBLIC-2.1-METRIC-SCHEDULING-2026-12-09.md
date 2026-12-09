# Optional metric starvation correction — 9 December2026

**The installed candidate can indefinitely starve all five added readings even when pressure and gear are healthy.** The worker calls `StandardMetricReader::service` after the pressure pair and gear, but the old implementation returns whenever that preceding work took50ms or more. It therefore never discovers support or requests a value. If it previously read values during a faster period, all retained samples eventually expire.

## Original evidence and reproduction

The latest pre-upgrade2.0.1 pressure journal contains286 ordered complete pressure-pair/gear sequences. First pressure request to gear reply takes52–71ms, median58ms; **all286 exceed the candidate's admission cutoff**. This is a lower bound for prior primary work, not a post-upgrade request capture. The analysis only uses original accepted response records, keeps their order and rejects incomplete sequences; intervening non-response log records are not message boundaries.

The real host worker was tested with disclosed loopback peers and simulated RPM. Adding25ms to each healthy primary response yields approximately75ms primary work:

| Control | Old worker | Corrected worker |
| --- | --- | --- |
| Slow primaries from startup | Zero standard requests; all extra readings unavailable |39 standard requests; all five readings valid at end |
| Fast startup, then slow primaries |12 standard requests, then starvation; all five expire |39 standard requests; all five remain valid after warmup |

The old behavior is retained as an explicit expected-failure control, not silently replaced by the corrected test. These are software fixtures, not captured vehicle replies.

## Change and limits

`src/standard_metric_reader.inc` removes only the elapsed-primary-time admission cutoff. The existing shared owner publishes pressure/gear first, then permits at most one due optional transaction with its existing50ms deadline. Support masks, selected-only requests, response validation, sample expiry, one-second optional retry and shared connection recovery remain enforced. The100ms minimum cycle spacing remains; total cycle time may exceed100ms when actual work takes longer. This trades bounded additional primary-cycle latency for guaranteed optional eligibility, not guaranteed values from an unavailable ECU.

Nine production-worker cases pass: defaults, all extras, duplicate selection, unsupported pages, silent replies, wrong replies, isolated speed failure, slow primaries and slowdown after warmup. Both slow-primary cases retain valid pressure and gear. All five healthy extras remain valid after warmup, speed request spacing remains under450ms, RPM consumption gaps remain under100ms, and every case ends with verified cleanup and zero owned resources. Maximum observed RPM gap across this run is17ms; it is simulated host-feed timing, not a physical latency measurement.

Two focused recovery cases also pass: an optional-request timeout honors the shared retry and restores valid pressure/gear, and STOP during recovery cleans up with unavailable values remaining unavailable. The first run mistakenly used the default100ms host RPM stub against the test's strict<100ms assertion. That failed run is retained; the rerun explicitly selects a10ms simulated RPM file source without relaxing the assertion. Its largest observed gap is19ms. `tests/diagnostic_recovery_worker.py --simulated-rpm-period-ms 10` records this fixture choice in its result.

The new QNX artifact is built/audited separately from the installed candidate. Its SHA-256 is `b8fd44fa50dfe482c7169603f6658004565344d41ff074b5db1e279f004973d0`; compiler is the retained QNX6.5 gcc4.4.2 ARMv7 little-endian C++ target. Build identities and results accompany the private evidence. It has **not** run on the head unit and has **not** been installed. The first isolated build attempted intermediate object creation in a read-only mount; that failed build is retained. The corrected build uses a disposable writable source copy.

The incident's post-upgrade log remains unavailable, so support-response compatibility and other runtime failures remain open until that log is retrieved. Do not claim the physical symptom is resolved or replace the old exact rollback. The menu and resident do not need this source change.

Private evidence: `public21-scheduling-20261209` and the original session's `analysis/primary-latency.json`. [Sanitized identities and results](evidence/public21-car-scheduling-20261209.json) distinguish installed and corrected bytes. Tests run through `tests/v21_metrics_worker.py`; `--cases slow-primary slow-after-warmup --expect-starvation` is for the preserved old worker only.
