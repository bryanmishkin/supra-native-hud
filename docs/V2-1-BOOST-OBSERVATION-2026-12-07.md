# Connected drive and brief ENET-unplug observation

After [Saturday preservation](V2-1-SATURDAY-LOGS-2026-12-07.md) and the [parked gear check](V2-1-MANUAL-GEAR-VERIFIED-2026-12-07.md), the owner offered a short normal drive to capture boost. Existing installed logs were copied continuously to the Mac; no new target recorder, diagnostic poller or application change was introduced.

## Collection and drive result

Mac collector was confirmed ready before the drive:7 December10:28:24 America/Chicago. It was bounded to six minutes, a256MiB compressed local-output budget and512MiB local free-space reserve. It stored original stdout/stderr by SHA256 with reversible gzip, recorded every read/time/outcome, and stopped on the owner's return at10:30:57. Actual runtime153.74s,74 rounds/888 reads,330 unique payloads and9906972stored bytes. Every snapshot payload was later verified by decompression, length and SHA256. One acceptance-file read timed out after5s; it is retained explicitly. Snapshots are not atomic, and a source rotation between reads can lose data; this is not a lossless packet capture.

Owner reported a quick drive with numeric boost and no observed dashes. Exact road start/end moments were not marked. Restricting analysis to native frame times between the first/last display-journal read anchors1175764–1327609ms gives:

- 1478 distinct frame records across151.845s;1476 have valid visible boost and2 report unavailable boost.
- Recorded valid PSI range−0.013597 to5.323338. This is the software value, not independent sensor calibration.
- Absolute-pressure4205 `response_late` at1222710ms, recovered at1222804ms; a second4205 read-header deadline at1256932ms, recovered at1256968ms.
- Unavailable frame timestamps1222800 and1256968 coincide with those brief failures. No uploaded screenshot/video confirms whether each frame was perceptible. The owner did not notice dashes.

These establish brief diagnostic timing failures and recovery during the connected observation. They **do not explain Saturday's ride-long unavailable boost**, whose pressure history did not survive. The installed shared100ms pressure-pair deadline and invalid-result clearing provide concrete offline timing leads. Do not change deadline, stale policy or arbitration based only on a proposed explanation.

## Cable question and controlled observation

Source `tools/supra_resident.cpp` supplies local160.48.199.119 and gateway160.48.199.16; `src/pressure_reader.inc` reads DME12 pressure DIDs4205/4201 on TCP6801. The worker runs on the head unit and does not obtain boost through a Mac relay. That does not alone establish independence from physical diagnostic-link activation.

After parking, the owner was asked to unplug ENET **at the car** for about15s, watch boost/row, then reconnect. Owner reported **boost stayed numeric and the row stayed visible**. Exact cable-event times/duration were not independently instrumented. Before-read time10:31:35 and post-reconnection read10:33:11 bracket the observation.

The first attempt to reuse the disconnected SSH master failed; it and stderr remain original evidence. The same known-host session was reopened normally, without another utility action, navigation change or target restart. Post-check logs establish945 newly accepted pressure pairs,949 visible frame records and **zero unavailable frames** across the bracketed interval. Maximum gap between accepted pairs203ms. One transient pressure failure is present; no worker restart. Latest pressure times advance and the same worker start3 remains available/nonquarantined. Numeric display was not simply a stale frozen last value.

Conclusion: **brief cable removal did not reproduce immediate boost loss in this parked test**. A sustained disconnected drive, later gateway power transition or intermittent fault is not excluded. Neither software topology nor this finite observation justifies universal cable independence.

## Completion and evidence

Owner returned inside. No further car operation is needed for this collection. V2.1, firmware/startup, V1/V2 rollback and V4 remain unchanged. No MOST capture was attempted; its startup draft stays rejected.

Private roots: `outputs/boost-drive-20261207/` and `outputs/boost-cable-check-20261207/`. Preserve first snapshots, the timeout/SSH failure, owner observations, exact source, per-read records and complete local analysis. [Private verified recovery](V2-1-CAR-EVIDENCE-BACKUP-2026-12-07.md) accompanies the separate Saturday bundle. Raw logs/identifiers remain outside Git.
