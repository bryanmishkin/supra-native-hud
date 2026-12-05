# V2.1 manual gear: native sources and separate head-unit observation

Historical preparation report. The subsequent car test and [offline follow-up](V2-1-GEAR-FOLLOWUP-2026-12-04.md) supersede the unexecuted-probe status and proposed next D09 observation below: C0/05/D09 returned identical bytes in neutral, reverse and first. Automatic GP cache publication has since been executed, with the retained SPA-format rejection preserved. Installed software is now repaired V2.1; gear remains disabled. The original fixture results below are preserved as originally qualified.

The original 008 code contains numbered-gear inputs independent of road-speed/RPM ratio calculation. Native execution now identifies **CAN 0x0F3, byte5 low six bits**, and **CAN 0x3FD, byte1 high nibble**, with configuration-dependent selection. These are receiver source contracts, not yet a unique identification of this physical manual car's selected source or a verified V2.1 head-unit feed.

The strongest newly qualified head-unit observation is `CANDevicesHybrid / GearboxProgramDisplay`, FBlock `C0`, function `D09`, at its **registry-resolved instances**. Its actual native Status decoder has been executed. A separate bounded read-only probe has been built for QNX and checked against retained libraries. No deployment or vehicle execution occurred. Do not map any D09 field to a displayed gear until its semantics and manual-car behavior are established.

Installed V2 and its disabled gear mapping remain unchanged. V1 rollback, V4 and original firmware are untouched. V3 remains paused.

## Fresh evidence and the owner's correction

The owner reports that the factory cluster shows the selected forward gear while stationary. Movement is therefore not a prerequisite for investigating that signal. Missing synchronized held-gear video does not prevent native source tracing.

The current V2 observation is Vehicle `05/00`, function `228`, a one-byte selector property. Owner-labeled observations associate raw2 with reverse and raw0 with neutral plus first/second/third. Raw0 is neither a verified neutral-only value nor a forward-gear number. Fourth was selected near the end; no separately qualified held window is claimed.

The fresh original `03-startup.pcap` has 11,748 Ethernet packets, no truncated records or unparsed tail, UTC19:59:34.835230–20:00:24.263505. The later held-gear labels are not in that window. SHA256: `3f10749d494de57d1a1b5d52a3aa1d8287abf17db2ad37a9d5e9f13c630448c7`. The fresh worker logs contain the requested selector property; they do not supply a D09 response or original raw CAN gear frames. The correct supplied video is `IMG_2352.MOV`; the earlier `IMG_2290.MOV` is excluded from this session's correlation. These coverage limits do not invalidate source-code evidence or imply the gear is unknowable while parked.

## Native receiver source proof

[Executable verification](../tools/verify_manual_gear_source_008.py) pins the original FP image. It executes native CanIf/PduR initialization, identifier/type matching, actual configured receive dispatch to Com reception, protected-call wrapper construction, original parsers, checksum/counter checks, configuration selection, runtime eligibility, conversion and serialization. The OS-dispatch boundary and separately invoked parser are disclosed; this is not a booted end-to-end CAN test.

| Source | Actual registered route | Field and demonstrated conversion |
|---|---|---|
| CAN `0x0F3`, 8 bytes | CanIf97 → PduR50 → Com107 → wrapper `0x110132C` → protected-call8/parser `0x10D6802` | `payload[5] & 0x3F`; raw5–10 become enums100–105 and numeric1–6 |
| CAN `0x3FD`, 5 bytes | CanIf19 → PduR52 → Com31 → wrapper `0x1101350` → protected-call8/parser `0x10D6576` | `payload[1] >> 4`; raw1–6 become numeric1–6 in the disclosed program0/program2 fixtures; other modes have different enum families |

Byte indexes are zero-based. The 0x3FD low nibble is the alive counter, not the gear. Its byte2 also supplies program/status bits. Do not transplant these synthetic mode choices into a car mapping.

