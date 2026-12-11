# HUD architecture — public 2.2 / internal 2.4.6-rpm-display

The application lives on the **head unit**. It uses an existing stock receiver drawing path for a 230×36 performance row. It does not replace receiver firmware.

```mermaid
flowchart TD
    Boot[Existing persistent startup gates] --> Resident[Resident supervisor]
    Factory[Navigation and radio state] --> Lease[Factory lease and acknowledged handoff]
    Lease --> Resident
    Menu[Native My Vehicle settings] --> Preferences[Validated persistent preferences]
    Preferences --> Resident
    Preferences --> Worker[HUD worker]
    Resident --> Worker
    RPM[Factory RPM and sport feeds] --> Worker
    DME[One asynchronous diagnostic owner: pressure, manual gear and selected extras] --> Worker
    Worker --> Renderer[230 x 36 layout and bitmap renderer]
    Renderer --> Receiver[Existing stock drawing transport and receiver consumer]
    Worker --> Logs[Bounded RAM and persistent trip/fault evidence]
    Resident --> Logs
```

## Ownership and timing

The resident starts/stops the worker according to dashboard enable, known factory state and readiness. Factory handoff requests require cleanup and acknowledgement; unknown state is not idle. Uncertain cleanup is retained as a fault rather than hidden by a retry.

EngineSpeed2 requests retain 10 ms minimum spacing and callback-driven wakeups; sport/metadata work has slower schedules. The native sender is shared, so an optional blocked send can delay RPM despite separate schedules. The release does not implement notification-only acquisition or proven send-path isolation. Gear and pressure share one sequential asynchronous diagnostic owner, with connection reuse, validated replies, source timestamps and bounded retry. A second diagnostic client can compete with it and is not the production design.

Rendering selects one of eight dashboard/minimal views, applies accepted preferences and caches reusable work. Flash has independent125 ms phase wakeups. Shift assertion is immediate at the selected threshold, with100 RPM release hysteresis. These schedules are not measured physical scanout guarantees.

## Source map

The package pins separate compiled pair/menu/support identities. The latest pair adds fresh-cache-first acceptance and narrowly qualified same-stream late-read draining, followed by owned cleanup and supervised restart. A permanently missing reply or uncertain write remains a fault; no uncertain drawing operation is replayed. [Detailed recovery contract](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/RPM-DISPLAY-RECOVERY-2026-12-11.md).


Use the [v2.2.0 source tag](https://github.com/bryanmishkin/supra-native-hud/tree/v2.2.0) for the release, not the default branch's historical source tree.

| Responsibility | Source at the release tag |
| --- | --- |
| Startup/activation | `tools/persistent_boot_gate.c` and persistent helper/installer tools |
| Supervisor and factory policy | `tools/supra_resident.cpp`, `src/factory_lease.*`, `src/factory_stream.*` |
| Native factory handoff hook | `tools/navigation_handoff_hook.cpp` |
| Worker | `tools/supra_standalone.cpp` |
| Factory telemetry | `src/factory_rpm.cpp` |
| Pressure and manual-gear ownership | `src/async_boost.inc` |
| Layout pixels | `src/tach_bitmap.*`, `src/v23_bitmap.inc`, `src/ramp_bitmap.inc`, `src/minimal_bitmap.inc` |
| Preferences/shift behavior | `src/v22_frame_preferences.hpp`, `src/dashboard_style_preference.hpp`, `src/v22_shift_trigger.hpp` |
| Native settings | `tools/v2_native_settings.cpp` and its production plugin resources |
| Persistent session evidence | `src/trip_journal.hpp`, `tools/summarize_trip_logs.py` |
| HUD/menu upgrades | `tools/v2_upgrade.py`, baseline-specific menu companions |
| Public packaging | `tools/package_public_v22.py` |

## Startup and settings

The established installation root `/var/opt/supra-hud/v1` and plugin name `SupraV22Settings` are compatibility identities, not release labels. Permanent `enabled` is distinct from one-use `armed`/`consumed`; an owned `disabled` marker protects incomplete transactions. [Upgrade behavior](UPGRADE-2.2.md).

Menus write the validated preferences read by the resident/worker. Emulator tests disclose their preference mirror between the separately hosted native HMI and worker; actual vehicle sessions separately establish operation on the real shared filesystem. A menu screenshot alone is not proof of that integration.

## Separate research

V3's externally fed 408×132 prototype adds receiver-side source retention, binding and lifecycle behavior in a modified emulator copy. It is not a larger configuration of this stock 230×36 deployment. V4's cluster video consumer is a separate surface. See the [development guide](HUD-DEVELOPMENT-GUIDE.md) before reusing either result.
