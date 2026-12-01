# TestBmp file-input execution — 1 December 2026

The receiver's native file stream can load our 408×132 performance bitmap, resolve its name, construct the bitmap with exact pixels, evict it and close its handle. This was executed in Unicorn with a host stdio model. It does not establish an external file upload or a command selecting the uploaded content on TestBmp. The full-area goal remains unmet; this is not a car test.

## What was executed

Three separate paired-emulator boots used read-only debugger observations. All seven pinned runtime image hashes matched before and after each boot. No vehicle connection, installed V1 change, firmware edit, forced callback or guest-memory write was performed. One observation run started the graphics emulator paused so breakpoints were installed before guest execution.

The active filesystem pointer at `0x29e9b6c` resolves to table `0x43a570`; its open callback is Thumb `0x1df46`. The file-backed asset constructor is ARM `0x2fa030`; its open method `0x2fa0e0` reaches `0x384e40`, the initialized fopen pointer at `0xcc9a3c`, then the C library and this filesystem callback. The callback constructs a VFS request and reaches OS service `0x98` through `0x3a247c`. A filesystem client exists; this alone does not identify an external file-transfer service.

Both asset-dispatch observation runs recorded the same two sources: type 1 at `0xad80000` and type 4 at `0x11525f8`. Neither recorded the type 2/3 file-path adapter, file-stream open, or the watched filesystem-open entry during its bounded observation period. This is not proof that no other runtime operation can open a file.

The existing type-4 stream uses vtable `0x50a7f8`, read method `0x17e512`, and a cached block reader `0x17e344`. The captured normal-boot state resolves its backing interface to `0x17e5ba`, which calls the partition-read functions `0x3ad8d8`/`0x3ad9ec`. It is not evidence of a network-fed image stream. The virtual object address is not a physical flash address.

The supplementary native replay executes the actual file-stream constructor, open/read/seek/close methods, package registration/parser/decompression/name lookup, bitmap constructor and cache eviction. The five C-library stdio operations are explicitly modeled using an owned in-memory file. Missing-file open returns false. After removal, named-package lookup misses; file handle state is empty. Performance fixture A's exact RGBA hash is `2cef9629812481171ba626411b24a3e3f85103fca08da3f77e426322228b3991`.

## Reproduction and limits

From the established workspace, with the exact private decoded 008 image and analysis environment:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/testbmp-file-input/file_package_replay.py --workspace . --output /absolute/path/to/new-result --variant 0
```

Use `--variant 1` for performance fixture B. Output directories must be new. The host model handles `fopen`, `fread`, `fseek`, `ftell` and `fclose`; native package decoding and bitmap construction are not substituted. Allocator/TLS/mutex fixtures and synthetic empty manager ownership are inherited from the existing verifier. Generated PNGs show the native decoded bitmap, not a screenshot of successful windshield selection. No external wire sender or runnable vehicle payload is supplied.

The practical missing operation is still an externally reachable publisher of a file-backed asset descriptor, plus a valid TestBmp selection for the supplied content. A successful file format replay does not supply either operation. The fixed normal-boot source vector and the earlier factory-name selection restrictions remain in force. V1 and receiver firmware remain unchanged.

Private evidence is retained in `outputs/hud-testbmp-file-input-2026-12-01`, including the three runtime observations, before/after hashes, original observer scripts, native stdio call records, custom package and decoded performance image. The Drive archive contains the evidence and source snapshot; firmware and raw evidence are excluded from Git.
