# Receiver side-queue recipient: bounded closure

[Verified source and private evidence recovery](V3-RECEIVER-QUEUE-BACKUP-2026-12-03.md).

The remaining queue-recipient lead is resolved to the existing factory services. Descriptor `0x9B` supplies **check-control text to B011**, not a bitmap or a new drawing service. Original native code selects all 11 distinct queue callbacks; two text records replace the same native text-cache slot in the disclosed fixture. No external custom-artwork admission, display geometry or full 408×132 result is claimed.

This follows the [502-descriptor adapter audit](V3-RECEIVER-ADAPTERS-2026-12-03.md), starting from clean checkpoint `eedc79b85345ebad9af9d3288f24cb3608f7037f`. It does not repeat the completed service validators, converter census, statechart or TestBmp experiments. Startup-capture engineering remains paused.

## Actual worker and owners

The corrected direct-call scan finds one dequeue caller: `0x15CDE8 → 0x15BDF2`. The worker first executes three original constructor paths, then passes their results to dispatcher `0x419008` at `0x15CDF6`:

| Constructor path | Existing service object | Native adapter class / vtable | Registration field |
| --- | --- | --- | --- |
| `0x416AD2 → 0x416A8E` | `0xEC9FE0`, B005 | `KombiInterfaceServerFacade`, `0xC10304` | service `+0x59A64` |
| `0x417874 → 0x4176AC` | `0xEB33D0`, B011 | `KombiInterfaceServerFacade_2`, `0xC105F4` | service `+0x16C0C` |
| `0x4161B0 → 0x41618C` | `0xE94C70`, B00A | `ConsumptionHistoryInterfaceServerFacade`, `0xC0FF94` | service `+0xA5D4` |

Class names come from the original type metadata; constructor stores and registration setters establish their relationships. These are constructors, not getters. The native worker slice `0x15CDCE..0x15CDE6` executes all three constructors, subordinate cache initialization and service registration in an isolated memory copy. Only allocation and OS mutex creation are modeled. Original constructor bodies, vtables, service objects and the retained platform getter are used. No permissive replacement class is supplied.

B005 remains the compiled alternative, not a newly advertised Supra service. The retained mode byte `0xE75E10` is **2**; the actual dispatcher/callback selects B011. This agrees with the [completed service census](V3-TRACK-C-CLOSURE-2026-12-02.md).

### Physical snapshot limitation

The saved `normal-ram.bin` is explicitly a **physical** dump. Its three service fields contain `0x3A1F7B8`, `0x3D13F10`, `0x3B12ED0`; reading those addresses as a linear virtual dump yields zero headers. Similar-looking objects at addresses 64 KiB higher were found during inspection, but **were not substituted**. That offset is not a proven virtual-to-physical translation.

The accepted fixture therefore reconstructs the native worker's adapters through their original constructors, with disclosed private allocations. It does not claim to restore or execute the saved heap instances, prove current vehicle initialization, or resolve the dump's heap translation. Prior first-hop static/cache evidence is reused within its own scope; the zero headers are not evidence of absent services.

## Complete finite queue table

Dispatcher `0x419008` searches exactly 16 entries of 16 bytes at `0xC10774`. There are **11 unique enum values**; five later entries duplicate earlier values. The native loop stops on the first matching enum. Every unique selection executes with the retained mode 2 and the constructor-produced owners; an unknown enum returns unhandled.

| Queue enum | Input descriptor / wire bytes | Selected callback | Concrete destination and static effect |
| --- | --- | --- | --- |
| `0xE8` | `0x9D` / 85 | `0x41919E` | B011 cached message-ID list via `0x419C70`; then existing message-list notification builder. |
| `0xEA` | `0x9B` / 49 | `0x419116` | B011 message ID, state and text through `0x41787A → 0x419D02`. Executed below. |
| `0x10E` | `0x1E2` / 8 | `0x41914A` | B011 fixed ten-byte item cache via `0x419486`, bounded index below 32, and existing status update. |
| `0x10D` | `0x1E3` / 48 | `0x4191DA` | B011 ID/text cache via the same `0x419D02`; existing list notification. |
| `0x64` | `0xCA` / 1 | `0x41921E` | B011 bounded language/value change via `0x418664`, refreshing existing message builders. |
| `0x12A` | `0x1E8` / 4 | `0x419436` | Native `BX LR`; no consumer effect in this callback. |
| `0x123` | `0x1E5` / 53 | `0x41925C` | B00A consumption-history typed fields, ten fixed entries, existing setter `0x415FE4` and notification `0x423958`. |
| `0x132` | `0x1A0` / 3 | `0x41924A` | B00A three-byte typed value via `0x416244/0x4160A6`. |
| `0x134` | `0x1A2` / 3 | `0x419250` | B00A enum/16-bit value via `0x41626E/0x4160B8`. |
| `0x133` | `0x1A1` / 3 | `0x419256` | B00A enum/16-bit value via `0x416294/0x4160C8`. |
| `0x163` | `0x1F5` / 1 | `0x419336` | Existing SOME/IP sleep/wake transitions `0x15C444/0x15C4A4`, not a resource-bearing request. No service transition executed. |

