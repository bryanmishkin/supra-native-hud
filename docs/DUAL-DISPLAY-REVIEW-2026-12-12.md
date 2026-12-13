# Dual-display engineering review — 12 December 2026

**A working independent cluster dashboard now renders alongside the existing HUD in the stock paired-receiver emulator. It is not yet approved for a permanent car installation.** One earlier boot failed native capture restart and retained old pixels. The physical QNX Screen-to-receiver video path also remains a separate validation boundary. The development kit contains actual ARM target binaries, native menus and exact rollback components; it is deliberately not accepted by the production installer.

Branch: `feature/dual-display-20261212`, based on `d629253413567299cd4ea94ad08f1aa5c4ff5d19`. Installed public2.2/internal2.4.6 and the prepared public2.3/internal2.4.7-horizontal package are unchanged. V4, separate factory-feed work, unpublished work and original inputs are preserved. No vehicle access occurred.

## Latest qualification result

The newer [next-car preparation report](DUAL-NEXT-CAR-2026-12-12.md) closes target guard execution and exact transaction preparation: native QNX clean/failure/hang cases, 94 interrupted transaction cases, five refusals and a self-contained offline controller pass. The receiver gate remains open: a later serial run fails native supervision, while two fresh controls fail before dashboard admission. A verified request-hold model correction does not solve initialization. The transaction limitation below is historical; the capture and physical routing limits remain current.

The actual supervisor integration passed five complete 23-state sequences. Helper diagnostics previously contaminated the worker result and caused quarantine; child stdout is now redirected to stderr, with the strict cleanup parser preserved. Corrected QNX build-runtime-05 and target audit06 pass. Longer paired operation still logs native SPI wait errors and watchdog reset requests. A 90-second run containing those requests is rejected, even if its final images restore. The clock/edge controls did not establish sustained qualification. Atomic edge handling passed a complete sequence but the next sustained phase failed native supervision. See [the current qualification report](DUAL-EMULATOR-QUALIFICATION-2026-12-12.md) for exact results, preserved failures and hashes. Review-kit-03 supersedes the compiled artifacts in the original review kit; neither is an installer.

## What runs

| Configuration | Demonstrated result |
| --- | --- |
| HUD + Mirror | Existing HUD and mirrored compact cluster strip; default when new settings are absent. |
| HUD + Independent | Existing HUD plus separately selected Performance, Vehicle Health or Custom cluster panel. The original mirrored strip remains above the panel. |
| HUD Off + Independent | Custom cluster dashboard with the complete HUD equal to its factory baseline. |
| HUD Off + Mirror | Existing native-only/off behavior. |
| HUD On + cluster Factory Only | Unavailable. The qualified road-image consumer also mirrors its strip to the cluster. No coding change or firmware patch is substituted. |

The cluster source is460×237, with measured changed-pixel bounds414×219 at `[829,125,1243,344)` in the1280×480 receiver image. The factory compositor applies a left-edge fade; this is not an unrestricted full-screen canvas. The HUD bitmap remains230×36. Factory speed, tachometer, time/temperature and the retained refuel warning remain unchanged outside the measured custom regions in the tested scenario. This does not establish every warning or driver-assistance layout.

Four-field panels:
- Performance: boost PSI, factory sport-display HP, torque, oil temperature.
- Vehicle Health: oil, coolant, system voltage, atmospheric pressure.
- Custom: independently choose four fields from the existing ten-metric registry.

Unavailable/stale readings remain unavailable. No invented live telemetry, new sensor, history graph, session peak or navigation tile is included. All receiver demonstrations use explicitly simulated telemetry.

## Native menus and preservation

The existing four-entry My Vehicle → Performance HUD root is preserved. View settings → Cluster display contains Mirror/Independent, layout selection and four Custom field selectors. Unsupported Factory Only is an explanatory unavailable label, not a working switch. Existing HUD view and control meanings remain unchanged.

Actual HmiMain3D knob actions selected Independent/Custom and saved upper-left Road speed. An owned emulated HMI restart retained the exact canonical preference bytes across19 observations. Dashboard Off survived the restart, then was reenabled through the native menu; the seven other settings/absences remained unchanged. Host callback tests cover all40 field choices, focus/ownership, malformed files and write failures. Native-menu execution is distinct from host Screen/receiver integration.

