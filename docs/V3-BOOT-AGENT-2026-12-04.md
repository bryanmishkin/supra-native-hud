# Bootloader development agent: native startup and activation boundary

Follow-up: [external agent reply and native DHCP publication](V3-AGENT-EXTERNAL-CONTRACT-2026-12-04.md) now establish actual emulator reachability. The no-host-request statements below describe this earlier startup experiment. Executable admission and V3 activation remain unproved.

Saved: [verified GitHub/Drive recovery](V3-BOOT-AGENT-BACKUP-2026-12-04.md).

**The bootloader's development agent and driver stack now initialize in the isolated emulator. V3 has not been loaded or activated through that agent.** This is a new, receiver-matched lead beyond the closed diagnostic-download path. The experiment fixes an actual board-model mismatch without suppressing the native resource-registration failure. It does not establish a supported physical loading procedure.

Work starts at checkpoint `2568c4c9f9f621e8c5f1340282e15844e81dbe43`, preserving the working dashboard, V1/V2, V2 installation kit, V4 and original inputs. No vehicle connection, deployment, service restart, physical writes or flashing occurred. No old upload, selector, diagnostic RAM-address or renderer tests were repeated.

## Exact input and observation scope

The eight original GP bootloader sections come from the already recovered matching `FLSL 00005ffa.007_001_001` package. Main-section SHA256 is `fb64a8cad28ecb8ebe3091e491d51344ee1ae137d31a1a0616319505e24e2340`. Package matching is against the saved receiver versions, **not a live installed-binary hash**. See [original extraction and fixed-NOR boot evidence](V3-BOOT-ADMISSION-2026-12-04.md).

This follow-up boots that GP image directly using the existing QEMU board. The host's initial image placement is emulator setup, not external receiver admission. The function processor, normal HMI application, populated NOR/NAND and vehicle network are not present in this isolated boot. Its IPC retry logs therefore do not establish a physical fault.

The original image stalls at `40934594`: QEMU's cache-level register does not satisfy the kernel's Cortex-A9 check. Each compatible trial changes only the branch-condition byte at `40934593`, `0a → ea`, in a disposable copy. It uses the existing emulator compatibility approach. All eight original files remain unchanged. This is **not a wholly unmodified emulator image**; resource checks, executable admission and boot policy remain original. Every run records image, source and QEMU hashes, exact changes, arguments and modeled inputs.

Observers use instruction breakpoints, register/memory reads and continuation only. They do not write guest memory/registers, invoke a function, create a substitute resource, change a native result or force readiness. GPIO inputs are modeled separately through QEMU's device-input facility. Networking uses loopback UDP endpoints only; no host request, executable or dashboard frame was sent to this bootloader.

## Native agent construction

The original kernel's early-init walker `40915d00` traverses table `4096a160`, dereferences cell `4096a280` and calls `4080de21`. Original device constructor `4092471c` constructs `DebugDev[0]`, `[1]` and `[2]`; rerunning the initializer at count three creates no duplicate devices. The initialized objects and original callback tables are retained privately.

Do not confuse this with the module named `Debug (INDRT)`: initializer `40817794` merely returns zero. The actual kernel initialization calls `4080d5a0` from `40920ff2`; it installs the agent's event handling and configured transports. The image identifies **INDRT2 v2.0.47**. Original descriptor getters resolve `VirtualDebug` and `StandardIODevice`; the native configured-port getter returns **2220**. These are construction/configuration findings, not a demonstrated listening endpoint or application loader.

Seven native fixture groups pass, with original code pages protected and no callee substitution: early construction, idempotence, module-stub distinction, port getter, descriptor getters, six hardware-layout controls, and actual GIPC constructor/property behavior. The hardware-layout controls explicitly model the native hardware-ID cache; they are distinct from the full boot's simulated GPIO inputs.

## Boot blocker resolved through actual board selection

The initial board model creates two `PNOR-Flash` regions with `Asset` between them. Read-only observations at the original registration return `4091f168` show:

| Region | Native result |
|---|---|
| `DC000000–DD87FFFF`, PNOR-Flash | `0` |
| `DD880000–DDFFFFFF`, Asset | `0` |
| `DE000000–DFFFFFFF`, PNOR-Flash | `0x79` |

System Resources consequently fails; Driver Debug Stack and TCP/IP do not start. Changing only the modeled CFI chip from128 to32 MiB does not fix it, and produces an additional flash-range error. This reproduces the duplicate-region issue described in the retained G30 emulator notes. Their workaround suppresses the registration failure; **that workaround was not applied here**.

