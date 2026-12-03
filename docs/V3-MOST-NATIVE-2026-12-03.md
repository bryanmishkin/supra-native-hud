# V3: native MOST drawing contract, 3 December 2026

> Follow-up: [exact-version Jacinto backend and destination-registration source](V3-MOST-BACKEND-2026-12-03.md) now extends execution to native SocketIPC I/O and identifies the real backend. It also corrects the lookup-key claim below: FBlock/instance is the key; destination is the resolved value. This report is the historical pre-backend checkpoint. Actual Supra HUD binding remains unproved.

## Decision

The captured head unit contains an executable MOST drawing path. New offline CPU tests run its generated device/method constructors, real CreateInstance handler, serializers, `sendAck`, flush, client dispatch and MOST-service connection gate. **This does not yet establish a stock Supra 008 receiver destination or custom 408×132 rendering.** No new image demonstration is claimed.

Two earlier assumptions are corrected:

- The separate HUD initializer can be called from the Ethernet-selection branch. Skipping ordinary MOST guidance initialization does not exclude this initializer.
- Transmission type 4 is selected by an actual factory handler initializer. It is not merely an upstream plugin guess. The generated method constructor alone defaults to type 0.

Outcome classification: native sender behavior demonstrated; controlled missing-service and missing-destination failures reproduced; actual Supra endpoint binding and downstream batch framing unresolved. Missing MOST support in the current Supra emulator recipe is an emulator boundary, not a firmware-incompatibility finding.

## What executed

`tools/v3_most_20261203/verify.py` loads hash-pinned captured ARM ELF images and relocates their imports, data and COPY records. COPY data is copied after provider relocation. Unresolved function imports fail when called; unresolved COPY data is guarded against reads. The controller plus five libraries resolve 16,932 relocation records. A separate fixture loads the captured `most` executable at its original address, not over the controller.

| Native execution | New observation |
| --- | --- |
| Generated HUDTerminal device `0xca561c` and CreateInstance method `0xca27e4` | Constructor installs the actual method owner. No permissive replacement owner is substituted. |
| Handler `0x946c04`, native parameter writers and `CHBLogFuncMethod::sendAck` | Session123/type8/variant0/name `V3Native` serializes to `007b08000156334e617469766500`. |
| `CHBLogFuncBase::sendPacketizerFlush`, library `+0xd837c` | A distinct zero-body request uses transmission control `0x100`. |
| Client virtual dispatch, library `+0x10c360` | Native `requestServerProcessMessage` queues when its service proxy is unavailable; available proxy produces two native request events with request ID2. This is local dispatch, not a receiver ACK. |
| Native MessageType writer, library `+0x12f15c` | Retained create and flush messages serialize to43 and29 bytes respectively. Complete bytes are in private JSON. |
| Factory configuration block `0x947f5c..0x947f70` | Original instructions set CreateInstance to transmission4/control0. The enclosing initializer `0x947f28` has callers `0x280fdc` and `0x280fe8`;29 calls through the resolved setter PLT are recorded. This bounded block uses a disclosed fixture wrapper, not a booted HU owner. |
| MOST service handler constructor `0x194920`, connection constructor `0x1956ac`, action dispatcher `0x19440c` | No interface returns early; empty registry rejects the target. A synthetic matching record reaches the external connect boundary. Returning unavailable there leaves the real native state disconnected. |

Six creation cases pass: disconnected destination; unavailable/available server with generated transmission0; unavailable/available server with explicitly selected4; and unavailable server after the original factory type4 configuration block. Six initializer gate cases and the Ethernet caller-prefix check pass. The MOST service tests cover missing interface, missing registry target and unavailable external transport.

The handler's raw r0 at return is retained only as a register observation. It is not interpreted as success, an ACK or a result handle.

## Recovered contract and missing boundary

The controlled logical destination is `0x0160`, FBlock`0x82`, instance0, function`0x200`, operation6. This destination is a fixture input, **not discovered on the Supra**. The native flush keeps function`0x200`, uses operation1, control`0x100` and an empty body. Source and client identity are also fixture values. All fields and record boundaries are preserved in the report.

