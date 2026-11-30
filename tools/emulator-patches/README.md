# Emulator-only patches

`vivante-destination-clear.patch` applies to HMIEmu commit
`4323d0bd9c0cc57b5239618a5ed2f24f325939c6` and includes regression tests.
It repairs destination multi-pipe resolve clears; it does not change any receiver
firmware, resource binding, or HMI layout.

The patch contains context from [HMIEmu](https://github.com/st1ng/HMIEmu),
licensed under PolyForm Noncommercial 1.0.0. Its original LICENSE and NOTICE
apply; this patch does not relicense the upstream source. Register semantics
were checked against etnaviv's `rnndb/state_3d.xml`; no etnaviv code is included.

Apply from the matching emulator checkout with `git apply /path/to/patch`,
then run `python3 -m pytest tests`. Test fixtures are generated, not OEM data.
