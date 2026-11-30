# Collaborator setup: firmware review, local build, and vehicle validation

Status: prepared 30 November 2026. This guide supports independent offline review. It does not authorize installation, experimental execution in the vehicle, or driving.

## What each collaborator needs

1. **Public source:** clone `https://github.com/bryanmishkin/supra-native-hud`, branch `v2-ux`. The consolidated V2 audit-only worker is retained separately in `candidate/v2-consolidated-2026-11-25/worker`; do not replace the older `src/` tree or mix its outputs into the installed V1 baseline.
2. **Private firmware and capture access:** obtain the approved revision-008 PSdZData/SWFL files, captured target runtime libraries, the captured QNX loader, and any specific replay archives from the owner through access-controlled storage. The public repository intentionally excludes OEM firmware, vehicle captures, profiles, generated target binaries, and SDK/license material. Do not put these files in a public fork, issue, release, CI artifact, or container image.
3. **QNX toolchain:** use a separately licensed, ARM-capable QNX SDP 6.5 installation. The owner's local Docker image and license configuration are not project dependencies and are not distributable. Follow [the environment guide](../environment/README.md).
4. **Vehicle access:** physical tests require the owner/operator, a separately reviewed test admission, and the current parked-car worksheet. The current V2 candidates are audit-only and must not be executed in the car.

## Firmware identity gate

The car reported receiver SWFL 00005FFB, 00005FFC, 00005FFD, and 00005FFE at 008.000.000. The older 004.000.003 image is useful for comparative research but cannot stand in for revision 008 when making target-specific claims.

The full Toyota S18T PSdZData 4.51.24 archive is retained privately by the owner. A separately extracted `swfl_00005ffb.008_000_000.decompressed.bin` is present in the owner's ChatGPT Library. As of this guide's date, this pass has not independently re-listed and hashed all four decompressed 008 members from the full archive. Before analysis, record for every member: exact archive path, byte count, SHA-256, SWFL identifier/version, extraction tool/version, and source archive hash. Fail closed on a missing or mismatched revision. Keep that manifest in the access-controlled handoff; publish only a sanitized statement of which exact hashes were used when redistribution is not authorized.

Subsequent work recovered all four exact-008 SWFL binaries/XML and ran hash-pinned native tests; see [the current performance-image proof](HUD-008-PERFORMANCE-IMAGE-PROOF-2026-11-30.md). The earlier standalone-only verification scope above is historical. No full-system emulation or external custom windshield binding is claimed.

## Reproduce offline work

From the repository root, first run the host regression suite:

```sh
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

For the consolidated V2 host replay, obtain the authorized November 25 archive corpus and follow the exact `candidate/v2-consolidated-2026-11-25/reproduce-host.sh` arguments. It runs host compilers and replay/emulation tools only; it does not open a vehicle connection. Preserve the output directory and record the Git commit and archive hashes with the result. Do not assume this host replay includes every project suite; read the report and inspect skips/failures.

For an ARM build, follow [the QNX build and audit instructions](../environment/README.md). Use a new output directory. Record the QNX compiler/version, command, source revision, binary SHA-256, ELF class/endian/ARM EABI, interpreter, direct dependencies, imported symbols, and exact runtime-library hashes. The prior two V2 candidates are ELF32 ARM EABI5 with 152 strong imports resolved against captured runtime libraries; this is a static compatibility result, not proof that the target loader executes them.

Firmware emulation and static analysis should pin the exact input SWFL hashes and name the processor/runtime assumptions. Distinguish decoded code, emulated code paths, synthetic fixtures, captured live messages, and owner-observed vehicle results. Acknowledgements, resolution metadata, factory TestBmp patterns, and cluster results do not prove arbitrary windshield pixel control.

The SWFL images are firmware inputs for static analysis and selected-function emulation; they are not a locally runnable HUD application. Current reproducible work covers host-side worker tests, packet replay, selected ARM-function emulation, QNX ARM cross-compilation, and static ABI/dependency audits. A full-system emulator for the NBTevo T24081I head unit has not been established. Do not claim the complete head-unit firmware runs locally unless that environment is separately demonstrated. The application still runs on the vehicle's head unit; no firmware flash is part of this workflow.

## Current evidence boundary

- The 30 November parked session verified receiver identity, the installed V1 hashes and healthy return after restart, ordinary read-only D031 and standard DME samples, and fixed factory A102 surface patterns.
- D031 returned `62 D0 31 FF 00`; `FF 00` has no validated gear meaning. Actual selected manual gear and recommended gear remain uncorrelated.
- The A102 patterns rendered on the windshield and were visually confirmed gone after cleanup. This does not prove uploaded custom-pixel binding, an independently owned full-width canvas, or warning-safe removal.
- The exact recovered QNX loader is ARM ELF32 EABI5. Actual QNX loader behavior and runtime compatibility for V2 remain unverified; no V2 candidate was run.
- V1 is the known-good installed baseline. Preserve it and its rollback evidence.

## Vehicle acceptance boundary

The next pass is read-only. Use [the parked worksheet](NEXT-CAR-PASS-WORKSHEET-2026-11-30.md); do not repeat the completed A102 patterns. Correlate actual selected gear separately from recommendation, capture only advertised read-only PIDs, document HUD settings and factory activity, and verify V1 again at closeout.

Any custom drawing needs a separate candidate-specific gate: revision-008 firmware/runtime audit; independently verified resource ownership; warning-safe acknowledged removal of an already-visible graphic; current vehicle identity and V1 rollback; and explicit authorization for that bounded parked test. No factory controller termination, firmware flashing/downgrading, warning suppression, or moving validation with an experimental overlay.

## Sharing and contribution path

Use GitHub for source, sanitized findings, reproducible scripts, and non-proprietary fixtures. Use a restricted Drive folder for firmware, runtime binaries, raw packet captures, accepted profiles, and private test packages, granting access only to named collaborators. Each collaborator uses their own licensed QNX toolchain. Return source changes as a branch/patch plus an evidence report containing exact inputs, hashes, commands, results, and limitations. The owner controls all vehicle tests and final acceptance.
