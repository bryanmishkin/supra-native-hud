# Exact 008 recovery and external-command investigation — 30 November 2026

The owner's holiday files were present in Drive. The initial text search omitted binary files; a root file listing recovered all four SWFL 00005ffb/5ffc/5ffd/5ffe **008.000.000** binaries and XML companions. Do not ask the owner to acquire them again. The earlier 004-only investigation is historical. V1 was restored and verified before disconnect; all work here is offline and changes no V1 component.

## Recovered holiday work

Seven private archives were recovered and read: receiver compatibility/binding, ingress validation, native registry, stock-interface decision, composition/IPC, asset-binding lab, and custom-binding proof kit. The first five contain the exact 008 investigations. They cover 244 external-event mappings, fixed selectors, named versus numeric image registries, guidance/list model predicates, scene composition, and the 502-descriptor IPC table. Those results are prior work, not newly executed car tests. The November 30 factory RGB/grid/measurement observations supersede the old pending-factory-test status, but do not establish arbitrary uploaded-image access.

Private originals, their Drive IDs and SHA-256 values, recovered reports and decoder outputs are retained together. Decoding checks layout and coverage; it does not authenticate OEM signatures or prove byte equality to the installed ECU.

## New exact-008 execution

`tools/verify_hud_asset_package_008.py` executes the actual package registration, parser, name resolution, zlib decompression, owner checks, duplicate-name priority and removal. Two original 408×132 packages decode exactly (215424 pixel bytes each). A separate actual provider call reaches the bitmap-constructor boundary with the correct bytes. Registration is `0x2e5bf8`, lookup `0x2e5b10`, removal `0x2e5c88`, provider `0x2e9de4`; execution stops before constructor `0x2ed480`.

The harness supplies synthetic owner/empty globals and bounded OS allocation/free/TLS/mutex and UI-notification substitutes. It does not stub parser, resolver, decompressor or owner checks, and does not patch firmware instructions. GPU construction, provider-cache teardown, external upload, warning arbitration and live rendering remain outside its scope. The CE51 packages are offline fixtures, **not vehicle payloads**. Duplicate registration still resolves the first package; it cannot safely replace a factory asset.

`tools/verify_hud_external_dispatch_008.py` executes all 36 native command-name lookups with actual string comparison, rejects four absent names, checks eight diagnostic routing cases, and executes an internal mode transition. Each effectful command stops at its handler entry. Thread/graphics initialization, status and notifications are intercepted for the internal mode fixture. The observed debug table includes the fixed image viewers, but no package registration/select command. This is a statement about this table, not every conceivable receiver interface.

The internal module-1/command-3 mode request is **not a demonstrated Ethernet operation**. Neither it nor register/memory writers are proposed car tests. The outer FE60/FE61 versus FE80/FE81 route changes with mode; an internal parser accepting bytes does not establish external admission.

Both new native tools passed twice in separate processes. They require the exact image hashes below; receiver004 is not accepted.

## Additional upstream tracing

The second package-loader path is a startup preload thread: `0x10d6be → 0x17cf7e`, thread entry `0x17cf70 → 0x17cf9c`. The normal startup caller also feeds the asset-list setter `0x193f24`, which publishes internal asset-list events. No external producer follows from these references.

The independent 16-slot IPC fallback at `0xd5cd38` has no registered callbacks in the observed normally booted exact-008 paired-emulator configuration: a read-only snapshot after both displays produced frames found all 16 slots zero. This does not rule out registration in other configurations or later states. New immediate-construction scans did not identify a setter. The nearby `0xd5cd30` pointer belongs to a structured metadata table, not a demonstrated callback registration. Nearby MOVT candidates refer to other globals (`0xd5ba64/68`), not this slot array. Candidate scans include code and data and do not prove global unreachability or live slot contents. Preserve this uncertainty rather than sending unknown records.

## Reproduction

Requires Python with Unicorn. Main image SHA-256:
`4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`.
Data image SHA-256:
`bb8aa02a0523f1e1e68c0dbba9ce8e2e4ec9d73903e38c8d9ce27027088da996`.

```sh
python tools/verify_hud_asset_package_008.py --image /private/decoded008/5ffc-49800000.bin --output /private/package008
python tools/verify_hud_external_dispatch_008.py --image /private/decoded008/5ffc-49800000.bin --data /private/decoded008/5ffc-4a450000.bin --output /private/dispatch008.json
```

## Current decision

The exact-version mismatch is resolved. The internal custom-package path is now demonstrated on the recovered 008 image. An externally reachable owned upload and a full-surface custom selector with inverse cleanup are still not established. No new car command is admitted by this checkpoint. Do not repeat completed factory-pattern, strip or Hz cases. Continue the external ownership/registration and selection trace; keep the recovered custom A/B visual proof kit for use only after a verified sender exists. V1 stays intact.

## Saved checkpoint

Source commit `d2fe345376a691356e739019ceae285850e668d9` is pushed on `v2-ux`, incorporating the concurrent parked-results and next-pass updates without dropping them. [Private archive on Drive](https://drive.google.com/file/d/1jhKCtdU6v44BIjPCkMtXXxfLW2xSt6PI/view) contains 190 files, including original firmware, recovered holiday archives, decoded images, both native runs, static traces and source. Size: 45840695 bytes. SHA-256: `49427ac5029ef977410df3cd9f468bb631d38611345f75a39a24b8bc146ccb4e`. Every manifested file hash was verified after ZIP creation; Drive metadata readback confirmed the same name and size. This receipt is later than the archived source commit.

## Outer-to-inner diagnostic execution

`tools/verify_hud_debug_request_route_008.py` executes the normal initialized-mode outer request parser and both selected downstream branches together. Eight cases cover FE60, FE61, FE80 and FE81, each with no suffix and with an original custom-name image-viewer suffix. FE60/FE61 reach the ordinary routine dispatcher at 0x3b0e70 and produce the negative reply 7F 31 11. FE80/FE81 reach 0x153ecc but never reach command-name lookup. All cases retain initialized mode 1. This closes the earlier gap where the ordinary dispatcher was intercepted at entry.

The fixture supplies zero-initialized response storage and the existing bounded allocation/TLS substitutes. Reply delivery and logging are intercepted; the routing and ordinary routine decision execute actual 008 instructions. This is an offline parser result, not an Ethernet or car test, and not a universal claim about every receiver interface. No register writes or graphics handlers execute. The custom-artwork goal remains open.

Reproduce with the previously recorded exact images:

```sh
python tools/verify_hud_debug_request_route_008.py --images /private/decoded008 --output /private/debug-ingress.json
```

The fallback snapshot was read through the developer inspection port, validating the application physical mapping against the first 64 bytes of the exact image. No memory writes, breakpoints or internal function calls were used. The emulator run had a 240-second watchdog and was stopped after inspection. This observation closes the normal-boot slot-content question; it does not prove an external artwork vector.
