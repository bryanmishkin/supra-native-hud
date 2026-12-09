# 9 December road failure: clean withdrawal followed by persistent inhibition

**Later update:** the [two-file repair has now been installed](HANDOFF-REPAIR-INSTALLED-2026-12-09.md). The owner confirmed normal HUD return after restart and disconnected before post-restart machine checks. The collection/candidate narrative below describes the preceding state and remains the original engineering record.

The original logs establish a supervisor decision, not a worker crash signal. At **15:23:36 America/Chicago**, it latched `factory send without pre-send coverage`. All three worker exits in that boot had status 0, reason `factory_navigation_request`, and proven cleanup. The last worker stopped about 6.7 seconds before the terminal fault. This matches the owner's report that only the performance row disappeared while factory speed remained visible. [Owner record](evidence/road-failure-20261209-1523.json); [measured evidence](evidence/road-handoff-fix-20261209.json).

The car is disconnected with public 2.1.0/internal 2.4.1 unchanged. Permanent `enabled` is present, but `disabled` contains the coverage fault. **It was not restored.** The owner canceled restoration; the preceding attempt stopped during a read-only binary read, before any mutation. No installation, fault reset, settings/startup change or restart was performed in that collection session. Ramp stays on hold.

## Original evidence

The new private collection has 116 command outputs, 7,899,370 stdout bytes, fault/status/worker/pressure/trip journals, process state, capture and exact installed identity checks. Every stdout/stderr hash was reverified. The private originals ZIP contains 305 files plus its manifest, is 17,776,662 bytes, and has SHA-256 `7b4949303f0eeb9fff6bec071aec02b85c96685cea6e72937a657e3512a3b089`. Its downloaded Drive copy matches and passes ZIP integrity checks.

| Evidence | Finding and limit |
| --- | --- |
| Latest fault and trip generation 20 | Terminal epoch 1796851416; cleanup proven; three clean stops; persistent coverage quarantine. Older December 8 transport-close faults are separate. |
| Last worker pressure journal | 497 complete pressure pairs; final reader event reports zero accumulated failures and last success at 260251 ms. This does not qualify every metric or every trip. |
| Gear journal | 37 valid and 27 unavailable rate-limited events, including unsupported/transitional raw encodings and one diagnostic-unavailable event. These are events, not counts or failure rates of all gear polls. No unvalidated value was remapped. |
| Hook trace | At 266956 ms, HANDOFF_CHECK is followed at 266969 ms by FACTORY_SEND without a broker-result event. Nearby exchanges record BROKER_CLEAN; a later one records BROKER_UNCERTAIN. Neither errno nor the offending packet was retained. |
| Startup PCAP | 8,337 complete records, 2,097,138 bytes, no record truncation. It ends about 229.93 seconds before the fault and contains a boot clock correction. It cannot identify the failing message; raw first-to-last wall-clock span is not elapsed capture duration. |
| Fault packet files | Installed code retained correlated rejected replies, not uncovered outgoing messages. Missing files do not establish an empty packet or false fault. |

## Implemented correction

The old hook immediately abandoned nonblocking local broker connection errors other than EINPROGRESS without logging why. Holding a real Linux AF_UNIX accept queue full produces EAGAIN; the old hook then sends the factory message in about 12 ms without PRE1 registration. A missing legacy worker socket does not repair that omission. This reproduces a concrete defect and matches the silent-return pattern. **The car's original errno remains unknown.**

The hook now retries EAGAIN/EWOULDBLOCK/EINTR only before sending registration bytes, with a fresh socket per attempt. It logs connection stage, errno, first retry, recovery and final failure. One three-second deadline covers broker connection, registration/reply and legacy fallback; it cannot stack another three-second fallback. Waiting for the existing process mutex is outside that transaction deadline. Requests are never replayed after partial delivery, lost replies or uncertain replies. Factory priority and the exact registration/ownership guard are preserved.

FactoryLease and the supervisor now save the first bounded uncovered observed packet and, for a mismatch, its registered counterpart. New RAM evidence files are `failed-factory-observed.bin`, `failed-factory-presend.bin` and `coverage-failure.json`. Persistent fault snapshots include the missing-registration/mismatch distinction and both sizes. Full packet files still require retrieval before restart. This evidence never grants drawing or clears quarantine.

