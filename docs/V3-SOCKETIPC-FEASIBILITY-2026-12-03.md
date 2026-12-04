**Latest follow-up:** [independent early-capture implementation and native startup qualification](V3-EARLY-CAPTURE-2026-12-03.md). The replacement-wrapper proposal below is superseded by a separate-service draft retaining MOST names; the draft remains unapplied and not vehicle-qualified.

# SocketIPC recorder and capture-start feasibility

**Build follow-up:** the owner subsequently updated/reopened Docker. The [separate QNX recorder now builds and passes static ABI/import checks](V3-SOCKETIPC-QNX-BUILD-2026-12-03.md). The historical build blocker below is resolved; startup ordering and runtime execution remain unqualified.

**Decision: the complete-startup recording is not ready under the unchanged-setup constraints.** Two independent prerequisites remain: a usable local licensed SDK execution environment, and an established way to open the separate veom0 recorder before MOST connects. The retained startup configuration supplies no such ordering. Native retry code exists, but no observed natural reconnect trigger/window was recovered. A late temporary capture can measure traffic activity; it cannot currently supply reliably aligned startup registry evidence.

Started from clean `v2-ux` checkpoint `30ebd3413a38fc4059a73ab81df213f1b6f8fde0`, including engineering `2efbf8019d58ea29b81ab5aed557264241ca5dba` and provenance correction `a46d4a98abb8c94e977757b95cdbb1c5d298dac8`. No newer local changes were present. Separate V4 work, installed V1/V2, original firmware and the vehicle were untouched. This report supersedes the conditional capture procedure in [the previous RX report](V3-MOST-RX-2026-12-03.md#6-one-prepared-passive-observation-procedure--not-executed); that procedure is **not an executable next vehicle session**.

## 1. Target build: blocked before compilation

Inspected `environment/run-local-sdk-build.sh`, `environment/run-build.sh`, `build-observer.sh`, the separate `build_recorder.sh`, retained SDK inventory/install logs and existing licensed image record. The prior successful passive-recorder command uses QNX 6.5 `qcc -V4.4.2,gcc_ntoarmv7le`, `-Wall -Wextra -Werror -O2`, and `-lpcap -lsocket`. The separate recorder adds `-std=gnu99` and builds only itself into a new directory. The general build script was **not run**, because it rebuilds other application components.

The specific local failure is below; it is not a compiler rejection:

| Check | Measured result |
| --- | --- |
| Selected Docker context | `desktop-linux` |
| Docker CLI version | 29.3.1; CLI executes |
| `docker version` / `docker ps` | Each timed out at 7 seconds |
| Public Docker Unix-socket `/_ping` | Responded `Docker Desktop is unable to start` |
| Raw engine Unix-socket `/_ping` | 3-second timeout, zero bytes |
| Last retained virtualization log event | `2026-12-03T01:28:14.774594000Z`: console log write failed with `no space left on device` |
| Current free host storage | 252,815,417,344 bytes at the diagnostic sample |
| Existing alternative SDK/VM checks | No QNX SDK in inspected standard locations or retained extracted installer directory; no alternate container/QEMU tools on PATH; VMware inventory command could not start; VirtualBox lists four unrelated Whonix VMs, not a licensed SDK installation |

The logged space failure precedes the current engine failure; it does **not** prove the complete cause, nor that space is still exhausted. SDK installer/ISO/7z inputs remain local. The historical image record is `supra-qnx650-build:local`, ID `sha256:52937f3b16f779f85eb89365663979906cb0c8cbe2958c391c35455feb2ab5fb`; current image availability could not be revalidated through the failed engine. Starting a new isolated build container also requires that engine. No Docker restart/reset/prune, volume removal, other-workload termination, alternate VM startup or SDK installation was performed.

**No new QNX target binary was produced and the compiler did not run.** Therefore there is no new target ELF architecture/ABI/interpreter, `DT_NEEDED`, or import-symbol audit to report. Intended ARMv7 little-endian compiler selection is configuration, not a measured binary result. Restoring SDK execution without interrupting V4 is the specific local prerequisite. If Docker recovery would affect V4, it needs explicit coordination; it is not an implicit repair in this turn.

The recorder was independently rebuilt on the host using Apple clang 21.0.0, target `arm64-apple-darwin25.6.0`; output is a 35,288-byte Mach-O arm64 executable, **not a head-unit binary**:

- C source SHA-256: `05388287cfb08549b546a58c702fc69fd5ace7f6d28fba9bf6b424332ef9fac0`.
- Host binary SHA-256: `d890e669153b7782d04212529323ec5a40b2278b0dedf07c4a11cd19234176f9`.
- Private output: `outputs/v3-socketipc-feasibility-2026-12-03/host-build/`.

The eventual target audit must use the actual new binary and retained target libraries; the prior successful recorder is not a substitute. Runtime requirements remain BPF access, Ethernet capture support on veom0, clock/file APIs and confirmed writable capacity for both PCAP and sidecar. Captured RAM5 configuration is only 28,672 KiB and `noexec`; a 64 MiB PCAP budget plus sidecar cannot be assumed to fit there. No output filesystem or runtime execution has been qualified this turn.

## 2. Actual startup ordering and conditional reconnect

The read-only `capture_feasibility.py` audit parses both retained OMAP configuration variants: factory-before-V1 and captured installed-V1, each with 124 processes. Eleven retained November configuration files reduce to these two hashes:

- Before V1: `8d99223442a822973547ba0522e2e58ecdc908a5aaf86cb5f6ff868cf7b14772`.
- Captured V1 configuration: `813ee236ccf33eea80842ac9da0783c95fba895acd9f8f40048a0db53904a65c`.

| Concrete launch edge | Evidence and implication |
| --- | --- |
| MOST process variants 105/106/107 | `/opt/sys/bin/most --devmode=client … --SIPCProtocol=tcp`; require interface52 servicebroker and36 socket. No capture-ready dependency. |
| Optional timed interface20 on106/107 | `/proc/mount/dev/ipc/ipc25`, availability timeout2500; not an independent recorder. Variant105 has no timed dependency. |
| veom0 creation | Driver-mount variants76/77 require socket36 and PCI29, provide network interface59 `veom0`. MOST has no recorder ordering tied to59. |
| V1 HMI gate17 | Requires screen63, layermanager62, socket36 and ziploader6. Its list position before MOST is not an execution-order guarantee. |
| Existing V1 resident | `persistent_boot_gate.c:67` passes literal `vlan73`. `supra_resident.cpp` uses the same capture for `startup.pcap` and `FactoryStream` monitoring. Changing its interface would change factory monitoring; it is not an independent recorder switch. |
| Navigation `Appstarter.ini` | Starts NavigationPositioning/Basic/Fully. No MOST or independent packet-recorder launch. Navigation lifecycle is not evidence of SocketIPC restart. |
| Factory trace recorders9/10 | gnlogger/trace-recorder services on port851; no recovered raw SocketIPC payload record/boundary witness. Their presence does not establish a packet capture or byte offset. |

The static audit pins the original captured `most` executable to SHA-256 `b114af0fed2a02a89245c133b79f68e0df0120084b5b67ab1fb4abba444af511`, resolving 37 imported calls through actual ARM PLT instructions and ELF relocations. No target instructions were executed in this turn:

- TCP `connect` at `0x186190`; failure closes the descriptor at `0x1861c4`.
- Successful connection calls RX `0x185ed0` from `0x1861d4`. TCP `recv` is at `0x185f1c`; EOF or error exits via `0x185fb8`.
- After RX returns, `close` at `0x1861dc`, then **`HBOperatingSystem::sleepMs(1000)`** at `0x1861f0`, followed by the retry loop at `0x186014`.
- The exact connection/close messages occur in this native loop. A targeted search of retained original session text/log/stdout/JSON sources recovered no corresponding original retry/close log witness. The original socket snapshots show the established .254:65521→.253:5555 tuple; they do not show a reconnect lifecycle.

This establishes what the client does **if** transport ends. It establishes neither a natural event that ends this connection while a temporary recorder survives, nor a bounded time at which that happens. Ignition, navigation activation and other services' reconnect behavior are not substitutes. No independent early launcher or usable natural-reconnect window is established in the audited evidence.

## 3. Startup versus ongoing observation

| Observation | Supported conclusion | Unsupported conclusion |
| --- | --- | --- |
| Recorder demonstrably active before both SYN directions, complete bytes and loss accounting through initial registry/lifecycle window | Original framing and observed registry snapshots/changes in that finite window | Universal provider absence, or graphics acceptance from registration alone |
| Late capture without a SYN or independent boundary witness | Target traffic, direction, byte counts and timing; retained raw packets | Message alignment, complete startup registry, or absence of81/82 |
| Late capture followed by an actually observed new SYN | The new generation may be decoded if contiguous and loss-free; the old generation remains unaligned | Retroactive alignment or completeness of the previous connection |
| Independently proven record boundary during an established connection | Potential decoding from that precise offset | Complete startup coverage; no such witness was recovered here |

TCP packet boundaries, PSH, plausible lengths and plausible A01 headers remain rejected as boundary proof. The raw decoder still requires an explicit externally justified boundary. No heuristic resynchronization was added.

One real decoder issue was corrected: the first SYN after an already captured midstream portion now creates a **separate generation**. Previously those packets could be grouped together, contaminating the new stream's completeness check. The change does not fabricate a SYN or recover missing bytes.

The freshly compiled host recorder passes **13 offline test groups**. Added checks cover plausible A01 plus PSH without SYN, strict separation when a new connection is observed later, byte-exact PCAP roundtrip,0600 outputs, unchanged files after overwrite refusal, exact peer/port filtering, original-length truncation reporting and the C recorder's actual65,536-packet stop with one explicitly counted budget drop. Existing framing, provenance, field distinctions, malformed/truncated input and loss-counter checks still pass. Tests open only fixture files. An initial expanded-test run exposed an overflow in the synthetic IP-ID generator; the generator now wraps that16-bit field correctly. Failed and passing logs are both retained.

Offline reproduction, using new private output directories:

```sh
sh tools/v3_most_20261203/build_recorder.sh host /new/private/host-build
SOCKETIPC_RECORDER=/new/private/host-build/passive_socketipc-host ../analysis-venv/bin/python -m unittest discover -s tools/v3_most_20261203 -p test_socketipc.py -v
../analysis-venv/bin/python tools/v3_most_20261203/capture_feasibility.py --out /new/private/startup-audit
```

## 4. Smallest reviewed setup-change proposal — not applied or executable yet

There is **no qualified capture-launch command to hand to the user now**. A later-starting RAM recorder would repeat the missing-origin problem. The following is a concrete design for separate review, not authorization or a completed startup installation:

1. Build and audit a separate recorder and a one-shot launch wrapper. Use a separate directory such as `/var/opt/supra-socketipc-observation/`; do not change any V1/V2 binary, configuration, resident or navigation/HMI gate.
2. For one normal future head-unit boot, change only the MOST process `Name` entries105/106/107 in `/opt/sys/etc/starter.cfg` to that wrapper. Preserve arguments, environment, partition, priority and the existing V1 entry. The wrapper waits at most2seconds for veom0 and a child-recorder readiness acknowledgment **after** BPF/filter/output initialization, then performs same-PID `exec` of the original `/opt/sys/bin/most`. It never restarts an already running service. On any missing prerequisite or timeout, start MOST normally and mark capture inconclusive.
3. An exclusive one-shot arm token prevents repeated capture; consume it before launching the child. Enforce one recorder,240seconds maximum, a reviewed smaller PCAP budget and a checked total filesystem budget including sidecar. The current recorder lacks this wrapper/readiness handshake and configurable smaller budget: those are explicit implementation/validation prerequisites, not assumed capabilities.
4. The wrapper/binaries, token and startup-path substitution persist until removed. The token becoming inactive does **not** undo the substitution. Recovery requires an exact pre-experiment startup-file backup/hash, atomic restoration and hash verification of that **V1-preserving** file, then verified evidence retrieval before deleting only the experiment directory. Never restore the pre-V1 factory file as this rollback. Confirm normal MOST and V1/V2 behavior after a separately authorized normal boot.

This proposal changes startup behavior and requires separate review and offline failure-path validation before any application. Its success condition is observable capture readiness preceding MOST execution; it is not based on presumed navigation or ignition reconnects. A source-backed existing early-launch hook or independently observed natural reconnect could remove the need for that startup change, but neither is currently established. No wrapper, startup patch, deployment command or vehicle action was produced/applied this turn.

## 5. HUD decision and evidence retention

The existing original-recording audit remains107 valid PCAP hashes,424,351 packets and zero .253 packets. No new original SocketIPC payload, drawing81/82 registration, compatible stock adapter, receiver acceptance or visible408×132 output was recovered. Synthetic A01 controls and re-encoded historical registry data remain test inputs only. Native RX publication and separately scheduled model dispatch remain distinct; the dispatcher and Jacinto readiness fixtures were not reopened.

Exact stock source/configuration establishing an adapter is still a legitimate offline alternative to live registration. It would need a concrete constructor/dispatch/configuration binding and actual receiver consumer contract. This turn's retained startup/connection code supplies transport setup, not such an adapter; no new source-backed receiver experiment was identified. A new sender fixture would not change that decision.

Claims remain separate: **host compilation/tests passed; target compilation blocked; target execution untested; original transport decoding unavailable; drawing provider unestablished; receiver acceptance unestablished; full408×132 output unestablished.**

Private evidence: `outputs/v3-socketipc-feasibility-2026-12-03/`, including build/engine diagnostics, exact source/host hashes, annotated static connection code, startup/configuration audit, original-log search scope, configuration aliases, failed/passing tests and final preservation checks. No SDK/license material or firmware bytes enter Git. The [recovery receipt](V3-SOCKETIPC-FEASIBILITY-BACKUP-2026-12-03.md) records GitHub and verified private Drive retention.