The new `cluster-display` file has strict `SUPRA-CLUSTER-1` validation and atomic0600 persistence. Missing means Mirror; invalid content does not authorize drawing. Existing settings and permanent enable are never migrated or rewritten by this kit.

## Architecture and measured behavior

A separate owned process renders the cluster, posts its own secondary Screen window and maintains the B009 subscription. The existing worker publishes bounded nonblocking snapshots containing original sample timestamps; it owns the matching B006 panel descriptor and cleanup. No second diagnostic owner is created. Selected cluster and HUD metric demand share the existing serialized diagnostic session.

The producer now uses the retained qualified numeric window ID268444457, surface9001. It creates only its own context/window, verifies the empty secondary output, and never adopts a factory window. Native QNX Screen execution with this ID posted30 frames and released its context. The configured QNX emulator uses a disposable software compositor plus retained secondary-display entries; this is not real vehicle scanout.

The paired receiver uses the stock graphics application with the existing disclosed emulator/peripheral accommodations. In the integrated experiment, host Screen boundary code captures exactly what the producer posts and forwards those bytes to the emulator's video input. **That adapter is a test boundary, not the vehicle's physical video transport.** No debugger calls or receiver application patch drive the frames.

| Measurement | Observed result and scope |
| --- | --- |
| Sustained integrated run |90seconds,822 cluster posts and845 HUD uploads, layout changes during the run, exact two-display restoration afterward. |
| Cluster host post-forward spacing | Median108.897ms, p95116.381ms, maximum191.367ms. Nominal10Hz; not per-frame displayed or optical timing. |
| Host worker+producer resources | Peak7344KiB RSS,7248KiB at10s,7344KiB at end; peak7.6% sampled CPU. No claim of unlimited leak freedom or target CPU/memory cost. |
| Baseline shift crossings |19 active-window edges, median12ms/max18ms from simulated threshold crossing to receiver selection ACK. |
| Dual-display shift crossings |19 edges, median14ms/max24ms. |
| Delayed cluster post control |250ms injected Screen-call delay;19 edges, median12ms/max21ms. Cluster calls reached261ms without equivalent HUD delay. |
| Factory handoff | Existing worker `YIELD1` → `CLEAN` in32.729ms; both complete displays restored. This is the actual worker handoff, with the factory caller represented by a local socket fixture. |
| Post failure | Forced failure after10 Screen posts; terminal child evidence, reaped exit, owned withdrawal and exact full-display cleanup. |
| Stalled producer |650ms Screen delay caused stale mailbox rejection (`channel-contract`); stopped and restored both complete displays. No arbitrary timestamp refresh. |
| Publication queue | Real process-boundary control dropped990 snapshots without blocking; maximum measured publish1ms. Missing child, no ACK, unclean reply and descriptor inheritance controls passed. |
| Service transport |19 real loopback TCP/UDP controls, including fragmented/coalesced input, valid periodic Offers, lease expiry and source validation. |

Timing uses a timestamped100ms simulated source and original worker logic; the baseline has only the same disclosed loopback-port fixture added. Source edges after the worker's rendering period are retained but excluded. All57 active-window crossings matched; no claim about ECU acquisition age, real MOST scheduling, photon latency or a universal50ms ceiling.

Extra metrics add selected optional reads. The matched20s dual Performance control added3 support requests and34 oil reads; the baseline requested none. The same single owner and per-cycle optional limit remain. This does not isolate the existing shared native DSI sender: that separate engineering investigation is not merged, and target telemetry contention remains unqualified.

## Failure retained and installation gates

Run05 received new Health/Custom posted pixels but repeatedly displayed the previous Performance panel. The original receiver log from boot04 contains9 capture starts,9 stops and6 `gh_VC_StartCapture() failed` messages. The physical/logical address and PiP status were published before the logged failure, so a positive selection/service response was insufficient evidence of new visible content. This is a concrete receiver capture failure, not a reason to count ACKs as rendering success.

A different picture-number seed did not fix the failure. Fresh boot05 and boot06 showed correct panel titles and updates with no capture-start failures. Deliberately replaying the earlier failing SD producer then restarting the corrected producer also rendered Health and Custom correctly. Thus a single SD failure is not an established cause. Factory pixels and exact final cleanup passed even in the stale-panel run. The trigger and a reliable non-reboot recovery are still unqualified.