## Validation and candidate

| Check | Result |
| --- | --- |
| Old-code negative control | Full local socket queue reproduces an unregistered factory send. |
| Existing ABI suite | 10 cases each for Navigation and HMI pass. |
| Additional errors | Six per ABI: fragmented CLEAN, missing broker with legacy cleanup, uncertain reply, lost reply, truncated reply and silent-broker deadline. No registration replay or fallback after delivery. |
| Backlog | Both ABIs/roles: released queue registers exact bytes and receives CLEAN before sending, about 197/199 ms. Permanently full queue returns after about 3.02 seconds with an explicit failure. |
| Coverage policy | Existing lease suite plus missing/mismatch/first-failure/bounds tests pass. |
| Actual host supervisor | Two disclosed local test-ingress cases retain exact bytes, preserve enable, persist inhibition and exit without starting a worker or capture interface. |
| Target compilation | Both affected components build using licensed QNX 6.5, GCC 4.4.2 ARMv7 little-endian, C++98, warnings as errors. |
| Static audit | ARM32/EABI flags match accepted components; hook exports unchanged; no unresolved strong imports or missing retained libraries. Only added hook import is usleep. Supervisor interpreter remains /usr/lib/ldqnx.so.2; shared hook has none. |

There are **38 socket/ABI and supervisor scenarios**, plus two C++ suites and the retained old-code control. Linux socket behavior and Mac supervisor execution are not QNX execution. Failed build attempts are preserved: qcc initially wrote objects into the read-only source mount; the isolated copy initially omitted an included source file. The final build uses the corrected disposable copy. A relocated host test initially could not load its fake library; explicit local test library lookup fixes that harness dependency. No failed control contacted the car.

Candidate hashes:

- Hook: `e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676`.
- Supervisor: `29e7e82a480877ef97478612d4db302c1705b4d7266a65be8e81fda355b3a6cf`.

Exact rollback hashes:

- Hook: `1014c6db92db42a8a282f2f83a9783d2997c8d374db5ce0725d2d3b6c029c63a`.
- Supervisor: `bef7f6faff2c648566ac0959dc0c93a65a845d73ce3317793a85c5af0f2805af`.

The worker remains `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488`. Menu, preferences and startup configuration are unchanged.

The transaction core is `tools/handoff_repair_transaction.py`; `tests/rehearse_handoff_repair.py` runs against the exact private package. It has no connection or activation CLI.

Reproduction entry points: `environment/test-broker-recovery.sh`, `tests/resident_coverage_evidence.py`, `environment/build-handoff-recovery.sh`, `tools/audit_handoff_recovery.py`, and offline-only `tools/prepare_handoff_recovery.py`. The latter makes a private two-file **review kit**, with verified rollback, not a normal upgrade manifest.

## Remaining installation boundary

The source correction and offline tests are complete; physical reliability is not established. The pinned transaction core now passes 57 exact-package host-filesystem cases: success, interruptions before/after all 23 mutating operations, rollback, partial staging, wrong files/fault/settings/enable, stale directory symlink, and refused runtime/ownership gates. This preserves enable, settings and fault inhibition through incomplete swaps. Process absence, QNX runtime execution and receiver ownership are explicitly modeled in those host tests; the verified-session backend must supply their actual checks before use. The ordinary worker/menu upgrader neither replaces this hook nor authorizes clearing this fault. Preserve enable, settings, menus, worker, original factory files and startup configuration. Archive the exact fault only after fresh identity/cleanup/ownership checks and verified replacement; refuse a different fault or unknown bytes.

A newly authorized connection must qualify loading and local handoff on QNX before replacement. A normal owner restart is then needed for existing factory processes to load the changed hook, followed by health/factory-return checks. Road stability remains a separate test. No new access method, service restart, receiver modification or firmware operation is included.

[Verified private recovery receipt](evidence/road-handoff-recovery-20261209.json): original logs and correction archive both passed downloaded readback. The correction archive retains source, exact candidate/rollback, failed attempts, tests and an incremental Git recovery bundle.
