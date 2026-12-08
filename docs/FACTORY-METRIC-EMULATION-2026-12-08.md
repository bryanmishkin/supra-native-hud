# Factory metric candidates: native firmware tests

Five additional factory-property paths were identified in the retained Supra head-unit image and exercised on 8 December 2026. The original ARM status parsers passed **1,238 cases** under Unicorn. Static analysis of the original constructor instructions, ELF relocations, vtable stores and registration calls connects each named property to its function ID.

This establishes executable parser contracts and constructor registration within this exact image. **Live publication on the reference car, physical units, calibration, field meaning and production HUD integration remain unverified.** The full native HMI, DSI delivery, receiver and DME were not run by these tests.

## Newly verified parser contracts

| Original property class | Vehicle function ID | Status payload consumed | Native cases | Remaining interpretation |
| --- | --- | --- | ---: | --- |
| `COilTemperature` | `CE8` | One unsigned byte | 259 | Temperature unit, scaling, sentinel meaning and live publication |
| `CEngineTemperature` | `CB8` | Two unsigned bytes | 516 | Meaning of each field, units/scales, sentinel meaning and live publication |
| `CTyrePressure` | `C02` | Four unsigned 16-bit values, big-endian wire order | 102 | Wheel order, pressure units/reference/scales, sentinel meaning and live publication |
| `CTyreTemperature` | `C09` | Four unsigned 16-bit values, big-endian wire order | 102 | Wheel order, temperature units/scales, sentinel meaning and live publication |
| `CBattery2` | `CD9` | One unsigned byte | 259 | Battery quantity or status meaning, units/scaling and live publication; voltage is not established |

These are factory **Vehicle property function IDs**, not DME UDS identifiers. They are discovery candidates for the existing factory-feed architecture. The tests do not authorize or perform a vehicle request and do not make these properties production-selectable.

Each 8-bit field was exercised through all 256 byte values. The 16-bit fields used boundaries, bit positions and byte-order controls. Truncated payloads were rejected without observer notification. Each complete accepted status produced the native successful return and two recorded notifications. All-ones values (`FF` or `FFFF`) were accepted by the parser, so parser acceptance cannot be treated as proof of a meaningful sensor reading. Extra bytes remained unread by this field parser; whole-message framing is a separate requirement.

## Exact execution boundary

The hash-pinned tool loads original ARM instruction pages. The HMI scalar validation routines execute; 16-bit scalar conversion uses the original imported `libhmibase` implementation. Modeled boundaries are limited to an in-memory `IHmiStream` byte callback, recording the property-validity flag, recording observer notifications and recording native parse errors. Inputs are synthetic and operation `0C` status decoding is the exercised path.

Constructor registration is a separate **static** claim. The tool checks the named ELF vtable's decoder entry, resolves its original GOT relocation, follows the native store into the Vehicle object's property member, and checks the actual registration instruction sequence for that same member. It does not execute a complete constructor or establish that a vehicle provider publishes the property.

| Input | SHA-256 |
| --- | --- |
| `HmiMain3D` | `fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935` |
| `libhmibase.so` | `14d7681c9aa012d91c6ae5192c1dbbdb0b2c1f293f38382383d9ebe485503bfa` |

The execution used Unicorn 2.1.4 and Capstone 5.0.7. Original input bytes are retained privately and unchanged. No receiver modification, head-unit installation or vehicle access occurred.

## Reproduce

The [verification tool](../tools/metric_inventory/verify_factory_metric_candidates.py) refuses different firmware identities and refuses to overwrite an existing report. It requires Python with Unicorn, Capstone and pyelftools, and the two original private files:

```sh
python tools/metric_inventory/verify_factory_metric_candidates.py \
  /absolute/path/to/HmiMain3D /absolute/path/to/libhmibase.so \
  --output /absolute/path/to/new-factory-metric-report.json
```

The [sanitized execution result](evidence/factory-metric-candidates-20261208.json) contains the original input hashes, tool hash, exact static registration evidence, case counts, modeled boundaries and remaining limitations. No firmware or private capture bytes are committed.

## Existing native decoder controls rerun

The existing `emulate_factory_sport_values.py`, `emulate_factory_sport_wire.py` and `emulate_factory_gear.py` tests also passed against these original inputs: 1,024 percentage-validity cases, 16 scale cases, 512 unit-label cases, 3,611 sport wire-parser cases and 257 factory-gear parser cases. These 5,420 case executions are existing-contract controls; the five candidate-property tests above are additional evidence.

The factory gear parser result does not supersede the later car evidence selecting DME `5940` as the manual-gear source. A native property accepting a byte is insufficient to establish useful selected-gear behavior on this manual Supra.
