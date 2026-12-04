# V2 full-install candidate — 4 December 2026

The refreshed, portable V2 upgrade kit is prepared for the reference Supra's next parked installation session. **Not installed.** The owner's request switches work back to V2; the MULTI/license and V3 activation work is paused. No vehicle connection, target command, firmware/startup change or V4 edit occurred.

Saved: [verified GitHub and private Drive recovery](V2-INSTALL-BACKUP-2026-12-04.md).

Starting state: clean `v2-ux` at `3870c6488791e8b47599cf939e38b7a24de7dd0c`. The production changes already present at that checkpoint are preserved. This preparation repackages and verifies them; it does not add another receiver feature or broaden vehicle compatibility. Read [COMPATIBILITY.md](../COMPATIBILITY.md).

## Ready artifact and behavior

Private kit: `outputs/v2-install-ready-2026-12-04/release`. Use its [standalone instructions](V2-INSTALL-KIT-README.md) and bundled controller; the original 3 December kit is retained unchanged. It replaces only the resident and worker in the existing repaired V1 installation. All 15 baseline file identities remain pinned, with exact repaired-V1 rollback. Startup wrappers, hook, private profile and factory configuration stay unchanged. The kit contains no receiver firmware or native settings plugin.

V2 provides the proven 230×36 wave tach, RPM, PSI, factory sport HP/TQ, one steady/flashing shift light, factory radio/navigation priority and automatic return. Flashing now begins **ON at threshold entry**, including re-entry, mode changes, clock reversal and a stale gap. The correction removes dependence on the global blink phase; it does not guarantee instantaneous vehicle-to-pixel response. Steady remains the default, with the existing file-backed preference for flash.

Gear is deliberately unavailable/dashes until the manual-transmission mapping is qualified. Raw gear values and validity remain logged. HP/TQ are factory sport readings, not independent dynamometer measurements. There is no ethanol controller installed. A native iDrive settings page is not included.

## New verification of this candidate

| Check | Result | Evidence scope |
|---|---|---|
| QNX target build | Both binaries compile, warnings as errors | Isolated retained licensed SDK; no target execution |
| Static compatibility | ARM32 little-endian EABI5, `/usr/lib/ldqnx.so.2`; retained-library ABI/versioned imports pass, zero unresolved strong imports | Current installed library identity still requires on-car preflight |
| Shift entry | All 250 phase offsets start ON; blink, threshold re-entry, stale gap, clock reversal, mode and visibility reset cases pass | Production renderer and phase class in GNU C++98 host test |
| Resident lifecycle | Six radio/navigation handoff-return cycles, seven workers, pending-idle drawing denial, pressure-failure RPM continuity and final cleanup pass; uncertain cleanup quarantines | Actual host-built resident/worker, disclosed loopback/input fixtures |
| Upgrade/recovery | All 24 controller tests pass | Includes interrupted switches, altered bytes, health races and activation preservation; not physical power-loss testing |
| Pressure lifetime | Three start/rotate/stop cycles pass address/undefined-behavior sanitizers | Actual asynchronous journal implementation; bounded logging and idempotent shutdown |
| Receiver008 rendering | 352 acknowledged transactions; 49 samples in each shift mode | Actual host worker through external byte-preserving relay; simulated telemetry/acquisition/monitor boundaries |
| Measured sampling | Both medians 100 ms; steady maximum 200 ms, flash maximum 100 ms | Sample cadence for this short replay, not end-to-end latency or a universal worst case |
| Pixel checks | Steady has one stable image; flash has two, differing only in the 98-pixel light; HP/TQ expiry changes only their 408-pixel region | Full receiver output captured and analyzed |
| Cleanup/preservation | All six HUD/cluster restoration comparisons have zero differing pixels; all seven receiver input hashes unchanged | Separate disposable emulator runtime; no receiver patches/debugger |
| Portable kit | All 25 listed hashes match; copied controller prints offline plan outside the checkout; changed V1 and V2 bytes separately rejected | No SSH or vehicle command executed |

The fresh paired result is `receiver/worker-analysis.json`, with original transaction records and full screenshots under `receiver/normal/`. Host lifecycle evidence is `lifecycle.json`/`lifecycle.log`; build, audit, source and package verification records are under `outputs/v2-install-ready-2026-12-04/`. Existing broader combined-worker/V1 regressions for these source changes are retained in `outputs/v3-external-dashboard-2026-12-03/shift-host-b` and the [shift follow-up](HUD-EXTERNAL-DASHBOARD-2026-12-04.md#v2-shift-light-refinement); they were not relabeled as new runs. Earlier extended soak results remain historical, not a new endurance measurement.

## Exact release identities

| Artifact | SHA256 |
|---|---|
| V2 resident | `9447b9fe9a42e18561d36d7eec37999747cca04ae551c40d42e3ce64b0e383c2` |
| V2 worker | `232ee63db8fe5980abdfa96e387836636207bbe5fca8884379d3f75e977306d0` |
| Repaired V1 resident | `78d463e60e399c299aaf38d608d3fd64593c0863cfd7ea88492eba730bc4e0c3` |
| V1 worker | `5be8a000f7d8d0561a3c7b1d2043d1be5bce88af5d68cbc66c7be5189f232274` |

The worker exactly matches the previously verified shift-correction build. The new resident differs from the 3 December binary because its normal build also links the changed shared `tach_bitmap` object. The resident source, admission policy, transport and recovery logic are unchanged. The complete source comparison identifies exactly three changed production files versus the previous build: `src/tach_bitmap.cpp`, `src/tach_bitmap.hpp`, and `tools/supra_standalone.cpp`. Both fresh binaries were independently audited and the corresponding host programs exercised together.

Compiler: QNX qcc 4.4.2, `gcc_ntoarmv7le_gpp`, GNU C++98, O2, `-Wall -Wextra -Werror`. SDK image: `sha256:52937f3b16f779f85eb89365663979906cb0c8cbe2958c391c35455feb2ab5fb`. Build container had no network and was removed after completion; unrelated workloads were preserved. The four required library names are `libsocket.so.3`, `libstdc++.so.6`, `libm.so.2`, and `libc.so.3`. Both versioned audits report zero missing strong imports and 12 unresolved weak imports across the dependency closure; weak absence is disclosed, not counted as target execution. Source hashes, exact commands, logs and ELF reports are retained privately.

## Exact remaining parked session

1. Confirm V1 visible/updating and both displays normal; close factory radio/navigation overlays. Run the bundled read-only V1 preflight against a verified connection. Retained baseline files are not a fresh installed-state match, and the last later-session V1 restoration was not independently verified.
2. Stage verified old/new pairs, cooperatively stop V1, confirm complete visual clearing, switch only the two binaries under startup inhibition, and arm one boot. A failed baseline, cleanup, stage or state check stops the transaction; retain evidence rather than bypassing it.
3. Perform a normal owner iDrive restart. Verify V2 appears, RPM/PSI/HP/TQ update, and radio and navigation each take priority and allow automatic V2 return.
4. Record `observe` after both returns; keep the same worker healthy for five uninterrupted minutes. Collect evidence and persistently enable only after machine checks and separate visual acceptance pass. This leaves accepted V2 running.
5. Perform another normal restart and read-only `verify-v2`, recording visible operation separately. Exact repaired-V1 rollback is available if the trial fails.

No high-RPM rev test is required while parked. Gear mapping, cable-free pressure availability, repeated cold starts and extended driving are separate acceptance items. The complete phase commands, refusal conditions and rollback are in the kit README; no deployment phase has been executed. The next useful step is the parked installation/acceptance session, not more V3 tooling research.