**Subsequent diagnosis:** the shutdown race is now reproduced and traced. Native activity clearing returns74 (`ActivityIsNotSuspended`), but stop ignores it; the callback rearms while stopping, leaving a waiting activity after stop returns0. The following start returns59 (`WaitingForSend`) and Custom retains Health pixels. The failed-start latch and stopped-port cleanup guard prevent ordinary retries from clearing it. This closes the reproduced failure mechanism, not physical firmware attribution or a qualified recovery. See [the causal trace and controlled tests](DUAL-CAPTURE-RACE-2026-12-12.md). The original boot04 did not record its native error returns.

Do not silently waive these gates:
1. Qualify capture restart/recovery, including failure after earlier success; retain the original native error and compare source generation with visible pixels. Do not fix this by patching the receiver or forcing a native success flag.
2. Establish the complete native secondary Screen output → stock receiver transport on the actual compatible configuration. Native Screen posts and receiver video-input rendering are separate proofs today. The Mac emulator has no demonstrated complete HU video-output bridge for this application.
3. Actual supervisor mode-change/restart integration passes in healthy paired runs. The combined worker/supervisor/menu/third-helper transaction now passes 94 interrupted host-filesystem cases with exact rollback and five refusal cases. Target execution, clean physical ownership and the normal-boot admission arrangement still require qualification.
4. Fresh stationary target checks, then warning/navigation/driver-assistance priority and one normal restart, require separate vehicle authorization. No road test or permanent installation is currently selected.

The first useful physical experiment, **after gates1/3 and separate authorization**, is a bounded temporary native panel test using the included qualification program and existing owned Guidance lifecycle. Save logs/settings/activation and exact component hashes first. Confirm OTHER2 is the retained800×480 empty output and the nonfactory surface is unowned. Require lease tuple selection1/460×237, native post evidence, distinct visible panels, clean withdrawal, original Screen state and normal HUD restoration. Stop on any mismatch. A failed/missing image does not justify changing coding, factory windows or firmware. The package does not execute this procedure.

## Kit and rollback

`review-kit/` contains QNX ARM32 little-endian EABI5 worker, supervisor, cluster helper and production menu; bounded native qualification binaries; source/component hashes; compatibility/retention notes; and exact component rollback for both installed public2.2 and prepared public2.3-candidate. The target executables use `/usr/lib/ldqnx.so.2`. GCC4.4.2/QNX6.5 isolated SDK builds completed, and all strong import names plus transitive library names resolve against retained libraries. Symbol-version compatibility and physical target execution are not claimed.

No SDK, licensed runtime libraries, receiver firmware, profile bytes or credentials are included. Unchanged profile/startup/handoff identities refer to the existing private recovery inputs. The exact previous menu is restored before the corresponding worker/supervisor; preserve permanent enable and all existing settings/absences. Rollback to2.2 retains the existing policy for an unsupported style9 selection. Remove the new helper only after confirmed stopped ownership and exact identity. These are transaction requirements, not a claim that installation has been tested.

`installation_ready=false`. There is no automatic installer in this review kit and it is not a public release. Existing production packages and installation selection remain unchanged. This is the supported stopping point: substantial working emulator functionality and target-compiled artifacts, with explicit capture/transport/transaction gates still open.

## Evidence locations

Private evidence root: `outputs/dual-display-20261212` under the November16 project. Key files: `regression-integrated-audit-final.json`, `regression-shift-timing-02.json`, `regression-native-capture-starts-final.json`, `regression-target-audit-04.json`, `worker-receiver-continuous-01`, `worker-receiver-sd-recovery-02`, `worker-receiver-source-stall`, `screen-native-06`, `menu-native-01` and `presentation/`.

The dedicated [private Drive folder](https://drive.google.com/drive/folders/1a6_yH15qVYUYhx8ZIErXSXSj3Su-hQ1S) holds versioned, downloaded-and-hash-verified milestones. The final artifact index links archive members to their verified Drive archives. See the chronological [development ledger](DUAL-DISPLAY-2026-12-12.md) for successful and failed experiments.

## Actual emulator images

![Independent Vehicle Health panel in the stock receiver](images/dual-display-20261212/health-cluster.png)

![Separate existing performance HUD](images/dual-display-20261212/performance-hud.png)

![Independent Custom panel](images/dual-display-20261212/custom-cluster.png)

![Native My Vehicle controls after emulated HMI restart](images/dual-display-20261212/native-menu-after-restart.png)

These are actual emulator screenshots with simulated values. The native HMI emulator has its retained lower-screen graphics artifact; the image has not been retouched to hide it.
