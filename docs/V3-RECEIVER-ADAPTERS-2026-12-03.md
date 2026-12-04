# Remaining receiver communication adapters: bounded coverage

**Follow-up:** [the downstream queue recipient is now resolved](V3-RECEIVER-QUEUE-2026-12-03.md). Descriptor9B/enumEA reaches existing B011 check-control text handling in a disclosed native fixture. The finite queue table adds no new artwork consumer. The open queue edge below records the earlier audit boundary.

[Verified source/private evidence recovery](V3-REGISTRY-ADAPTER-BACKUP-2026-12-03.md).

**The previously isolated descriptor `0x1EE` is now placed within a completely enumerated 502-record communication table. This closes the first-hop descriptor/owner accounting, not every receiver route. No new artwork-to-graphics-consumer chain or 408×132 input has been established.** The early-capture implementation is unchanged.

## Inputs and prior coverage

The exact original Supra008 graphics application is `outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin`, SHA-256 `4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e`. Its retained initialized RAM is `outputs/hud-initialized-state-2026-12-01/normal-ram.bin`, SHA-256 `c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a`.

Companion function processor: `outputs/hud-external-command-2026-11-30/decoded008/5ffb-01000000-flash.bin`, SHA-256 `1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8`. These are retained identities, not a fresh match to physical installed binaries. The RAM snapshot is a retained emulator state, with the previously documented emulator accommodations.

The [destination report](V3-SUPRA-DESTINATION-PRODUCER-2026-12-03.md) covered `0x1EE` specifically. The [previous publisher work](HUD-008-PERFORMANCE-IMAGE-PROOF-2026-11-30.md) already established the 244-entry external-enum-to-HMI mapping, selected publisher branches and empty 16-slot fallback table in two retained boot observations. Those facts are reused. The completed SOME/IP validators, converter-owner census, statechart analysis and TestBmp/GPU experiments were not rerun as candidate tests. Native mapping is invoked here to join each actual initialized communication owner to the existing mapping, not presented as a newly discovered mapper.

## Exact bounds, ownership and execution

| Stage | Evidence and finite scope |
| --- | --- |
| Graphics lookup `0x142676` | Rejects indices `>=0x1F6`; uses `0x490998 + index*24`. All 502 valid records and two out-of-range controls executed. Every valid record's two 16-bit IDs equal its index; all flag/tail words are zero. |
| Graphics receive `0x1426F0` | 446 records have an actual receive function; 56 have a null function. Existing initialized enable byte `0xC7FAA0` is 1. All 446 parsers execute with a disclosed synthetic payload to store entry `0x142388`; the 56 null branches return without a store. No enable flag or handler pointer was substituted. |
| Concrete input owner | Every admitted first hop specifies an interface/item pair within the static 132-entry interface table at `0x48BA00`. Its 16-byte item contains a real initialized data pointer, native size, one callback record, and default pointer. All 446 owners and data extents are read from the retained snapshot/ROM and recorded individually. |
| Callback ownership | All 446 callback records have type 1, predicate 2 and a concrete function pointer. Independently invoked callbacks yield 142 native `BX LR` no-ops and 304 fixed external-enum publishers reaching `0x15C1A8`. This invocation is **separate** from the receive/parser run; automatic cache notification is not executed. |
| Existing HMI mapping | 244 of the 304 fixed enums map through existing `0x3FDC66`; 60 do not. The three retained data-subscription tables at `0x238ECD4`, `0x238DB3C`, `0x238E1D4` contain 281, 68 and 142 entries respectively and are joined to those mapped IDs. Statechart registrations and downstream graphs are not repeated or claimed complete. |
| Function-processor mirror | Native lookup `0x106D5E4` independently bounds `0x113634C` to 502 24-byte records. All IDs and wire sizes match the graphics table. All 502 lookups and two negative controls execute. Exactly 446 records have a graphics receive function and null function-processor receive function; the remaining 56 have the reverse orientation. This establishes the fixed directional descriptor contract, not receipt of arbitrary host packets. |

There are no unaccounted receive-function pointers **inside this table**. The table is not a receiver-wide command registry. Function-processor ROM descriptors are not evidence that every originating CAN/service producer is enabled in a particular boot.

No bytes were sent to a paired emulator or vehicle. The independently executed receive parsers stop **before** cache mutation and notification. Native callbacks read retained cache values and stop at the side distributor. No display rendering, transport admission, automatic scheduling or consumer reconstruction is inferred from those stops. The old empty-fallback finding remains limited to its retained observed boots, not every possible state.

## Working-path controls and content-looking records

Known CheckControl descriptor `0x62` resolves to receiver `0x1402F2`, interface `0x1F`/item 0, callback `0x146246`, external enum `0x89`, and existing HMI signal `0x4F`. This matches the previously demonstrated CheckControl route; it is a control for numbering/ownership, not another warning experiment.

Known profile descriptor `0xC2` still resolves to `0x13FC8E`. The function-processor producer at `0x10615C2` obtains interface `0x14`/item 0 and passes descriptor `0xC2` to `0x106D660`. The native sender selects the matched descriptor serializer, appends the status byte and reaches the existing IPC allocation/queue functions `0x107489C`, `0x10748F0`, `0x1074926`. This is static caller/contract evidence, reusing the existing profile execution rather than reopening destination-selector testing.

