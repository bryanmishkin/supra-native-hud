# Ethanol sensor telemetry access — 30 November 2026

## Finding

The 30 November parked DME capture does **not** support reading ethanol percentage through the standard OBD Mode 01 PID `0x52`. The ordered support bitmaps cover PIDs through `0xA0`; the decoded supported-PID inventory omits `0x52`. The capture tool correctly did not issue the unsupported PID request. SAE J1979 defines PID `0x52` as alcohol fuel percentage, including ethanol blends ([SAE J1979, Table B63](https://www.autonerdz.com/yabbfiles/Attachments/1979v3.pdf#page=146)).

This rules out the generic OBD PID path on the observed DME response. It does **not** prove the physical sensor cannot supply a reading through another interface.

## What is and is not known

- The Supra's ordinary DME path was reached through diagnostic gateway TCP port 6801.
- The captured DME supports the standard PIDs used for RPM, coolant, road speed, oil temperature, module voltage, and barometric pressure.
- No ethanol PID was advertised. No manufacturer-specific DID for ethanol percentage has been validated on this car.
- The receiver firmware is not the engine ECU firmware. No end-to-end ethanol sensor producer/consumer path has been established in the recovered head-unit or HUD receiver binaries.
- The app has validated access to selected factory signals through DSI/MOST and diagnostic gateway reads, but the project has not established a raw CAN-frame subscription path from the head unit or captured the ethanol sensor's CAN ID/payload.
- The sensor's manufacturer, controller, wiring, and connection point are not recorded in this project. If it is wired to an aftermarket flex-fuel controller or an analog/CAN input rather than the DME, access depends on that device's output interface and protocol.

## Safe next step

Identify the sensor/controller model and where its output is connected. If it broadcasts CAN, identify the physical bus and use a passive capture to determine the transmit ID and payload; add a receive-only decoder only after the ID, byte layout, scale, units, and update cadence are documented. Do not transmit guessed CAN frames or configure an unknown controller. If the ECU instead exposes a documented manufacturer DID or the controller exposes serial output, prepare a bounded read-only capture for that interface. Do not scan arbitrary DIDs, change diagnostic sessions, or infer ethanol content from an unrelated fuel-trim/pressure signal. Correlate any verified path against the controller's own ethanol display while parked and retain raw samples, timestamps, and calibration.

## Evidence

- Private live support capture: `dme-supported-telemetry.json`, SHA-256 `621b6d3a045104be629082bd932e898f4799732aac716e2c84d8cbf906358b2e`.
- Its support-page replies are `41 00 BE 3E A8 13`, `41 20 A0 07 B0 11`, `41 40 FE D0 84 11`, `41 60 63 00 00 01`, `41 80 00 04 20 0D`, and `41 A0 04 00 00 00`.
- The corresponding captured support inventory omits PID `0x52`; the reader did not query it.
- Full parked results: [PARKED-CAR-RESULTS-2026-11-30.md](PARKED-CAR-RESULTS-2026-11-30.md).
