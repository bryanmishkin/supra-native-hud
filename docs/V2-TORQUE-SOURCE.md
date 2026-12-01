# Factory torque candidate — offline source evidence

The captured reference head-unit HMI binds `CPxyVehicle::CActualValueTorque2` to Vehicle function `0x0CD1`, adjacent to the already-used `EngineSpeed2` function `0x0CD0`. This identifies a concrete factory property for further torque-input work. It does not establish physical units, scale, offset, torque semantics, or a working live feed.

`tools/trace_factory_torque_source.py` pins the captured HMI SHA256, checks the named vtable and its relocation, connects the constructor's object offset to the function-binding call, and records the native Status decoder. The decoder shares the unsigned scalar reader used by EngineSpeed2 and accepts raw counts0..4095. Reference SHA256: `fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935`. The receiver firmware is not involved or modified by this read-only file inspection.

The new `FactoryTorqueRaw` type deliberately stores counts, not Nm or lb-ft. Its parser requires the correct provider, client destination, Vehicle block/instance, function, normal-message classification, Status opcode, two-byte payload and the native range. Error/malformed matching messages invalidate the prior reading; unrelated traffic cannot overwrite it. Range acceptance is not proof that every count has a usable physical meaning. No torque or HP field in the worker is enabled by this change.

The parser passes address/undefined-behavior sanitizer tests for matching/foreign sources, destinations/functions, error opcodes, short/extra/null payloads and raw-range boundaries. Big-endian framing is based on the shared scalar-reader path and the already-established RPM framing; actual torque packets remain to be observed.

## Bounded read-only probe

`tools/factory_torque_probe.cpp` uses the existing DSI client transport and current registry check. It requires explicit `--read-torque-raw`, runs20 seconds with a25-second watchdog, and sends at most12 GET requests, alternating torque and RPM, at most one request per second. It logs raw Status/error payloads and range checks, with no SET, drawing, diagnostic ECU, coding or firmware operation. Requests are callback-driven, so the ceiling is not a promise of12 requests on a silent service. RPM rows have no torque-range interpretation; use the function field to distinguish them.

The separate QNX ARM binary builds through `environment/build-factory-torque-probe.sh` and passes the captured-runtime static dependency/symbol audit. It has not been executed on the car, staged there or integrated into V1. V1 and the performance worker are unchanged by this increment.

Reproduce the static evidence from the workspace root:

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/trace_factory_torque_source.py \
 outputs/continuous-live-2026-11-16/HmiMain3D \
 --output outputs/NEW-torque-binding.json
```

Next offline work is the physical-unit conversion and consumer path in the head unit. Actual availability/cadence and physical correlation require evidence, not a guessed scale or arbitrary assignment to HP. The current performance HUD continues to show dashes for unvalidated inputs.

## Factory sport-display alternative — native execution

A separate consumer path now gives two additional concrete factory properties to trace. `CDevCarInstrumentsOfSport` uses Vehicle object `+0x37a4`, bound to function **0xC7B** at `0x2478644`, for two percentage getters. The native getters `0xf51128` and `0xf51184` accept 0..100 and return 255 for unavailable/out-of-range input. The UI at `0x9e88c0` rejects 255 and multiplies by 0.01 before setting `current_value_power` / `current_value_torque`. The interface table at `0x2e8f36c` places the power thunk `0xf5117c` at slot0x14 and torque thunk `0xf51120` at slot0x18; their property byte offsets are0x79 and0x78 respectively. These are normalized display values, not physical torque counts from0xCD1.

Scale metadata comes from Vehicle `+0x3718`, bound to **0xC7A** at `0x2478630`. Native function `0xf508a0` converts scale codes into two stored scale values at device offsets0x78/0x7c: codes0..11 map to80×(code+1); code12 maps to120; code13 maps to200. Code14 changes only the second scale to40; unsupported codes preserve the previous value. Physical units and their mapping to the display's selected unit system remain unverified.

`tools/emulate_factory_sport_values.py` executes these unmodified native HMI functions in Unicorn. It passes **1,024 percentage cases** (all byte values for both getters with valid/invalid property state) and **16 paired scale-code cases**. Vehicle storage, validity and scale getter results are explicit fixtures; the unavailable-property helper performs no external I/O. This is isolated native execution, not a full live HMI boot, receiver-rendering proof, or verified wire decoder. The first scale assertion exposed a reversed special-code hypothesis; reading the native jump table corrected code13/14 before the passing run.

```sh
work/analysis-venv/bin/python work/supra-native-hud/tools/emulate_factory_sport_values.py  outputs/continuous-live-2026-11-16/HmiMain3D  --output outputs/NEW-native-sport-values.json
```

Next: establish0xC7A/0xC7B wire decoding and unit selection before composing physical performance values. No live fields are enabled by this evidence, and no worker, V1 or receiver image was changed.

## Sport-property wire decoding — native execution

The constructor/GOT mapping identifies `CVehicleDynamicEngine` (vtable0x39da798, Status handler0x2463518) at Vehicle+0x37a4 /0xC7B and `CVehicleDynamicEngineScaling` (vtable0x39da7e0, Status handler0x24839a0) at Vehicle+0x3718 /0xC7A.

- 0xC7B consumes two bytes: torque percentage, then power percentage. Native property parsing accepts every byte; the previously executed consumer marks values above100 unavailable independently.
- 0xC7A consumes eight bytes: two scale codes0..15, two unrestricted byte fields, and two big-endian16-bit fields. The remaining fields' semantics are not yet established.

`tools/emulate_factory_sport_wire.py` executes both original Status handlers, their native range readers, and the captured libhmibase native UInt16 conversion. Only the in-memory stream callback, validity/notification plumbing and error recording are fixtures. All527 cases pass: varied percentage bytes, short payloads, distinct metadata values/endian order and rejected scale codes. Both HMI and library hashes are pinned. This does not verify outer transport routing, live availability or physical units.

`src/factory_sport_values.hpp` adds a separate decoder with strict provider/destination/block/instance/function checks, exact payload lengths, independent percentage validity and raw metadata storage. Matching errors/malformed frames invalidate the affected property; unrelated frames leave it unchanged. Exact-length checks are intentionally stricter than the native incremental reader; trailing-byte compatibility is not claimed. The decoder is not wired into V1 or the V2 worker and does not manufacture HP or physical torque.

Sanitizer tests in `tests/test_factory_sport_values.cpp` pass all65,536 percentage pairs plus malformed and unrelated-message checks. Native evidence is in the private sport-wire archive. Next work remains metadata semantics/unit selection and bounded acquisition, using these verified parsers.
