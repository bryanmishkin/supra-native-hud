# Supra HUD metric inventory

As of 8 December 2026. Baseline: public 2.0.0, internal V2.3. This report and its data files are offline research and a feature specification. No vehicle state or released runtime was changed.

## Finding

**Ten distinct practical metrics have documented reference-car readings. Five are already displayed by the released HUD; five additional values have positive parked diagnostic samples.** The recorded support bitmap advertises 47 non-bitmap standard PID entries, including six individually sampled requests. The other 41 have not been individually validated in the inspected evidence.

The full manufacturer reference includes 3,443 model-specific rows across four SGBD families and 1,858 distinct DID numbers. DME8ff_r contributes 1,801 rows declaring service 22; the upstream builder excludes 12 parameterized/mixed-service records and retains 1,789 parameter-free identifiers. These are source definitions, not a claim of availability on this Supra.

The complete private workbook also contains all manufacturer reference rows. This repository contains the interpreted inventory and attributed discovery candidates, not the full upstream BMW tables.

## Scope and evidence

The complete standard list is reconstructed from support replies published in the pinned project report. The original private JSON and packets were not reopened. We independently decoded those reply excerpts and the six individual sample replies. All current behavior is attributed to exact dated project evidence.

The manufacturer families have not been fully matched to the installed DME software identity. Replies, sensor meaning, scaling, validity, cadence, and HUD integration remain separate qualification steps. A familiar name or a Supra-named public file is insufficient evidence.

## Documented metrics

| Metric | Source | Evidence | Current integration |
| --- | --- | --- | --- |
| Engine RPM | factory DSI/MOST Vehicle05/00/CD0 EngineSpeed2 | Live displayed on reference Supra | Released fixed metric; selector not built |
| Boost pressure | DME12 UDS22 DID4205 and4201 via existing internal gateway client | Live displayed on reference Supra | Released fixed metric; selector not built |
| Factory sport power | DSI/MOST05/00/C7B powerpercentage with C7A scale andC1F units | Live displayed on reference Supra | Released fixed metric; selector not built |
| Factory sport torque | DSI/MOST05/00/C7B torquepercentage with C7A scale andC1F units | Live displayed on reference Supra | Released fixed metric; selector not built |
| Actual selected manual gear | DME12 UDS22 DID5940; serialized with pressure through one async diagnostic owner | Live displayed on reference Supra | Released fixed metric; selector not built |
| Engine coolant temperature | 01 05 | Positive parked read | Capture only; not integrated into HUD |
| Road speed | 01 0D | Positive parked read | Capture only; not integrated into HUD |
| Engine oil temperature | 01 5C | Positive parked read | Capture only; not integrated into HUD |
| Control-module supply voltage | 01 42 | Positive parked read | Capture only; not integrated into HUD |
| Barometric pressure | 01 33 | Positive parked read | Capture only; not integrated into HUD |

The boost implementation also already reads the two underlying absolute/ambient pressure components. A separate raw-pressure display is possible as an integration candidate; the physical location and calibration of the absolute-pressure source must retain the existing limitations. The ambient quantity overlaps the separately sampled barometric metric.

Sources: [current status](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/APP-STATUS.md), [six positive ordinary reads](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/docs/PARKED-BASELINE-RESULT-2026-11-30.md), [pressure/gear and evidence links](../data/telemetry/reference-inventory-2026-12-08.json).

## Complete advertised standard PID list

Every row below is advertised by the recorded reference-car support map. “Read” means an individual positive parked sample was documented. “Advertised” means only the support bit is established. Individual sensor fields inside compound PIDs still need their payload-level support checks.