The concrete source is the native hardware-selection chain:

`4084d948` reads five GPIO identification pins → `4082e8b4` caches the ID at `4319f088` → getter `4082aaa4` / wrapper `4082effa` selects the flash extent → `4084e526` supplies that extent and `PNOR-Flash` name to the original region builder.

The pins are GPIO7.2 through GPIO7.6. Native IDs0/1/2 select64 MiB; IDs3/4/20 select32 MiB. The earlier emulator recipe's on-chip word at `00922000` is **not the input to this pin-reading getter**.

A disclosed layout4 control raises simulated GPIO7.4, leaves the other four identification inputs low, and models32 MiB CFI. The native cached ID becomes4. System Resources, Driver Debug Stack, Flash IO and TCP/IP initialize successfully, without a name change, fabricated resource or changed registration return. This establishes a supported configuration branch in the retained code; **the physical Supra's identification pins were not measured or established by this experiment**.

## Driver success and remaining GIPC condition

The driver observer checks original execution at `40817b34` and `40817c3c`. Both return zero. Thus Driver Debug Stack success is not the special `0xd8 → 0` skipped-path normalization in `40817b2c`.

The distinct GIPC Target module still returns1. Its exact chain is now separated from network startup:

- Original `GipcTargetIODev` lookup succeeds at `4081f5aa`.
- Property0 returns value1 at `4081f5b4`; the module then returns1 at `4081f65c`.
- Original constructor `4081ec74` installs getter `4081eb29` in its actual object at `433004f8 + 14`.
- Configuration literals `4081ed48`, `4081ed84` and `4081ed88` are zero. The constructor takes its no-buffer-configuration path, records state1 at `4096a338`, and the installed getter reports that value. The native fixture executes this path and getter without inventing buffers or clearing the state.

This closes the claim that GIPC failed merely because its named device was missing. It does **not** prove every agent transport unavailable, nor that enabling GIPC would provide V3 loading or scene integration.

The working board-control boots emit original DHCP requests, ARP and IPv6 traffic. One trial subsequently configures an AutoIP address. The retained PCAPs establish activity from the simulated receiver; they contain no host program-loading request. Configured port2220, Ethernet activity and a successful module initializer remain separate from an externally accepted command.

## What this changes for activation

The previous local boot blocker is resolved for the disclosed board configuration. The development-agent route remains **unqualified**, not ruled out and not deployable. It still lacks demonstrated external executable admission, an autonomous load/start contract and a path to the normal graphics application's lifecycle.

The specific remaining lead is the initialized Driver Debug Stack: its native task entry `40817a39`, configured driver descriptors `4096a050` and the core agent's transport/command handling. A next justified experiment must establish the actual external contract through that initialized owner. It must not treat a configured port or an internally invoked command parser as external admission. GIPC's absent buffer configuration is a separate closed condition; fabricating those buffers would not prove stock support.

For the actual dashboard, loading a separate task alone is insufficient. The [demonstrated adapter](HUD-DASHBOARD-CONTENTION-2026-12-04.md#actual-modifications-and-physical-activation-requirements) changes11 application regions, allocates its larger RIC owner before construction, connects upload/removal callbacks and renders inside the native graphics task. The bootloader is a different environment from that normal application. A qualified non-flashing solution would need either a supported volatile whole-application boot/handoff or an extension contract providing equivalent initialization, ownership, callback and unload access. Neither has been established. STOP restores display resources; it does not unload those application changes.

No physical procedure or install package is justified. This work neither completes the activation goal nor establishes universal impossibility. It supplies a reproducible native boot and a precise remaining external-admission question, with the earlier failed board assumptions preserved.

## Reproduction and preservation

[Commands and tool boundaries](../tools/v3_activation_20261204/README.md#bootloader-agent-startup). Private root: `outputs/v3-boot-agent-activation-2026-12-04/`. Authoritative native result: `native-d/report.json`. Authoritative boot observations: `release-layout0`, `release-layout4`, `release-gipc-property`; independent verification: `audit.json`.

Retained failures include the unadapted CPU-cache stop, the initial cache-signature mismatch, the wrong registration breakpoint, the128 MiB and32 MiB pin-default boots, and the initial fixture expectation `InterOSDevice` corrected to actual `VirtualDebug`. These are separately labeled harness/model failures, not external receiver rejection. Exploratory disassembly filenames are not symbol identities; the native caller addresses and measured runs above are authoritative.
