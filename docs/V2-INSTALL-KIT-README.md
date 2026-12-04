# Reference Supra V2 upgrade kit — 4 December 2026

Prepared offline, not installed. This kit upgrades the existing repaired V1 installation to continuous 230×36 V2. It is not a fresh installer, a universal Supra package or a full408×132 V3 release. No receiver firmware or startup configuration change is included. Private captured rollback files must remain outside Git.

V2 includes the wave tach, RPM, PSI and factory sport HP/TQ, one steady/flash shift light, factory radio/navigation priority and automatic return. The shift preference defaults to steady. Flash mode starts ON at each threshold entry; it does not wait for a global blink phase. The worker targets a 100 ms update interval, suppressing uploads when pixels are unchanged. This is not a measured end-to-end physical latency guarantee. Gear is deliberately unavailable until the manual-car mapping is verified; raw gear samples remain logged. The native iDrive settings page is not installed by this kit.

## Verify the package offline

Extract into a private directory. From that directory:

```sh
shasum -a 256 -c SHA256SUMS
python3 tools/v2_upgrade.py preflight
```

The second command prints the plan without connecting. The controller needs Python3 and SSH on the laptop, not on the head unit. `manifest.json` pins all15 retained current-V1 files, their installed paths and the two V2 replacement binaries. Every executed phase checks the package. The retained V1 bytes are not a fresh confirmation of the present installation.

## QNX installation support

The corrected kit includes the matching retained QNX 6.5 `sync` utility under `support/`, with its source hash and static dependency audit. The head unit has no executable `sync` command in its normal PATH. The controller copies this utility only into its own staging directory on the first required flush, verifies its SHA256 before every execution, and retains it for commit/recovery after restart. It does not replace a factory command. Read-only preflight does not upload or execute it. Explicit `--sync-tool` and `--sync-sha256` select an already staged verified copy when using an older kit.

A complete, byte-exact interrupted stage can resume with a flush; an incomplete or altered stage is refused. A running resident normally has no terminal `resident.status` file until its clean stop completes; absence before STOP is now handled explicitly, while CLEAN and final cleanup proof remain mandatory.

## Parked installation, when separately authorized

First confirm both displays normal, V1 visible/updating, and navigation/radio popups closed. Use the existing authenticated, host-verified SSH master. Set `KIT` to this extracted directory, `EVIDENCE` to a new private evidence directory, and `SOCKET` to that verified control socket. The runner refuses a wrong baseline or unknown fault; do not bypass those checks. No command below automatically restarts the car or head unit.

Run each phase separately and inspect its result:

```sh
python3 tools/v2_upgrade.py preflight --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py stage --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py freeze --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

Preflight reads hashes, activation state, supervisor state, fresh RPM and heartbeat progression without target writes. Stage repeats that check before writing verified old/new pairs. Freeze requires cooperative CLEAN and terminal cleanup proof, then inhibits startup. Confirm V1 has disappeared and both displays are normal before continuing.

```sh
python3 tools/v2_upgrade.py switch --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py arm --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

Only the resident and worker in `/var/opt/supra-hud/v1` are replaced. The controller retains and syncs original activation tokens first. Arm permits one boot. Perform the usual normal iDrive restart and re-establish the verified SSH master. Confirm V2 appears and updates normally. Test radio selection and navigation guidance separately: V2 must yield, factory controls must work, and V2 must return automatically after each closes.

After both factory returns:

```sh
python3 tools/v2_upgrade.py observe --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

Leave that resumed V2 running for at least five uninterrupted minutes. A worker restart invalidates this interval. Collect evidence; only after observed startup, radio/navigation return and normal displays pass, commit:

```sh
python3 tools/v2_upgrade.py collect --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py commit --execute --visual-acceptance-complete --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

Commit checks the recorded trial, both factory lane transitions, worker identity, five-minute interval and fresh advancing RPM/heartbeat again. It enables subsequent boots and leaves V2 running. Perform another normal restart; then:

```sh
python3 tools/v2_upgrade.py verify-v2 --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

This last phase is read-only and proves current machine health, not that a restart occurred or that pixels look correct. Record those observations separately. Repeated cold starts, cable-free pressure availability and extended driving remain subsequent acceptance evidence, not outcomes of the offline tests. Do not rev the parked car to test the shift threshold; high-RPM/flash behavior has an offline fixture.

## Exact repaired-V1 rollback

If the running trial is healthy enough to acknowledge cleanup, freeze first and confirm V2 is gone:

```sh
python3 tools/v2_upgrade.py freeze --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
python3 tools/v2_upgrade.py rollback --execute --kit "$KIT" --output "$EVIDENCE" --ssh-socket "$SOCKET"
```

If a switch already failed while inhibited, inspect the evidence and use rollback without a second freeze. Rollback restores the exact repaired V1 pair and saved enable token. It removes only this transaction's inhibition marker; unknown files and fault markers are preserved. Unknown bytes, uncertain cleanup or missing activation backups require inspection, not forced overwrite. Restart normally, confirm V1 visible/updating and both displays normal, then run read-only `verify-v1` with the same arguments. Machine health alone is not visual restoration.

The saved staging directory and logs persist for recovery; a consumed trial token does not remove them. This upgrade does not replace startup wrappers, pre-send hook, profile, factory configuration or receiver firmware. Rollback does not erase test evidence or an optional `shift-mode` preference. The maintenance `preference` phase accepts `--shift-mode steady` or `--shift-mode flash`; it is not an iDrive menu.

## Manual-car gear validation

Record native raw Vehicle05/00 property228 and timestamps while independently marking the actual selected gear. Start parked, with the clutch depressed: neutral, reverse and each forward gear, returning to neutral and repeating in a different order. Do not force a gear that will not engage at rest. Keep the display unavailable throughout this observation.

Accept a mapping only if fresh raw values reproducibly distinguish the independently known states, including return to neutral, and reject stale/missing data. Retained parked recordings reported raw0; unchanged0 at rest is inconclusive. If movement is required, a separately arranged logged drive must provide independent gear labels without driver laptop interaction. RPM/speed agreement can corroborate a gear but must not be used as the sole truth source for a claimed native mapping. Only after that evidence would a mapped build be prepared and separately verified. This kit has no switch that enables an assumed map.
