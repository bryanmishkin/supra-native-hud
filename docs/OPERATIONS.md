# Operation, logs and recovery

Public **2.2.0 / internal 2.4.6-rpm-display** is installed on the reference car, including the retained handoff repair and the latest qualified recovery changes. [Current status](../APP-STATUS.md). No connected laptop is needed during ordinary operation.

## Everyday controls

Use **My Vehicle → Performance HUD**. Dashboard Off hides the performance row; it does not disable factory speed/navigation. Shift-light enable is independent. The rotary RPM slider saves every turn; view and color selections save immediately. View settings are scoped: minimal brightness is shared only by the last four views. Speed alert is an opt-in MPH threshold/color pulse, separate from the RPM shift cue. See [screenshots and controls](SCREENSHOTS-2.2.md).

Factory navigation and the radio selector take priority. Return requires acknowledged release, not merely a silent connection. The startup gate has a minimum settling interval and requires known factory state; elapsed time alone is not readiness.

## Interpret a missing value or row

| Observation | Interpretation and next evidence |
| --- | --- |
| Shift cue selected and nothing visible | Expected below the shift threshold or with shift light disabled. Select a tach view for a visible check; preserve the chosen preference afterward. |
| Boost dashes or unavailable gear, tach still updating | Diagnostic data may be stale/invalid/unavailable. Do not infer the selected gear from an old automatic-style signal. Preserve pressure/gear timestamps and errors. |
| Performance row disappears during navigation/radio | Expected factory handoff; verify it returns after acknowledged release. |
| Performance row absent without factory activity | Check dashboard preference, activation, supervisor/worker state, faults and factory lease status. A running process alone is not proof of visible output. |
| No HUD after an upgrade restart | Verify permanent `enabled` versus consumed trial state, inhibition and exact installed bytes. Do not reinstall blindly. |
| `disabled`, quarantine or uncertain cleanup | Preserve the first fault and exit evidence. Do not delete a marker to force startup. |
| Factory speed also disappears | A different symptom from performance-row withdrawal; record both displays and preserve evidence before recovery. |

Pressure pairs keep their original timestamps and expire; retries cannot make old data fresh. Brief diagnostic errors should not be represented as a guaranteed fixed physical fault. The reference parked ENET unplug test did not reproduce loss; it does not prove all cable/network transitions harmless.

## Collect before resetting

At an authorized connection, use a new evidence directory and an exact current private manifest. For the repaired reference car, `tools/collect_hud_stability_logs.py` is the dedicated logs-first collector; it is offline by default and uses an existing verified SSH session only when explicitly executed. It includes all known trip slots and the repaired coverage files. [Next log session](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/NEXT-LOG-SESSION.md). The older `tools/capture_cold_start.py` is a read-only baseline collector despite its historical name. Do not use an obsolete kit to declare current identities valid, and do not require a healthy worker merely to preserve fault evidence.

Retain original files, not only filtered summaries:

- Activation/fault records, gate state, supervisor/worker identity and mapped-hook evidence.
- RPM/heartbeat progression, preferences, factory lease commits and cleanup/exit results.
- Current and rotated worker/diagnostic journals, startup capture and hook logs when present.
- All retained trip metadata/segments, including empty/partial files and loss counters.
- Exact installed/menu/configuration identities, mounts/free space, collection times and owner's observations.

Keep raw outputs and a hash manifest privately, then verify the backup. `tools/summarize_trip_logs.py` analyzes copies without repairing original evidence. [Tagged collector/source](https://github.com/bryanmishkin/supra-native-hud/tree/v2.0.0/tools).

## Retention is bounded

The persistent trip journal retains **16 supervisor sessions**, each with two 256 KiB segments, plus metadata. It requires an 8 MiB free-space reserve and margin. A factory handoff stays in the same session; multiple wakes can consume sessions without driving. This is not a promise of 16 complete drives.

RAM journals rotate and reset at boot. Buffered events can be lost on abrupt power loss; storage/locking failures and eviction are reported. Fault slots can survive while the detailed trip data has already rotated away. Saturday's four drives did not all survive as complete logs. [Retention implementation and limits](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.0/docs/V2-2-UPGRADE-2026-12-07.md).

## Recovery

The current pair can recover a narrow late display-read case: a fully sent, owned query receives its exact valid reply within the additional 250 ms drain window, then cleanup succeeds and a new worker starts. It cannot claim clean ownership after a lost/malformed reply or ambiguous write. These cases retain inhibition and richer fault evidence. Fresh-cache acceptance and bounded telemetry recovery preserve original timestamps and pending-request ownership; stale values are not made current by retries.


Use the exact matched [upgrade/rollback procedure](UPGRADE-2.2.md), not a broad process kill or filesystem cleanup. Combined rollback restores the menu before the worker/resident pair and preserves activation, preferences and evidence. A known normal owner-operated iDrive restart is a separate recovery action; it loses RAM evidence, so collect first where possible.

Do not assume that stopping the worker removed its graphics. Record cleanup acknowledgement and both displays separately. Full fresh-install removal is documented by the [foundational installer](../PERSISTENT-INSTALL.md), whose historical acceptance sequence is not the routine current upgrade flow.