Configuration selection runs at `0x10D23CC` with coding byte+0x16 low two bits, feature masks and other options. `0x10D24E0` applies prerequisite statuses. The final fixture supplies disclosed coding/status inputs and lets those original functions calculate eligibility; it does **not** set the eligibility flag directly. No physical-car coding identity is inferred from the emulator's setup.

For 0x0F3, parser → setter `0x1026772` → cache `0x3FAD` → getter `0x1031444` → conversion `0x10D2630/0x10D28FC` → aggregate `0x10D2BAE`. For 0x3FD the corresponding cache is `0x3EF9`, parser/setter/getter `0x10D6576/0x1025C82/0x10313E4`, conversion `0x10D26A0/0x10D2934`. Numeric conversion is `0x10D23A4`. The gear aggregate is twelve bytes at `0x5A30`, serialized by native `0x106FEDC` as four big-endian halfwords plus four bytes.

128 native payload/mode cases pass. All five source/mode validation groups reject changed data with a repeated counter, reject a bad checksum, preserve the previous source value on rejection, and accept the next valid update. CRC seeds are A6 for0F3 and39 for3FD; checks use the original native implementation. Wrong CAN identifiers/types fail the native match control. None of these tests computes gear from vehicle speed or RPM.

The original input frames are synthetic, not recorded CAN messages. The test does not identify the transmitting ECU, prove the physical car selects one route, or establish that the head unit can subscribe to either raw CAN ID.

## Receiver output boundary retained, not patched around

Static cache/caller accounting connects FP aggregate refresh through interface39/0 and descriptor18E to GP receiver `0x141112`, decoder `0x153738` and cache interface39/0. [The separate GP verification](../tools/verify_manual_gear_receiver_008.py) decodes all128 actual native-serialized records unchanged to the corresponding twelve-byte structures, stopping at the real cache-update entry.

The retained initialized gear-widget owner is `0x12121A0`, vtable `0x59C8DC`, callback `0x23B48E`. It selects SPA signal17F and correctly ignores direct AC events in all128 negative controls. The first attempted assertion that this owner selected direct AC failed and is preserved privately. No owner flag was changed to obtain a positive result.

The GP AC/17F signal-size table declares10 bytes. The SPA validator consumes counter byte8 and CRC byte9; the tested FP aggregate instead carries counter byte10 and CRC byte11. No intervening conversion resolving this fixture mismatch has been established. Consequently the source proof is **not** a demonstrated new on-screen gear update. The initialized snapshot uses laboratory configuration, not fresh physical-car coding. This boundary does not justify modifying the installed display or treating a direct callback as successful native publication.

## Head-unit access candidate: C0/D09

Captured `HmiMain3D` contains the named `CPxyCANDevicesHybrid::CGearboxProgramDisplay` class. Its parent constructor belongs to FBlockC0; registration at `0x2249D94` binds functionD09 to the child at parent+165C. Vtable `0x39B6960` selects native Status handler `0x224CC7C`.

[Native decoder verification](../tools/verify_gear_program_native.py) passes316 cases with original HMI and `libhmibase.so` scalar code. The stream, validity notification and subscriber-notification boundaries are modeled. It verifies six one-byte fields followed by three big-endian uint16 fields: field0 accepts0–7 and field1 accepts0–15; truncations fail. These are **raw field numbers**, not established gear labels. The native decoder consumes12 bytes; the observation parser deliberately requires exactly12.

Historical original registry evidence registers C0 instances1,3,5,6,7,8,9,10 at address5000. It does not register C0/0. The probe therefore uses the runtime registry and never hardcodes a historical destination or invents an instance. Version-matched Jacinto's `onGearboxProgramDisplaySTATUS` names are additional consumer evidence, not proof that it produces the manual gear from either identified CAN field. That producer connection remains unresolved.

`CGearIndicator` was also inspected: its retained Status handler accepts only0–3, so its name alone does not establish a six-speed selected-gear feed. The one-byte GearBox decoder is the already observed selector property; its semantics are not upgraded by this investigation.

