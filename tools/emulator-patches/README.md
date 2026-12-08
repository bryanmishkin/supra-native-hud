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

## Linux EGL host context

The display-separation experiments also use `linux-egl-context.patch`, first
retained in commit `429a8179f002ffc693be0e580a5f9996645a5207`. Apply it after
the destination-clear patch to the same pinned emulator revision. Its SHA256 is
`10f34e8bf26917d17b4bcc098a0c11baaae965f2a3490004599557cc7b30b128`.
It adds an opt-in Linux EGL context for the existing host renderer, selected with
`HMIEMU_HOST_EGL=1`; the recorded runs also use `LIBGL_ALWAYS_SOFTWARE=1`.
This changes the host graphics implementation, not guest application code or
the guest display-selection rules. Upstream licensing and notices still apply.

`test_linux_egl_parity.py` compares ten generated GPU operations against the
existing reference implementation. The retained run passed all ten before the
fresh paired receiver tests. See
[display-separation evidence](../../docs/DISPLAY-SEPARATION-2026-12-08.md)
for the receiver images, exact baseline checks and separate result scopes.
