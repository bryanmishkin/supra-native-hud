# Stock lifecycle without debugger — 2 December 2026

This isolated paired-emulator experiment removes the debugger from the completed Stock Consumer Swap architecture. It tests whether external factory selection and existing V1 custom Guidance replacement work without execution pauses or debugger timing. It does not connect custom uploads to TestBmp's named provider.

Two distinct phases run on unchanged image copies:

1. Twelve factory full-area selections (5c/5d), including repeated unchanged selectors. No intervening STOP during this sequence.
2. A single Guidance setup followed by 255 custom 230×36 uploads and reference changes, alternating the two owned image IDs. After each change, the previous resource is removed and verified absent. No repeated focus or STOP during this sequence.

The factory phase is stopped before Guidance begins. Cleanup withdraws the Guidance graph, removes owned resources and verifies both displays against the original baseline. Synthetic demo values are used; this is not live car telemetry or a new installed V2 design.

The emulator launch arguments for both processors are captured and checked for absence of debugger/paused-start arguments. No debugger socket is opened by this experiment, no native calls are injected and no receiver memory is written by the test. External transport records and actual output PNGs are retained. The renderer's existing emulation support remains unchanged.

The control client targets a 100 ms cadence, with one-second pauses for selected screenshot samples. Reported transaction times exclude these sampling waits and are not measured display latency or a sustained end-to-end frame-rate claim. Whole-system memory stability and factory warning onset are not measured by this run.

## Reproduction

Use the private workspace's analysis environment:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/stock-no-debug/prepare.py --workspace . --experiment outputs/new-stock-no-debug
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/stock-no-debug/run.py --workspace . --experiment outputs/new-stock-no-debug
work/analysis-venv/bin/python work/supra-native-hud/tools/emulator_picture_selection_008/stock-no-debug/analyze.py outputs/new-stock-no-debug
```

The run source snapshot is preserved; checked-in runner cleanup removes an unused historical boot-observer option. The captured process-command proof was collected separately while both emulator processes were running; the checked-in runner now performs that same check automatically. The analyzer requires it and does not infer debugger absence merely from successful rendering.

See [V3 path register](V3-PATH-REGISTER.md) for completed findings and unproved boundaries. External full-area custom admission remains the primary gap, independently of the lifecycle controls tested here.

## Verified result

All 12 factory frames matched their selector control, and the two controls differed. All 255 custom updates completed with 65 distinct source images; all 18 captured custom frames matched the uploaded 230×36 pixels exactly. Both final displays were pixel-identical to baseline, with no transport or cleanup errors. Update transaction median was 9.96 ms, p95 14.15 ms, maximum 112.81 ms. These are transaction durations, not displayed refresh latency.

Private evidence: `outputs/v3-stock-no-debug-2026-12-02`. The exact executed source, process arguments, all request/reply records, source pixels, screenshots and assertions are preserved. Original protected hashes are verified again during packaging.

## Backup

Source commit `336dc33` is pushed. [Drive evidence](https://drive.google.com/file/d/1eTYjb25fbvYQQw58dJsw_0d0FwYacCxe/view) contains 2,261 individually verified files, 667,254 compressed bytes. SHA256 `c6d3bbc3054d0c8730938a7a613a88acf40d164c6820a7184ffa9214294778c5`. Drive size and MD5 match; returned permissions list only the owner. Eight protected original-image hashes remain unchanged.