| PID | Quantity / request | Units | Evidence |
| --- | --- | --- | --- |
| `01` | MIL, DTC count and readiness since reset | states/count | Advertised |
| `03` | Fuel-system operating status | states | Advertised |
| `04` | Calculated engine load | % | Advertised |
| `05` | Engine coolant temperature | degC | Read |
| `06` | Short-term fuel trim, bank 1 | % | Advertised |
| `07` | Long-term fuel trim, bank 1 | % | Advertised |
| `0B` | Intake manifold absolute pressure | kPa absolute | Advertised |
| `0C` | Engine RPM | rpm | Read |
| `0D` | Road speed | km/h | Read |
| `0E` | Ignition timing advance | degrees | Advertised |
| `0F` | Intake air temperature | degC | Advertised |
| `11` | Absolute throttle position | % | Advertised |
| `13` | Oxygen-sensor presence bitmap | flags | Advertised |
| `15` | Bank 1 sensor 2 oxygen voltage and associated trim | V / % | Advertised |
| `1C` | OBD compliance standard | enum | Advertised |
| `1F` | Engine run time since start | s | Advertised |
| `21` | Distance with malfunction lamp active | km | Advertised |
| `23` | Fuel-rail pressure | kPa | Advertised |
| `2E` | Commanded evaporative purge | % | Advertised |
| `2F` | Fuel-tank level | % | Advertised |
| `30` | Warm-ups since trouble codes cleared | count | Advertised |
| `31` | Distance since trouble codes cleared | km | Advertised |
| `33` | Barometric pressure | kPa | Read |
| `34` | Bank 1 sensor 1 lambda and oxygen-sensor current | lambda / mA | Advertised |
| `3C` | Catalyst temperature, bank 1 sensor 1 | degC | Advertised |
| `41` | Readiness status for this drive cycle | flags | Advertised |
| `42` | Control-module supply voltage | V | Read |
| `43` | Absolute engine load | % | Advertised |
| `44` | Commanded equivalence ratio | ratio | Advertised |
| `45` | Relative throttle position | % | Advertised |
| `46` | Ambient air temperature | degC | Advertised |
| `47` | Absolute throttle position B | % | Advertised |
| `49` | Accelerator pedal position D | % | Advertised |
| `4A` | Accelerator pedal position E | % | Advertised |
| `4C` | Commanded throttle actuator | % | Advertised |
| `51` | Fuel-type classification | enum | Advertised |
| `56` | Long-term secondary oxygen-sensor fuel trim, bank 1 | % | Advertised |
| `5C` | Engine oil temperature | degC | Read |
| `62` | Actual engine torque as percent of reference | % | Advertised |
| `63` | Engine reference torque | Nm | Advertised |
| `67` | Extended coolant temperatures | degC | Advertised |
| `68` | Extended intake-air temperatures | degC | Advertised |
| `8E` | Engine friction torque as percent of reference | % | Advertised |
| `93` | Cumulative engine hours with continuous malfunction indicator active | h | Advertised |
| `9D` | Engine and vehicle fuel mass-flow rates | g/s | Advertised |
| `9E` | Engine exhaust mass-flow rate | kg/h | Advertised |
| `A6` | Odometer | km | Advertised |

