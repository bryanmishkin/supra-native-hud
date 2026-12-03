# V3 MOST backend and destination source — 3 December 2026

## Decision

The concrete backend and destination-registration source are now identified and exercised offline. The captured OMAP client sends through native SocketIPC to the Jacinto peer. The retained **Toyota BTLD 00001ffd 007_095_001**, matching the saved vehicle version, contains the real **CGNetServicesV2** backend and its native binding to the packetizer. Client-mode destination registration comes from the **NetworkMaster central-registry status handler**, not directly from the local DeviceScan path.

**This does not establish a real Supra HUDTerminal endpoint or custom 408×132 rendering.** Existing Supra registry observations contain no drawing FBlock `0x81`/`0x82`, and no compatible receiver parser/binding has been established. The new backend proof does not turn the synthetic destination into a physical provider. No receiver test was justified, no car connection occurred, and installed V1/V2 and original receiver inputs are unchanged.

This follows [the native MOST drawing contract](V3-MOST-NATIVE-2026-12-03.md). The old creation/initializer cases are regression controls, not the principal new result.

## Exact input and version evidence

The saved 30 November head-unit identity reports BTLD `00001ffd`, version `7.95.1`. The earlier retained BMW package was `007_051_002`; its results were used for comparison, then replaced as primary evidence by the matching Toyota package.

The original Toyota 4.51.24 archive was retrieved from the owner's Drive and checked against its retained size and checksums. Only the required boot package bin/XML members were extracted. The solid archive decoder processed preceding stream entries, but the output directory contains exactly those two files.

| Input | SHA-256 |
| --- | --- |
| Toyota full archive, 7,816,282,066 bytes | `13945b42c82edd4f42b46bb2d76f7307758d2b44b08e88783be3efe19508d0e7` |
| BTLD bin `00001ffd.007_095_001` | `448aa95852eb631a3f3531af9b5a94e4cf20666a98e8e9226b25258551964f62` |
| BTLD XML | `64dad795ff33d6da9b94272cb2e495cf6696f3de095b6685f6679f3ba0e72433` |
| Extracted `HUJacintoStage1` | `7771e818482a39b3a3207b99230af8fbdcf3d0cb972ea6dbcb1fc3e827f94d4e` |

The named `JacintoBootBinary.bin` consists of 12 validated contiguous chunks totaling 25,165,824 bytes. Its first compressed IFS was expanded and inventoried; 30 explicitly selected files were retained, including Stage1, its two runtime libraries and startup/driver configuration. This is version-matched package evidence, **not a live hash comparison of the installed Jacinto executable**. Proprietary inputs remain outside Git.

`package_inputs.py` validates package chunk IDs, lengths and contiguous offsets. `ifs_inputs.py` inventories regular files and extracts only selected names without following links. The retained `normalize-qnx-ifs.py` performs the LZO expansion; hashes and manifests are private.

## Native sender to first external I/O boundary

`backend.py` executes the actual captured configuration factory blocks and complete NAL owner constructor. The observations correct the assumption that the OMAP process directly owns the local packetizer backend:

| Native operation | Result |
| --- | --- |
| Factory vtable `0x1a6c38`, slot `+0xac → 0x15ee30`; owner constructor `0x183ea0` | Constructs packetizer at parent `+0x718`; handler backend `+0x18` is parent `+0x730`. Both it and parent `+0x28` remain zero in client mode. |
| Native SocketIPC constructor `0x18591c`, vtable `0x1b0480` | Factory-created object is stored at parent `+0x1ae8`; type-4 distributor target at parent `+0x660` selects it. |
| Native dispatch `0x1982e8`, type-4 branch `0x198740` | Calls SocketIPC send `0x186700`, queue `0x18664c`; does not visit local packetizer connection gate `0x19440c`. |
| Startup `0x185fd8` using captured `IPC_IP_ADDRESS` and original `inet_addr` | Reaches `connect(160.48.199.253:5555)`; execution stops before the OS call. No actual socket opens. |
| TX constructor `0x1856bc`, worker `0x1867d8` | Native `writev` callsite `0x186a20` produces 8 vectors / 80 bytes for the retained CreateInstance and flush pair. Execution stops before the OS write. |

