# Manual MOST capture source

Imported from the owner-supplied reviewed kit on 4 December, without changes to its protocol, identity gates or capture controller. Source package SHA256: `35b6e411044c7e4d8d98984f72c0507111e773f8910ef464eb0d601bf1c4939d`.

The private ready kit includes reference ELF/build evidence under `target/` and `provenance/`, plus the new corrected target under `prepared/`. Those private artifacts are intentionally outside Git. Restore the verified private kit for building or use. The matching reference C source remains in `tools/v3_most_20261203/passive_socketipc.c`.

Current controller: pins the exact **repaired installed V2.1** manifest (`2d9812d9…`) and all15 component/configuration identities. `--installed-manifest` is required for any executed phase. Older kits fail before SSH. Shell `echo` supplies the validated nonce/PID marker; status-based file checks and verified exact-directory cleanup avoid unavailable `printf` and `rmdir`. Unknown completion still prevents cleanup; changed retrievals never overwrite originals.

The default command prints an offline plan. This remains a15-second **manual pilot**, not a startup recorder and not complete registry coverage. No live interface or target was opened in this preparation. See [both tasks and the startup qualification gate](../../docs/NEXT-CAR-MOST-AND-GEAR-2026-12-04.md). The old [next-trip report](../../docs/V2-1-NEXT-TRIP-2026-12-04.md) describes the historical V2-pinned version.

Offline runner tests require no private inputs: `python3 -m unittest discover -s tools/most_manual_capture -p test_run_most_capture.py -v`. The separate build/provenance tests require the private reference kit; do not bypass missing-input checks or place binaries in Git. The refreshed private kit already contains the unchanged qualified recorder and reference files; no rebuild is needed.
