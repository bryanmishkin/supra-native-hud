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

## Unit-selection path and prepared acquisition

The HMI sport activity reads power/torque unit enums from `CDevCarUnits` offsets0x60/0x64 using native getters0xd86284/0xd86294. Unit updates at0xd87360 read Vehicle+0x2b18, bound to function **0xC1F** at0x2478488. The power field uses getter0x24747d8 (property offset0x9c), mapping wire enum1→local0 and2→local1. Torque uses0x247479c (property offset0xa0), mapping1→0,2→1,3→2; other values preserve the current selection. These are observed numeric mappings; physical names are not inferred from their order.

Native label functions0xd8a424/0xd8a464 return:

| Local enum | Power text ID | Torque text ID |
|---|---|---|
| 0 | 0x20002e18 | 0x200060c0 |
| 1 | 0x20002e10 | 0x200060b0 |
| 2 | fallback | 0x200060b8 |

Other byte enum inputs return fallback0x200012d0. The extended native-value emulator passes512 label-selection cases as well as the previous1,024 percentage and16 scale cases. These IDs are not yet resolved to physical labels.

The captured `manifest_hmiMain.xml` identifies the factory resource `/opt/hmi/ID5/data/ro/j29/db/text.db`, MD5 `26abb207ca250fac689b2e31b2f4e959bb72dbdc`. No matching extracted text.db was found in workspace/Downloads. The full PSdZ archive contains packaged software; absence of a top-level text.db is not proof that its contents lack that resource. Resource/package inspection remains an offline avenue.

The existing raw probe now also accepts explicit `--read-sport-raw`. That mode cycles GETs for0xC7A,0xC7B,0xC1F,0xCD0, retaining the12-request ceiling, one-second minimum spacing,20-second duration,25-second watchdog, fresh registry gate and400-response ceiling. Logs are raw; `range_valid/raw` fields still apply only to0xCD1 and must not be interpreted for sport-property rows. Original `--read-torque-raw` behavior is preserved. The updated QNX executable builds and passes the captured-runtime static audit. It has not run on the vehicle. No SET, rendering, firmware change or V1 change was added.

## Unit labels resolved from the full package

The full archive's head-unit `swfl_00002720.bin.007_095_001` contains the j29 text database and `libhmizip.so`. `tools/resolve_factory_sport_labels.py` extracts those records and executes the original `nrv2d_decompress` routine in Unicorn, with bounded buffers/instruction count. Three language chunks decompress successfully to their declared lengths; the relevant English labels resolve to:

| Wire unit setting | Power | Torque |
|---|---|---|
| 1 | kW | Nm |
| 2 | factory horsepower (`hp`) | ft lb |
| 3 | unrecognized by traced power selection | kgm |

The same horsepower resource is `PS` in the German chunk and `pk` in the Dutch chunk. Do not silently choose SAE/mechanical horsepower conversion from this label alone. Reproducing the factory's percentage×scale numeric readout is distinct from claiming independently measured/calibrated engine or wheel output.

Evidence: package SHA256 `eb61b1b161d974b96da25e4b956b0d0e7ce4400d038e74205da5c319e625878a`; native decoder SHA256 `061dd4261fb41fcf0169af8db619bd5bc9c00cc2991f4b2a611c2235da826709`. The extracted database MD5 is `c31a5b72cb908bc82142a37ad8599218`, which differs from the manifest's `26abb207ca250fac689b2e31b2f4e959bb72dbdc`. This mismatch is recorded, not hidden: the packaged resource is not claimed byte-identical to the installed database. The matching resource IDs and multilingual labels establish the package's label mapping; live units/availability and physical calibration remain unverified.

The extraction is entirely offline. No package scripts were executed; only the bounded decompressor routine ran in emulation. The packaged HMI record is split/compressed and was not substituted for the pinned captured HMI used in prior tests. Next implementation work is decoding0xC1F and combining fresh, validated percentage/scale/unit inputs while retaining unavailable states.

## Current-unit wire decoder verified

The pinned HmiMain3D constructor binds Vehicle object+0x2b18 (function0xC1F) to `CNewCurrentUnitsStatusExt`: instruction0x247a4f4 references literal0x2479e0c, GOT offset0x5cd0 resolves to vtable0x39dadc8, whose Status decoder is0x24828e0. Its twelve byte fields have maxima255,31,3,3,7,7,3,7,3,15,15,15. Power and torque unit enums are wire bytes9 and10 (zero-based). Native execution covers every byte value at every position plus all short lengths:3,084 new cases,3,611 total with the preceding sport-property cases.

`factory_sport_values.hpp` now decodes this property separately. It enforces exact length, identity, opcode and field ranges; accepted wire enums are further restricted to recognized power1/2 and torque1/2/3 before being usable as display units. Matched malformed/error messages invalidate the record. Unit parser boundary, malformed-length, independent enum and source-identity tests pass with AddressSanitizer/UndefinedBehaviorSanitizer. No worker or V1 telemetry behavior changed.

Next integration is fresh percentage × scale composition with consistent units; factory hp/PS convention and actual car availability are not yet calibrated. Private native report: `outputs/v2-torque-consumer-2026-12-01/native-sport-wire-units.json`.

## Factory readout composition

`src/factory_sport_readings.hpp` combines the three decoded factory properties into values in the selected factory units. Power uses scale codeB; torque uses codeA. The native scale table is reproduced, including torque code14=40 and unknown power14/15 or torque15 becoming unavailable instead of retaining an old scale. This reproduces the normalized factory readout; it does not establish engine-output calibration or the hp/PS convention.

The aggregator requires units, then scale, then percentage. Unit changes or invalid unit payloads invalidate scale and values; scale changes (including uninterpreted metadata) invalidate values. Identical configuration heartbeats preserve fresh readings. Percentage age is limited to300 ms; configuration age to5 seconds, an explicit conservative policy awaiting car validation. Monotonic receipt-time reversal and explicit reset clear all state. Unknown units/percentages invalidate each corresponding field independently.

Sanitizer tests cover25,856 combinations of both scale codes and all valid percentage levels, independent unavailable fields, order, unit transitions, scale transitions, exact freshness boundaries, configuration expiry, matched errors and time reversal. This module is not yet connected to the native worker. Next: replay factory-format messages through the aggregator into the renderer and verify external receiver output/cleanup. V1 and receiver firmware remain unchanged.