The largest new content-looking records are identifiable factory warping data, not an upload of artwork:

| Descriptor / bytes | Concrete chain | Classification evidence |
| --- | --- | --- |
| `0x165` / 64 | Interface 47/0 → callback `0x149922` → enum `0xD9` → HMI `0xE8` → registered `0x2CFBA2` | `HmiAggrWarping_HeaderCbk`; parses warping header parameters. |
| `0x166` / 732 | Interface 47/1 → callback `0x149B80` → enum `0xDA` → HMI `0xE9` → registered `0x2CFFB8` | `HmiAggrWarping_DistortionCbk`; reads dimensions/metadata and retains the supplied distortion-data portion. |
| `0x168` / 32 | Interface 47/3 → callback `0x149C26` → enum `0xDC` → HMI `0xE7` → registered `0x2CFEC6` | `HmiAggrWarping_ParameterSetCbk`; parses fixed signed parameter values. |
| `0x169` / 198 | Interface 47/4 → callback `0x149C78` → enum `0xDD` → HMI `0xEB` → registered `0x2CFF86` | `HmiAggrWarping_TruncationCbk`; retains its fixed truncation-data portion. |

Names are supported by their native diagnostic strings at `0x2D014C`, `0x2D0178`, `0x2D01C0`, `0x2D019C` and callback branches. Pointer retention in these callbacks is not bitmap/resource registration. No calibration or parameter change was executed. Their transitive warping-library graph is outside this bounded audit; no evidence ties their data to a custom image consumer.

## The 60 unmapped values are not silently discarded

Every non-no-op generated callback first calls `0x15C1A8`, then performs diagnostic comparison/logging via `0x1427B8`, and only later attempts the existing HMI mapping. Therefore a mapping miss alone does **not** close its other behavior.

The actual `0x15C1A8` switch includes explicit branches for enums `0x34`, `0x64`, `0xE8`, `0xEA`, `0xF3`, `0x10D`, `0x10E`, `0x123`, `0x12A`, `0x132`–`0x137`, `0x13A`, and `0x163`. These are this switch's namespace, not same-number HMI asset events. Several copy fixed typed records into the SOME/IP distributor queue; others handle timing, logging, coding-change notification or a mode byte. This branch classification is static, not a replay of the completed service validators.

Concrete unmapped example: descriptor `0x9B` (49 wire bytes) → receive `0x140FFA` → cache interface 53/0 → initialized callback `0x14A4B4` → enum `0xEA` → `0x15C364` → nonempty-record condition → `0x15BDAA` (`sipd_add_message`). `0x15BDAA` reads queue handle through `0xE75D04`; the retained snapshot contains `0x3A10E78`. It queues a fixed `0x74`-byte message through `0x139C90`. Native strings identify `msg_queue_someip_items` and the SOME/IP distributor; paired dequeue `0x15BDF2` uses the same handle through `0x139EC4`.

This resolves the side-path owner to a real initialized distributor queue. It does **not** establish that its downstream consumer owns artwork or selects a HUD surface. The queued-message consumer and all branch-specific destination effects were not executed in this audit. No external artwork experiment is justified solely by the queue pointer or an enum number.

## Decision and remaining scope

First-hop coverage is complete for the 502-record main/companion communication tables and all 446 main receive owners. It establishes typed factory data delivery, including mapped HMI inputs and a separate SOME/IP distribution path. It supplies no newly demonstrated stock external custom-artwork consumer and no full-area rendering result.

The remaining concrete analysis edge is the already identified SOME/IP distributor dequeue: `0x15BDF2`/queue `0xE75D04` for the actual typed `0xEA` record above, followed to its downstream registered recipient. This is a source-backed **analysis lead**, not yet a justified graphics experiment: a graphics consumer and host-side admission into the function-processor producer are both unestablished. It must be reconciled against the completed SOME/IP service census before execution; changing a descriptor or fabricating a recipient would not establish reachability.

No new executable 408×132 experiment is recommended from this result. Unknowns remain in the raw interprocessor receive/registration layer, the originating function-processor producers beyond the known control, downstream side-distributor recipients, and untraced HMI consumer graphs. They are not converted into universal absence, nor an invitation to repeat old selector/upload tests. The early-capture kit remains available and unchanged.

## Reproduction

From the repository, run the existing analysis Python:

```text
../analysis-venv/bin/python tools/v3_receiver_adapters_20261203.py --root ../.. --output NEW_PRIVATE_OUTPUT/native-inventory.json
```

The output parent must exist; the tool refuses to overwrite an existing evidence file. The output lists every descriptor, both firmware sides, exact parser, cache owner, callback, mapping and retained subscriber. Private focused disassembly and original exploratory inventory accompany it. No firmware/profile bytes are included in Git. No failed native case was bypassed; a preliminary callback-metadata field offset was corrected against native byte accesses before the accepted report. Original inputs, installed V1/V2 and V4 were not modified.