The captured controller's factory registry row is `MOSTSubSystem.DSYSMOSTServer`, component10/instance1, version4.5. Reconstructing this exact row with native constructors allows the client to initialize. Omitting it raises the original `CHBProxyBase.cpp` missing-service fatal path. The fixture has one registry row, modeled thread context and timer infrastructure; it is not a full captured boot registry.

Inside the captured MOST service, the branch at `0x184ec8..0x184ee8` routes transmission4 to packetizer processing `0x194c38`. Its connection gate needs:

1. A live backend interface at packetizer owner+`0x18`.
2. A registry entry matching FBlock/instance/destination.
3. Successful backend connection through virtual slot+`0xcc`.
4. Subsequent send through virtual slot+`0x28`.

The matching synthetic registry case natively requests `(destination0160, FBlock82, instance0, function200, operation6)`. The intercepted external boundary returns unavailable; no transport success is fabricated. The actual backend object, its live registry binding and the eventual physical packet envelope have **not** been recovered. Executing the flush request does not establish execution of the final packet packer.

This is the current concrete boundary. No function`0x300` packet was invented and labeled native output.

## HUD-only initializer

Original `0x6dde60` checks enabled byte+`0xe2` and display selection+`0x10c` equal6. It uses communicator+`0xf4` and readiness function`0x76f568`. It does not itself read Ethernet flag+`0xe4`.

Direct callers are `0x6de360`, `0x6de954`, `0x6de998`. The first lies in resolution callback`0x6de214`'s **Ethernet-enabled branch**. A bounded run of that callback reaches the HUD initializer with Ethernet enabled. Separate complete gate runs, using a not-ready communicator, have identical results with Ethernet0 and1. These establish coexistence of the code paths; they do not prove this owner/display6 is instantiated or connected on the vehicle.

Availability callback`0x6de7b8` distinguishes the ordinary and HUD communicator using its event selector. Its HUD branch can call the same initializer. Retained disassembly records the exact branch inputs.

## Receiver and emulator comparison

The existing initialized exact008 receiver registry contains `0101/B00E/B006/B009/B00A/B011`. Its prior native and paired-runtime evidence was reused; completed type11, destination, video and action/provider experiments were not rerun. No registered MOST/HUDTerminal parser or adapter to a concrete Supra graphics consumer is established by this registry. Other IPC/driver paths are not excluded by that scope. No receiver rejection is claimed, because no justified receiving ingress was available to execute.

The retained19 November MOST baseline has one snapshot with no FBlock81/82 registration. Earlier baseline/radio/navigation snapshot results also had none. These are observations of those sessions, not proof of absence through every lifecycle. Existing E0/01 HUD-control traffic is a different contract and does not provide an82 drawing endpoint.

HMIEmu commit`4323d0bd9c0cc57b5239618a5ed2f24f325939c6` supplies useful source comparison:

- `inic.mcm()` creates direct control messages; its arguments do not preserve CHB transmission type. A future adapter must not silently flatten type4 into ordinary method calls or discard flush boundaries.
- MINI digital guidance documents native batch admission through FBlock82/function300, with per-record and total bounds. It explicitly calls the control-channel300 wrapper an equivalent experimental inlet; measured head-unit packetizer framing remains unresolved there.
- INIC's own function300 is an EHCI-state command in a different FBlock. The matching number alone is not a drawing interface.
- Supra inherits the G30 recipe's ports. The absent MOST port says what that emulator implements, not what every stock receiver path supports.

No runnable MINI6690 input/profile was identified among the retained inputs, so no new MOST positive-control boot is claimed. No giant archive was acquired. Exact source hashes are retained alongside the upstream revision to distinguish local files from the revision label.

## Compatibility by feature

