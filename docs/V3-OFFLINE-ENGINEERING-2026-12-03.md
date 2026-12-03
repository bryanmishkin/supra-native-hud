# V3 offline engineering — 3 December 2026

No receiver firmware, installed V1/V2, startup configuration or physical vehicle was changed. Eight protected local original hashes still match. Experimental source is under `experiments/v3`; the production renderer, worker and telemetry sources are unchanged.

## External video and HUD routing

Coordinated with the V4 chat rather than repeating its transport work. Existing stock-draw probes establish alpha composition and an expanded occupied cluster region, but no external full-area HUD binding. V4's fresh-boot investigation is checking a HUD redraw that sampled a different surface between earlier video draws, and the scene drawn before the speedometer. This is a concrete pending routing lead, not proof of custom 408×132 HUD admission. No repeated numeric-upload, factory-selector or Toyota kernel comparison was performed here.

## Selective firmware pipeline

`tools/firmware_pipeline/selective.py` lists an archive and selects only nonempty bin/XML pairs for 3313–331B and 51D6–51D9. It validates paths, pairing, extraction member set, size, CRC and SHA-256; a changed archive or extraction error prevents a verified manifest. Output goes into a separate directory. Solid archives can require reading/decompressing intervening blocks, but unselected members are not written.

The incoming **4.59.40** directory contains 44 selected members totaling 216,391,074 bytes:

- High 3313–3316: 004_040_011 and 005_010_007.
- Mid 3317–331B: 006_002_004 and 006_016_000.
- Rolls-Royce 51D6–51D9: 008_000_000.

These are real payload entries as well as zero-byte markers, correcting the earlier assumption that only markers would be available. However, actual selective extraction returned data errors; these partial files remain **unverified** and were not compared. The older local file named `v.4.14.14_PSdZData_Full.7z` could not yet be listed (unexpected end). Listing success is not download completion. Neither file is established complete or valid.

`compare.py` consumes only verified selections, rechecks both input hashes, uses the existing stock SWFL decoder, rejects unsupported compression, invalid ranges, overlap and decoded length discrepancies, and indexes per-segment hashes plus VFS/TestBmp/MaskImage/composite/package/video markers. Output budgets are 512 MiB per segment and 4 GiB total. Identical segments are grouped across models. Marker matches are leads for native caller/service comparisons, not evidence of external accessibility. Do not silently substitute a newer Mid version for the emulator's expected version.

Five unit tests pass. A tiny synthetic 7z fixture also passed actual selective extraction and strict segment decoding, with unrelated payload excluded. Real cross-platform native comparison remains dependent on verified downloads; corrupt partial files are excluded from backups.

Example, from the repository, after download completion (use a fresh output directory):

```sh
python3 tools/firmware_pipeline/selective.py --archive '/path/to/completed.7z' --sevenzip ../7zip-local/7zz --out ../../outputs/new-selected-run --extract
python3 tools/firmware_pipeline/compare.py --selection ../../outputs/new-selected-run --unpacker ../hmiemu-reference/hmiemu/setup/swfl_unpack.py --out ../../outputs/new-comparison-run
```

## Application lifecycle and graphics

`experiments/v3/application.hpp` is a transport-neutral candidate using existing HudCore admission and approved 230×36 wave graphics. It emits upload-inactive, bind-inactive and owned-resource cleanup requests. There is deliberately no speculative external binding adapter. This is application engineering, not successful receiver deployment.

One operation is outstanding at a time. Tokens reject old acknowledgments; permission and freshness are checked again before binding and after binding acknowledgment. Fresh input cannot revive an old pending image. Unknown factory ownership, warnings, lost connection, stale input or clock rollback clear ownership. Uncertain cleanup quarantines until independently verified cleanup. Identical pixels suppress redundant uploads. Two retained image vectors bound application image state; command copies are additional transient allocations.

Address/undefined-behavior sanitizer tests pass 9,900 frame cycles and 99 factory-clear cycles over 1,000,000 simulated milliseconds, plus stale ACK, timeout, unknown ownership, rollback, absent-binding and telemetry validation cases. This does not establish receiver warning-onset priority: the future adapter must supply timely factory events and verified cleanup.

The unchanged production resident/worker passed **100 radio/navigation handoff-return cycles**, **600 seconds** of pressure loss/recovery (597 checks, zero pressure-induced worker restarts), and uncertain-cleanup quarantine. Nineteen upgrade tests and the production asynchronous-journal lifetime test pass. These are host/loopback tests, not a new car acceptance or paired graphics run.

Reproduce candidate tests:

```sh
sh experiments/v3/test-application.sh ../../outputs/new-v3-application-test
SUPRA_TEST_CYCLES=100 SUPRA_TEST_SOAK=600 sh environment/test-v2-resident-offline.sh /private/supra-profile.bin ../../outputs/new-v3-endurance
```

## 230×36 refresh measurements

The existing factory reader requests fresh RPM/sport/gear samples at 100 ms intervals; the worker requires advancing timestamps. Faster drawing alone cannot create additional real measurements. Private copies of worker/feed source were tested with a loopback receiver; all ten positive-pressure/pressure-timeout cases cleaned up without leaked resources.

| Worker cadence | Synthetic feed interval | Frames in bounded run, pressure / timeout | Median sample gap | p99 sample-to-worker completion, pressure / timeout |
|---|---|---|---|---|
| 100 ms | 100 ms | 41 / 39 | 100 ms | 12 / 42 ms |
| 50 ms | 100 ms | 42 / 41 | 100 ms | 2 / 2 ms |
| 33 ms | 100 ms | 42 / 41 | 100 ms | 2 / 2 ms |
| 50 ms | 20 ms | 78 / 78 | 60 ms | 21 / 21 ms |
| 33 ms | 20 ms | 111 / 109 | 40 ms | 21 / 20 ms |

Runs use a four-second bounded worker interval; startup/tail behavior means counts are not an exact frames-per-second measure. Results are short host scheduling samples, not a confidence interval or physical display latency. They support testing a 50 ms worker check with the unchanged feed before increasing factory polling load. The faster synthetic feed is a capacity experiment only; no production polling rate changed.

The original 3,900-frame host graphics benchmark measured rendering p50 9 µs/p99 22 µs, encoding p50 18 µs/p99 41 µs, mean encoded payload 6,504 bytes/max 7,112. It does not measure QNX CPU or receiver rendering latency. Reuse final graphics; rendering is not the observed host bottleneck.

Reproduce refresh cases (loopback ports must be free):

```sh
python3 experiments/v3/refresh_trial.py --out ../../outputs/new-refresh-test --profile /private/supra-profile.bin
```

## Gear and ethanol

Gear input is wired to the existing candidate source, but this manual car's numeric mapping has not been established. The isolated candidate requires an explicit verified mapping; unknown/noninteger/stale values remain unavailable. It does not invent gear from engine speed at rest.

The owner confirmed on 3 December that **no ethanol controller is installed; ethanol was speculative**. It is not an active display field or installation dependency. Future input validation exists but has no sensor reader and is disabled by default. No vehicle capture is needed for a nonexistent sensor.

## Evidence and remaining acceptance

Private output directories: `outputs/v3-firmware-pipeline-2026-12-03`, `outputs/v3-app-endurance-2026-12-03`, `outputs/v3-refresh-2026-12-03` under the project root. Raw corrupt extracted firmware is excluded from the evidence archive.

Remaining: validated BMW downloads and native comparisons; V4 routing result; actual external full-area binding; receiver-level warning-onset proof for that surface; manual gear mapping; and parked acceptance of any changed worker cadence. This work does not relabel full-area V3 as installed or ready for deployment.