## Separate observation implementation and bounds

- [Raw decoder/registry selection](../src/gear_program_observation.hpp) and [tests](../tests/test_gear_program_observation.cpp).
- [Standalone probe](../tools/gear_program_probe.cpp); [isolated target build](../environment/build-gear-program-probe.sh). Neither is included by the installed worker.
- Ordinary DSI client registration and registry-resolved device-control registration. Only Get requests to C0/D09 and the existing05/00/228 control. No setting, drawing, diagnostic coding, startup edit or worker-control request.
- 20-second observation after open;25-second process alarm. At most24 Get attempts, separated by at least500ms, on the DSI callback thread. Silence may reduce the count; elapsed time does not establish a request or reply.
- At most 400 matched message records, each at most32 payload bytes with explicit truncation, direction inferred from request/response record type, monotonic timestamps, source/destination, full function identity, transmission and variant fields. Registry events are logged separately; total log byte size is not claimed to have a hard cap.
- Up to 16 unambiguous registered providers; invalid/duplicate inventories fail closed. Foreign responses cannot populate the raw property. A format-valid response is not a validated manual-gear value.
- Process exit ends its separate client connection; no installed process is stopped. Runtime library loading, provider Get support and target disconnect behavior remain unexecuted.

The host decoder passes all65,536 first-two-byte combinations plus length/null/error/foreign-identity and registry controls under address/undefined-behavior sanitizers. The target binary builds with the retained licensed QNX6.5 SDK, qcc4.4.2 `gcc_ntoarmv7le_gpp`, GNU++98. ELF32 little-endian ARM, EABI5, interpreter `/usr/lib/ldqnx.so.2`; dependencies `libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, `libc.so.3`. Retained-library strong-import checks pass. Dynamic `libsys_dsi_colibry` availability, exact runtime ABI and target execution remain separate requirements.

Binary SHA256: `168eeb92e24f7f1f54622aa2e77d4613e8c530c6fdcde744bfd1c468a6442f9e`. The initial read-only build-directory failure and successful isolated writable build are both retained. This is static target qualification, not deployment approval or an on-car result.

## Exact next question

Does a currently registered C0/D09 provider return a field that follows the factory cluster through stationary N, R and numbered forward selections, independently of the05/228 selector? The separate raw probe is prepared for that observation if later authorized. A reply must be matched to its actual provider and correlated with the cluster; no reply must be separated from no request, refusal and unsupported property. Only a verified source/mapping with stale/error handling should enter V2.1.

Offline conclusion: the native numbered-gear source contracts have been found and executed; the actual manual-car source selection and its accessible head-unit representation are not yet established. The fresh captures cannot answer the unrecorded D09 property. No movement requirement, inferred RPM ratio or speculative reinterpretation of raw0 is introduced.

## Reproduction and evidence

Private evidence: `outputs/v2-1-manual-gear-2026-12-04/`, including native-source-proof-c.json, receiver-decode-proof.json, hmi-d09-proof-b.json, target-audit.json, fresh-pcap-coverage.json, disassembly, failed controls and the separate binary. Original input hashes are pinned in the executable verifiers. Use new output paths; they refuse replacement of existing reports.

```sh
python tools/verify_manual_gear_source_008.py /private/5ffb-01000000-flash.bin --output /new/source.json
python tools/verify_manual_gear_receiver_008.py /private/5ffc-49800000.bin /private/normal-ram.bin /new/source.json --output /new/receiver.json
python tools/verify_gear_program_native.py /private/HmiMain3D /private/libhmibase.so --output /new/hmi.json
clang++ -std=c++98 -Wall -Wextra -Werror -fsanitize=address,undefined -Ivendor/nbt/src -Isrc tests/test_gear_program_observation.cpp -o /new/test-gear
/new/test-gear
```

Private binaries, receiver images, capture/video bytes and SDK material remain outside Git. No vehicle connection was opened for this work.
