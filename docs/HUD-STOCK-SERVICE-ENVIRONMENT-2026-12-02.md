# Stock named-resource service environment — 2 December 2026

The current paired emulator has not omitted a section from the receiver's original NORboot container. All 16 sections are present, including zero padding. The application sections match the decoded inputs exactly. The kernel contains the existing emulator-setup compatibility changes at offsets `0xb4eb0`, `0xb4eb1` and `0xca58b`; this investigation introduces no additional image changes. Original source images remain unchanged. This distinction matters: preserving the existing emulator inputs does not mean its kernel image is byte-for-byte identical to the distributed firmware.

## Initialized state

A fresh paired boot was observed after the normal 80-second settling period. A read-only breakpoint at the main loop (`0x19c588`) established the main application's address space before reading globals. No native function was called, register altered or data written. The breakpoint was removed and the debugger detached.

- Main linked mount table `0xc56178`: first pointer zero.
- Cached VFS resource handle `0xd1844c`: zero. A zero cache by itself does not prove a remote service absent; the earlier real `fopen` attempt separately failed acquisition with `0xd1`.
- Client context `0xccae28`: points to `0xccae34`, with initialized context fields.
- SD controller count `0x40b15d60`: one.
- SD device descriptor `0x40b15d5c`: `0x408e7670`.
- First enabled SD descriptor `0x40b159dc`: enabled, with two nonzero runtime objects.

Thus a missing SD-controller configuration is not an explanation for the file-provider failure. The normal boot log records success for all ten linked boot modules, including SD/MMC, Resource Manager and System Resources. Those success messages do not prove filesystem server registration or a mounted filesystem.

Both final displays match the pre-observation baseline pixel-for-pixel, and final STOP is acknowledged. This is a service-environment observation, not an external artwork test.

## Reproduction and scope

`tools/emulator_picture_selection_008/stock-service-environment/verify_boot_coverage.py` independently compares the original decoded sections to the existing packed emulator image, checking length, padding, content and all recorded differences. The accompanying `prepare.py`, `run.py` and `read_service_state.py` reproduce the isolated post-boot observation using the existing runner.

Private evidence is retained in `outputs/v3-stock-service-environment-2026-12-02` and `outputs/v3-stock-service-state-2026-12-02`. The former includes the existing successful boot's original serial log and a parsed module summary; the latter includes the new boot, source snapshot, state reads, transport cleanup and display comparisons.

A stock VFS service may only be restored after its actual code, initialization and configuration have been identified. Implementing a host responder under the expected name would be a substitute, and would not satisfy the external-admission milestone.

## Actual initialized service registry

A second fresh boot, after the native registry initializer was traced, used the same read-only main-loop observation to inspect manager `0xe9f248`. Its count and capacity are both six. The actual objects register:

| Service | Instance | Version |
| --- | --- | --- |
| Testability `0101` | 96 | 1.0 |
| List `b00e` | 1 | 1.0 |
| Guidance `b006` | 1 | 1.4 |
| DisplaySink `b009` | 1 | 1.0 |
| ConsumptionHistory `b00a` | 1 | 1.0 |
| KombiInterface_2 `b011` | 1 | 2.0 |

These match the native platform-2 registration branch, independently of its synthetic object fixture. No separate DXS or named-package service appears in this counted registry. This does not exclude another IPC mechanism or unexamined methods within an existing service. Both final displays are pixel-exact to baseline. Evidence: `outputs/v3-stock-service-registry-2026-12-02`; reproduce by setting `OBSERVE_SERVICE_REGISTRY=1` on the isolated runner.

## Verified backup

Source commit: `ce28c51fd3d8eca13d041c4a8f315f8a373a64bf`.

The [private Drive archive](https://drive.google.com/file/d/1SA5tQn4RwEqMAtrkWL1nUqCgpud_1h6h/view) contains 85 individually verified files, including the new paired-emulator evidence. Archive size: 142593 bytes. SHA-256: `42370aff3886a86730a4ddb2a6dd7d3b14643ce8a4347e8de78b55bc80f1e806`. Drive size and MD5 match the local archive; permission metadata lists only the owner. Eight protected original hashes remain unchanged. Firmware images and the extracted head-unit shared library are excluded from this archive.