Selection into every callback is executed. The other callback bodies are classified from their typed accesses, native calls and existing service evidence; this is not an assertion that every notification or downstream subscriber was executed. `queue-descriptor-join.json` preserves the join to the previous native inventory. No enum/table ID is treated as an external host command.

## Native text path and controls

The accepted implementation is [tools/v3_receiver_queue_20261203.py](../tools/v3_receiver_queue_20261203.py). Private result: `outputs/v3-receiver-queue-2026-12-03/native-run-02.json`.

For each of two clearly labeled synthetic text records:

1. Original producer `0x15C364` constructs the `0xEA` record and calls `0x15BDAA`.
2. Native queue wrapper reaches OS send `0x139C90` with the retained queue handle, length `0x74` and timeout `0x32`. The fixture preserves all 116 bytes, including the scratch-stack tail; only the enum and 50-byte typed payload are meaningful here.
3. Original dequeue `0x15BDF2` reaches OS receive `0x139EC4`. The disclosed queue model transfers exactly those bytes. This is not execution of the OS queue or automatic thread scheduling.
4. Dispatcher `0x419008` calls `0x419116`, which reads the original platform value and selects `0x41787A` on the constructor-produced B011 owner.
5. Native text handling `0x419D02` performs slot search, length validation and copy. Both distinguishable records replace the same entry in the 45-slot, 48-byte-per-slot cache.
6. Execution stops at the original notification builder `0x4178A0`. Subscriber delivery, factory message resolution and visible rendering are not claimed.

Negative controls: zero message ID produces no queue record; unknown enum is unhandled; empty modeled queue produces the native unavailable result; a 46-byte string reaches the original overlength rejection branch and preserves the previous text. The overlength run stops before logging/unlock/error return; no rejection is bypassed or reported as success. Code-copy and original-input hashes remain unchanged. Existing evidence filenames cannot be overwritten, verified separately.

Reproduce with the existing analysis environment, an existing private output directory and a new filename:

```text
../analysis-venv/bin/python tools/v3_receiver_queue_20261203.py --root ../.. --output NEW_PRIVATE_OUTPUT/native-run.json
```

The two hash-pinned inputs are the original `5ffc-49800000.bin` and `normal-ram.bin` documented in the preceding adapter report. All exploratory readouts, the first passing run, final controls and source provenance are retained privately. Firmware and snapshot bytes stay outside Git.

## Decision

The concrete `0x9B → 0xEA → SOME/IP queue` lead is **closed as a newly discovered artwork interface**: its actual recipient is the previously audited B011 check-control text facade. The complete finite queue table adds factory message data, consumption-history data, a no-op and service sleep/wake handling. It supplies no new resource admission, graphics ownership or HUD selection contract.

No new paired-emulator graphics experiment is justified by this result. This is not receiver-wide or universal impossibility. Physical heap translation, automatic queue scheduling and all downstream subscriber graphs are outside this execution scope; none currently supplies a distinct ingress/owner/custom-graphics-consumer chain.

Track A remains [partial](V3-REGISTRY-QUERY-2026-12-03.md). The earlier interrupted native query fixture was not rerun or bypassed. A correlated current-state query could answer which registrations exist at that time, but ordinary-client admission and fresh unchanged-state reply correlation are still unproved. It would not reconstruct transient startup history or establish a compatible drawing consumer by itself.

V1/V2, V4, the early-capture kit, original firmware and the car are unchanged. No vehicle access, deployment, service restart or startup change occurred.
