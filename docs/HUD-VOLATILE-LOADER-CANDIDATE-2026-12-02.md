# Exact008 volatile-loader candidate assessment

The two inspected OS labels do **not** establish an admitted runtime application-loading interface. This is a bounded result for these candidates, not proof that every possible runtime interface is absent. Runtime named-resource reload remains a separate research path.

The inspected original OS image is `5ffc-40800000.bin`, SHA-256 `39a204f018820684dfdee00821fa964c0e70ec29ddb0675635f0fcee6c2118e4`. All work was offline. No physical receiver, installed V1/V2, or original firmware image was modified.

## Boot timing text

The string “BootTime Measurement - Loading and executing binary from Memory” at `0x4080bfa1` is referenced by an ADR instruction at `0x4080bf22`, inside `0x4080bef0`. That routine reads already-recorded timing values at `0xedf20000`, formats output through `0x408a47f8`, and prints through `0x4080c5e8`. The nearby “F ELF Loader Time” label belongs to the timing report. These references are reporting evidence, not a callable binary loader or an external admission path.

## Named `loader_pages` client

The actual client at `0x408a71f8` resolves the name `loader_pages` through `0x408af1bc`. It caches the result at `0x410488f4`; failed lookup is cached as `0xffffffff`. When lookup succeeds, the client sends four words through `0x408a87d0`:

```text
[0x82, caller_supplied_scalar_or_object_token, 0, 0]
```

It supplies no image length or entrypoint and does not dereference that token as a binary/header buffer. Caller `0x4088667e` tries this operation, then falls back to `0x408a7d88` on failure. Its callers include unrolled cleanup loops at `0x4088b734..0x4088b780` and `0x4088b85c..0x4088b8a6`. Resource disposal is an inference from that cleanup context; no recovered symbol names establish a stronger semantic contract.

The client does not demonstrate that its named server is registered, available, permitted to this application, or capable of loading executable images.

## Native verification and limits

`tools/emulator_picture_selection_008/autonomous-native/verify_os_loader_pages.py` executes the unchanged client and its caller in a bounded Unicorn fixture. Four cases pass, each with two calls:

- Successful lookup followed by cached-handle reuse.
- Failed lookup followed by cached absence, with no IPC send.
- IPC failure propagation.
- Caller fallback after unavailable named service.

Named-object lookup, IPC, fallback operation, and status handling are explicit intercepted boundaries. The test verifies request formation, cache behavior, and caller branching. It does not execute a server, establish service admission, parse an executable, deliver an application, or prove runtime loading.

Private artifacts are under `outputs/v3-os-loader-candidate-2026-12-02/`: `native-loader-pages.json` contains fixture results, and `assessment.json` includes selected native instructions and evidence boundaries. No grounded executable-loader/header parser was identified in these two candidates, so no purported ELF-load test was substituted for the actual result.

Reproduce from the workspace root:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/autonomous-native/verify_os_loader_pages.py --image outputs/hud-external-command-2026-11-30/decoded008/5ffc-40800000.bin --output outputs/v3-os-loader-candidate-2026-12-02/native-loader-pages.json
```
