# Original Supra factory metric replies —9December2026

**The Supra's existing factory diagnostic service returned the known DME identity, pressure pair, neutral gear and all five added metrics.** This was one short parked, ENET-connected read-only probe. It establishes actual service/response compatibility, not just an advertised registry entry. It does not measure a cable-free cold start or physical display latency.

## Original evidence and results

Before any HUD stop or new diagnostic work,196 read-only commands preserved9,263,772 bytes of surviving outputs, including current/previous journals, bounded boost/trip/fault logs, settings and health evidence. These are surviving records, not a guarantee of complete historical trips. Exact installed worker/supervisor/menu and advancing heartbeat/RPM passed the existing checks.

The separate probe worker `1212382344d13391336bb7a0167dbfa55b3937e130d3777704bcfcc44360c166` passed both target self-checks. The installed owner then stopped cleanly. The probe resolved the current provider, verified the private original68-byte DME identity, and made only the fixed allowed reads. All optional PIDs were advertised by their returned support pages. No settings, installed files, startup configuration, coding or firmware changed.

| Reading | Decoded result | Request time |
| --- | --- | --- |
| DME identity | Exact retained identity matched |108ms |
| Absolute pressure |99.203125kPa |63ms |
| Ambient pressure |99.1171875kPa |60ms |
| Gauge boost |Approximately0.01246PSI, displayed0.0 |123ms complete pressure pair |
| Manual gear |N, raw0c |57ms |
| Service01 support00/20/40 |All five selected additions advertised |66/60/63ms |
| Oil temperature |204.8°F /96°C |54ms |
| Coolant temperature |192.2°F /89°C |60ms |
| System voltage |14.84V |57ms |
| Road speed |0mph |63ms |
| Atmospheric pressure |99kPa |66ms |

There were12 accepted replies, zero probe HUD writes, exit0, empty stderr and an independent completion marker. Process absence was verified. Original probe stdout SHA-256: `4966a3daff8e2ae000ff4192ed3ecc63265476c86eaa6a2e29b2c989b61ac122`. Complete raw outputs and commands remain private.

These measurements expose a separate candidate defect: the pressure pair exceeds its old shared100ms budget, and all five optional replies exceed their old50ms deadline. Do not install that uncorrected research worker just because its longer-deadline probe passed. See the [offline correction](FACTORY-METRICS-FIX-2026-12-09.md).

## Cleanup and restored installation

All six exact-owned probe files were retrieved, verified and removed. Only the empty temporary directory remained before the normal restart. The owner restarted iDrive, confirmed HUD return, and ended guidance after access was reopened. Post-restart checks verified the original installed pair/menu, unchanged saved settings/permanent enable, stable worker identity and advancing RPM/heartbeat. The owner confirmed both displays normal. The SSH session was closed at18:17:15Z; no further vehicle action occurred.

Initial refused-access attempts, the utility's incomplete responses and the successful authenticated reconnection are retained as separate failed/successful evidence. A first collector process ended before issuing a command; the completed foreground collection is the original log bundle. No failed attempt is counted as a successful collection or diagnostic result.

## Decision

The source exists on this Supra and is available through the same factory application infrastructure used for cable-free RPM. The next implementation can prefer that route instead of relying on the Ethernet diagnostic listener. Physical cold-start availability of this particular service remains an operating-condition acceptance check. This probe supplies no V3 drawing-provider or full408×132 evidence.