| Project/evidence | Supported or reported scope | What it does not establish |
| --- | --- | --- |
| [NBT-AAD requirements](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/blob/84201d07a8a7c33e7a9e11385dd638ebc1a316e9/requirements.md), [J29 driver](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto/blob/84201d07a8a7c33e7a9e11385dd638ebc1a316e9/milestone-7/src/cluster/nav_core.cpp) | Explicit J29 support and a listed Supra `NBTevo_T24081I`; source implements its guidance driver | Identical captured hashes, MOST drawing availability, arbitrary408×132 graphics or receiver app loading |
| [CarPlay Advanced source/installer](https://github.com/st1ng/nbtevo-carplay-advanced/tree/19a21c8dced60e4b59941b929ad7ccd2d3f02a71) | Explicit J29 Ethernet guidance; installer supports `most`, `kombi`, `both` | The TCP connection probe cannot discover a MOST HUDTerminal. Choosing a backend is not provider discovery. |
| [G30 issue42](https://github.com/st1ng/nbtevo-carplay-advanced/issues/42) | Owner reports Apple/Google Maps cluster and HUD guidance, M550i/S19322I/v1.3.0 | Supra graphics scope, all-warning arbitration or MOST rendering |
| [G30 issue38](https://github.com/st1ng/nbtevo-carplay-advanced/issues/38) | Owner reports6WA/R19144I guidance and experimental video; some attached changes explicitly untested | Does not overturn completed exact Mid/Supra destination comparisons; no repeat was performed |
| [Public J29 packaging report](https://github.com/tonykhatang/carplay/tree/e607e745d12e3107d10e7d65f765332cc59a60cb) | Reports a real J29/A90 test | Exact tested payload/build provenance remains unclear |
| [Wired CarPlay platform project](https://github.com/bw0711/nbt-evo-wired-carplay/tree/2260c392ab47c11400e45893297d3af2cd24b6f8) | Same NBT Evo/QNX ARM platform family | Exact Supra compatibility remains unverified, not disproved |

These sources support head-unit applications and guidance. None by itself establishes a supported RAM-loaded **receiver** application or full-area Supra custom graphics.

## Fixture controls and reproducibility

Run with the retained analysis Python environment:

```text
work/analysis-venv/bin/python work/supra-native-hud/tools/v3_most_20261203/verify.py
work/analysis-venv/bin/python work/supra-native-hud/tools/v3_most_20261203/audit_contract.py
```

Private output: `outputs/v3-most-native-2026-12-03/`. It contains exact hashes, relocation counts, calls, request bytes, native service traces, initializer branches, prior observation provenance, pinned upstream sources and issue snapshots. Proprietary binaries remain outside Git.

Disclosed accommodations: fixed ELF placement; host allocation; non-reclaiming fixture free/delete; modeled TLS/CPU atomic flag, thread, mutex, monotonic clock, dispatcher/timer descriptor; logging suppression; reconstructed registry/config objects; synthetic logical destination and availability fields; bounded caller execution. Missing imports are not made successful. The loaded firmware files are read-only. This fixture establishes neither sustained memory stability nor full head-unit/receiver boot equivalence.

Development failures were fixture defects: premature COPY relocation, colliding TLS keys, missing service registration and incomplete timer context. They were corrected before final tests. They are not receiver rejection findings. No graphics, warning-arbitration or visual-cleanup claim is added by these CPU tests.

## Next justified evidence

The next offline implementation target is the actual MOST backend providing the two traced virtual slots, including its registration and packet bytes. A synthetic endpoint or a MINI batch wrapper cannot answer whether Supra supplies it.

If a later physical observation is authorized, the smallest useful observation is the **existing passive registry/header observer during factory HUD navigation activation**, retaining the82/81 registration tuple, provider address, transmission class and any200/300 traffic. Compare it with the already retained baseline; send no drawing commands. If it still has no endpoint, do not reinterpret an ACK from another service as support. The missing datum is an actual HUDTerminal provider/binding or equivalent adapter contract, not another general firmware dump. No such vehicle observation was requested or run in this turn.

Original receiver inputs, installed V1/V2 and the car are unchanged. The previous RAM-loader and converter/owner conclusions remain valid. A stock external full408×132 Supra route is still not demonstrated; this is not a proof of universal impossibility.
