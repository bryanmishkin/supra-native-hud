# Next connection: stabilization candidate, unchanged menu

Prepared offline for the exact repaired internal2.4.1 / public2.1.1 baseline.
Candidate internal2.4.3-stability / public2.1.2-candidate is **not installed or released**.
Do not substitute the held Ramp package or withdraw the current public2.1.1 release.

The kit changes two files in the existing writable application directory: the
worker and resident supervisor. It preserves the repaired factory handoff library,
all menu files, original starter configuration, saved preferences and permanent
`enabled` token. No firmware operation or menu filesystem remount is needed.
The original two binaries are included as exact rollback copies.

At the next separately requested parked-car connection:

1. Pull surviving logs before any restart, including both critical segments when
   available. Verify the actual baseline hashes, permissions, current activation,
   fault/disable state, saved preferences and free space. Resolve an unexpected
   identity or fault instead of overwriting it.
2. Run the existing target loader/read-only preflight for the exact new worker
   and supervisor. Static ABI/import checks alone do not establish target execution.
3. Stage the pinned pair and unchanged-menu verification package. Stop the old
   application with proven display cleanup; switch both files under the existing
   transaction inhibition. Preserve `enabled` throughout.
4. Verify exact binary and menu hashes and unchanged preferences. Use permanent
   `activate`, with `--menu-package unchanged-menu`, rather than one-boot `arm`.
   Verify the enabled token and absence of our transaction inhibition.
5. Owner performs one normal iDrive restart. Check advancing RPM/heartbeat, worker
   and supervisor identities, critical-journal allocation, menu/settings retention
   and normal display return. No automatic five-minute trial is required.
6. Save the machine and owner observations, preserve new logs, and disconnect.

The packaged controller defaults to an offline plan. It requires the existing
verified session and an explicit execute action for vehicle operations. Run its
`preflight`, `stage`, `freeze`, `switch`, `activate`, and `verify-candidate` phases
using the existing checked workflow. The `activate`/`rollback` phases require the
included `unchanged-menu` package; it verifies those files without modifying them.

If target checks fail, retain evidence and restore the pinned original pair under
the same inhibition using `rollback` and the unchanged-menu verifier. Never remove
an unfamiliar fault marker. Restoration must verify original hashes, permanent
startup, settings and normal operation; it is not inferred from a completed copy.

Offline scope: real host worker/supervisor/feed with modeled service replies and
loopback display transport; retained target ABI/import audit; transactional
upgrade/rollback interruption rehearsal. This does not establish the car's missing
upstream RPM-reply cause or certify road stability. The next road run is validation,
with critical failure state retained independently of high-volume sample logs.
