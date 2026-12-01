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