The envelope is little-endian 32-bit length, 28-byte native MessageType header, payload and padding to a four-byte boundary. Length excludes padding. The create record is 48 bytes including prefix/padding; flush is 32. Transmission type 4 and flush control `0x100` are preserved. The TX test supplies an already-connected descriptor as an explicit OS fixture solely to exercise construction; the independent endpoint test establishes no connection.

These are **SocketIPC bytes, not the final physical MOST envelope**. The fixture destination `0x0160`, FBlock `0x82`, function `0x200` is reused from the earlier control. It is not a discovered Supra destination.

## Actual Jacinto backend

`peer.py` loads hash-pinned Stage1 and its original runtime libraries. It executes the real backend factory/constructor and verifies the native vtable and setter. No synthetic backend vtable replaces the previous boundary.

| Native operation in Toyota 007_095_001 | Observation |
| --- | --- |
| Factory `0x447c18`, constructor `0x445814` | Creates/reuses `CGNetServicesV2`, vtable `0x591458`. |
| Startup callsites `0x1962c8`, `0x1963b8`, `0x1963c8` | NAL constructor `0x42346c`, backend factory, then setter `0x421870`. |
| Native setter `0x421870` | Writes backend at parent `+0x28` and parent `+0x730`, at `0x421880` and `0x421974`. Parent/config storage is a disclosed layout fixture, not a full Jacinto NAL boot. |
| Connection slot `+0xcc → 0x445b60` | Creates a pending request for the supplied tuple, returns 1. This is pending work, not an ACK or a physical connection. |
| Send slot `+0x28 → 0x4472e8` | With native ready byte still zero, returns 4. No readiness flag is forced and no successful send is claimed. |
| Downstream static path | Type-4 branch `0x447630`, enqueue `0x453ccc`, `CGQNXMlbDevice::transmit` `0x461c3c`, OS write callsite `0x461e34`; alternate submit `0x465a58`. Final bus framing was not executed. |

Exact startup configuration enables `onoff,env,most,persistency` with `--devmode=master`. Native device configuration references `/dev/mlb/mod2`, `/dev/mlb/mod3`, `/dev/mlb/mod4`; retained `dev-InicServer-nbtevo.cfg` defines the corresponding driver channels. These are head-unit transport facilities, not evidence that the receiver exports a drawing consumer.

The earlier BMW libraries, startup configuration and driver executable match the extracted Toyota counterparts, but the Stage1 application differs. The canonical report and addresses above come from the Toyota version. The old `peer-report.json` is historical BMW evidence; `supra-peer-report.json` is authoritative for this result.

## Where destination registration comes from

The captured OMAP startup explicitly selects client mode. Its model's client branch allocates the NetworkMaster shadow at `0x126710..0x126740`, invokes constructor `0x136ad4`, and installs it at model `+0x4fc` and `+0x4e8`. `registry_ingress.py` executes that original allocation/binding block; it does not substitute an owner or invent a virtual table. The enclosing model lifecycle is not fully booted.

The native receive path executes:

1. Dispatcher constructor `0x13a944`, vtable `0x19fef0`, receive slot `+0xc → 0x13a0c8`.
2. Dispatcher `0x139dac` selects FBlock 2, then actual shadow handler `0x1374b4`.
3. Function `0xA01`, operation `0xC` reaches `0x1369d0 → 0x136910 → 0x136630`.
4. The parser consumes four-byte records: big-endian destination address, FBlock byte, instance byte.
5. Native wrapper `0x15a6dc → 0x158b2c` updates the provider; `0x157768` rebuilds the registry and calls publisher `0x154b60` for its notification.

The positive control supplies two clearly synthetic drawing-key records. Their addresses and keys are reproduced exactly in the native table. Repeating the same status preserves them. A three-byte body and an empty body leave the table unchanged; **empty status is not a removal command**.

The saved 19 November snapshot contains 112 entries and no `0x81`/`0x82` key. Re-encoding those observed entries into the parsed format admits 111 unchanged entries. The native factory configuration's `getInstAnyHandling = 1` filters the single `0xF001` entry; instance `0xFF` is separately excluded. This is a reconstructed input from a saved registry snapshot, **not a replay of original captured A01 packet bytes or the complete vehicle registration lifecycle**.

A changed address for an already present key reaches additional model-service notification code. Completing that path requires the full component-registration context: service constructor `0x12a128` raises its original registration assertion in the bounded fixture. No assertion was bypassed, and this is an emulator-context limitation, not a receiver rejection. Same-owner destination replacement is not claimed by this test.

