# Stock 008 cluster / HUD coexistence fixture

Offline only. Reuses the retained HMIEmu checkout and QEMU; no rebuild/download, car access, debugger, firmware patch or installer. Raw firmware, profile, wire records and captures stay outside Git.

Requirements: the existing analysis Python environment (Pillow and NumPy), pinned HMIEmu revision `4323d0bd9c0cc57b5239618a5ed2f24f325939c6`, retained host renderer fixes, the eight prepared inputs identified by `runtime-hashes.json`, the private `supra-profile.bin`, and generated 230 × 36 `perf-000.bgra` … `perf-084.bgra` inputs from the retained `v2-perf-demo`. `--workspace` is the private 16 November workspace containing the existing HMIEmu checkout and retained profile. The source worktree supplies the codecs.

Run paired emulators serially. In one terminal:

```sh
python boot.py --prepared /private/prepared/supra-mid \
  --hmiemu /private/work/hmiemu-reference --qemu /private/qemu-system-arm \
  --lab /private/new-lab --seconds 420
```

After 85 seconds of initialization, in another terminal:

```sh
python exercise.py --workspace /private/workspace --lab /private/new-lab \
  --output /private/new-trial --tach-inputs /private/tach-inputs --extended
python analyze.py /private/new-trial /private/tach-inputs
python verify.py /private/new-trial /private/tach-inputs
```

The exercise verifies that the selected endpoints belong to the specified local HMIEmu process. It uses only loopback graphics inputs and existing synthetic ignition/speed controls. It tests a shared description with road-bitmap and detailed-PiP references; independent image changes; known navigation states/distances; transparent video; reference detachment; withdrawal/restart; and, with `--extended`, producer interruption and 12 interleaved update pairs. Source labels and telemetry are synthetic. Captures are exported receiver output, not host layout mockups.

The exercise's `finally` path withdraws the graph, deletes only attempted resources, checks their absence, cancels the sink subscription and records final display captures. `verify.py` requires full-frame restoration, exact source matching in the HUD, independent updates and unchanged factory pixels outside the custom regions. A successful transaction is not sufficient to pass.

After verification, create the file `/private/new-lab/stop-request` to stop that runner and its owned emulator. Alternatively its bounded deadline stops it. `exit.json` records original-input verification. For a fresh boot comparison, add `--compare /private/first-trial` to `verify.py`; it compares common captures from both boots.

See `docs/CLUSTER-HUD-COEXISTENCE-2026-12-11.md` for the supported conclusion, active-reference detachment limits and application integration boundary. No deployment command is supplied.