Support source: [recorded response map](https://github.com/bryanmishkin/supra-native-hud/blob/836c0a41bceab53ba9e55597db32dd5962dc2358/docs/ETHANOL-SENSOR-ACCESS-2026-11-30.md). Definition cross-check: [OBDb SAEJ1979](https://github.com/OBDb/SAEJ1979/blob/1abdef6ae0c1b9134c8f2a10911a9daa1354649d/signalsets/v3/default.json). The JSON preserves raw reference field metadata, including bit positions and source sentinel/format flags. The readable formulas are non-executable summaries, not approved production decoders.

## Manufacturer and other-module candidates

The interpreted catalog includes 98 named DME candidates, all 31 iDriveDeck menu metrics plus five related worker entries, and all 599 OBDb source field rows across Supra, Z4, and 3-Series profiles. Overlaps, exclusions, debug flags, model filters, and conflicting decoders remain explicit. The 733 source candidate rows are not 733 unique or working metrics.

Priority categories for further qualification:

- Oil pressure and oil level; intake, charge, coolant outlet, fuel, and controller temperatures.
- Lambda, rail/low-pressure fuel readings and targets, ethanol candidate, fuel flow and tank data.
- Per-cylinder timing, knock signals, misfire counters and rough-running values.
- Boost target/error, wastegate position/duty, throttle and pedal positions, clutch status.
- Tire pressure/temperature, wheel speeds, brake pressure, steering data, battery current/SOC, range and trip data.

Direct alcohol/ethanol candidate `22 55 0D` is present in the DME8ff_r reference and has not been queried or validated on the reference car. Standard ethanol PID `52` was not advertised. No ethanol sensor/controller is established as integrated in the current released app.

## Conflicts and exclusions that change implementation

- DID `5822`: public oil-temperature scales disagree (`raw - 48` versus `raw - 60`).
- DID `4300`: DME families disagree about one-byte versus two-byte encoding and scaling.
- DID `40CB`: one public BMW interpretation labels a byte as ethanol; the inspected DME8ff_r structure is generator/electrical data and has no ethanol field. Do not accept that interpretation for this target.
- Tire blocks `DC98` through `DC9B`: profile variants differ in byte order, sign, and Celsius/Fahrenheit handling.
- DID `586F`: signedness and pressure reference must be established. Do not silently subtract ambient or call it gauge pressure.
- AFR is fuel dependent. A gasoline-equivalent calculation `lambda * 14.7` is not a blend-independent measurement.
- Automatic/DCT, AWD, electric-drivetrain and rear-door definitions are excluded from the reference manual Supra shortlist. Tune-specific monitor requests are not ordinary read-only DID commands.

Standard PIDs `08`, `09`, `10`, `52`, `5E`, and `A4` are absent from the recorded map. This excludes those particular advertised standard routes; it does not prove that bank-specific, airflow, fuel-rate, ethanol, or gear information is impossible through another valid source.

## Next feature: user-selectable metrics

The full design is in [Configurable HUD metrics](CONFIGURABLE-HUD-METRICS.md). It defines five assignable logical positions, native selection, units, Off and Reset defaults, atomic saved configuration, type-aware layout fitting, explicit missing-data states, and one shared diagnostic scheduler. RPM remains an acquisition dependency for the tach and shift light even if its numeric slot is reassigned.

First qualify slot selection using the five released metrics, then integrate the five additional sampled values and promote further candidates after their source and update behavior are validated. This is a development sequence, not a hard limit on the catalog.

## Remaining evidence and prepared work

The [qualification manifest](../data/telemetry/qualification-manifest-2026-12-08.json) enumerates the 41 advertised but individually unsampled Mode01 requests. It is an offline review artifact and contains no transport or auto-run action. Manufacturer candidates are excluded from that request set until exact controller/definition requirements are resolved.

A future authorized car session is required to establish the remaining live availability. It should use the existing diagnostic owner, preserve original replies and timestamps, and test compound response support bits. No arbitrary DID sweep or new session/unlock is implied by this inventory.

## Data and reproducibility

- [Interpreted catalog JSON](../data/telemetry/reference-inventory-2026-12-08.json)
- [All 47 standard PID entries as CSV](../data/telemetry/standard-pids-2026-12-08.csv)
- [Qualification manifest](../data/telemetry/qualification-manifest-2026-12-08.json)
- `python3 tools/metric_inventory/validate_inventory.py` verifies the support-map accounting, six sample decodes, default metric references, and conservative eligibility flags.

Attribution: standard and cross-model OBDb definitions are from the pinned source URLs in the JSON and identified by their source as CC BY-SA 4.0. Attribution and license apply to the adapted reference portions. iDriveDeck and SGBD references are credited per row. No upstream implementation, proprietary firmware, raw private capture archive, or full BMW definition table is included here.