The local master/DeviceScan producer is also traced statically: model mode 0 installs DS constructor `0x13d768`; FBlock 1/function 0/operation C reaches `0x13ee40`, decodes FBlock/instance pairs, and calls `0x13db28 → 0x15a604 → 0x159754`. Operation F takes the distinct error path `0x13dc5c`. This master path is not substituted for the observed OMAP client configuration.

## Registry notification to packetizer copies

`registry.py` independently executes the native downstream observer and queued action:

- Actual adapter constructor `0x143868` and factory-created NAL.
- Supplied event `0xC0000004 → observer 0x1417a8 → NAL slot +0xb0 / 0x184c5c`.
- Actual action constructor `0x182fe0`, action vtable `0x1af3b8`, execute `0x17f780`.
- Callback owner `+0x24`, slot `+8 → 0x183228 → 0x183230`.
- Native distributor and packetizer copies at parent `+0x6bc` and `+0x734`.

Two supplied addresses and a final empty registry update are reflected exactly in both copies. The queued actions are explicitly scheduled by the host; full event-loop delivery and resource reclamation are not established.

**Correction to the historical report:** lookup `0x12b234` is keyed by FBlock/instance, not by destination. Changing only destination still matches; changing FBlock does not. The resolved row supplies the destination value. This correction does not create a missing physical provider.

## Receiver decision and remaining evidence

There is now a concrete native sender/backend chain and a concrete source of registrations. There is still no demonstrated Supra drawing endpoint, successful backend acknowledgment, receiver parser accepting these records, or associated HUD consumer/geometry. The retained exact008 initialized registry (`0101/B00E/B006/B009/B00A/B011`) does not establish a MOST/HUDTerminal adapter. Existing E0/01 HUD-control traffic is a different contract. Previously saved baseline, radio and navigation observations likewise contained no81/82 registration; their finite coverage is not universal absence proof.

Accordingly, no invented ingress was sent to the paired receiver, no ready flag was forced, and no MINI wrapper was presented as measured Supra output. A reachable Jacinto TCP service does not establish a reachable HUD graphics consumer. Full408×132 stock deployment remains unproved.

An actionable next receiver test requires an actual provider tuple plus its receive/adapter contract, or a stock source/configuration that binds this drawing protocol to the exact receiver. Final bus framing and complete model notification execution remain sender-side engineering boundaries; completing either alone would not establish that provider.

If a later vehicle observation is authorized, the discriminating procedure is a passive registry/header capture spanning factory HUD guidance activation and deactivation, using the existing observer and no drawing requests. Retain all snapshots, dropped-record counters, source/destination/FBlock/instance/function/transmission class and timestamps. The hypothesis is whether this lifecycle advertises81/82 or exposes an equivalent adapter; compare to saved baseline/radio/navigation. An empty result bounds that session only. No such capture is run or required by this offline checkpoint.

## Validation and recovery

From the repository, using the retained analysis environment:

```text
../analysis-venv/bin/python tools/v3_most_20261203/verify.py --out ../../outputs/v3-most-backend-2026-12-03/regression-native-report.json
../analysis-venv/bin/python tools/v3_most_20261203/backend.py
../analysis-venv/bin/python tools/v3_most_20261203/peer.py
../analysis-venv/bin/python tools/v3_most_20261203/registry.py
../analysis-venv/bin/python tools/v3_most_20261203/registry_ingress.py
```

Canonical private reports are `backend-report.json`, `supra-peer-report.json`, `registry-report.json`, `registry-ingress-report.json`, and `regression-native-report.json` in `outputs/v3-most-backend-2026-12-03/`. Development probes and failed context attempts are retained separately and are not successful acceptance tests.

Disclosed accommodations include hash-pinned ELF loading, host allocation/non-reclaiming free, modeled OS/TLS/thread/timer facilities, suppressed trace formatting, factory-block and model-layout fixtures, decoded message inputs and explicit queued-action scheduling. `SyncCondvarSignal_r` is modeled as an OS notification in a single-thread fixture. No predicate, receiving firmware, original input file or readiness flag was modified to obtain a success. There is no sustained-memory, factory-arbitration, visual-cleanup or car-installation claim from these CPU tests.

[Verified GitHub and Drive recovery receipt](V3-MOST-BACKEND-BACKUP-2026-12-03.md).
