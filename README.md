# Supra Performance HUD 2.0.1

A configurable performance dashboard on the Supra's **factory windshield HUD**, with native iDrive menus. The application runs on the head unit without a connected laptop, yields to navigation and the radio selector, and returns automatically afterward.

**[Download 2.0.1](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.1)** · **[Install](docs/INSTALL-2.0.1.md)** · **[Upgrade](docs/UPGRADE-2.0.1.md)** · **[Release notes](docs/RELEASE-2.0.1.md)**

Public **2.0.1 = internal 2.3.1**, the faster worker update to 2.0. It packages the exact installed and restart-verified build. Original public 2.0.0/internal V2.3 remains available for rollback; historical internal V2.0 is a different version. The reference car is a **2026 Toyota GR Supra 3.0 Premium six-speed manual**, NBTevo_T24081I / QNX 6.5 ARM32 little-endian. Other vehicles need their own compatibility verification.

## Three layouts

![Wave, Converge and Orbit performance HUD layouts](docs/design/v23/layouts-receiver.png)

Wave, Converge and Orbit use the proven **230 × 36** performance area. Choose Cyan, White, Blue, Green, Amber or Violet; the active shift indication remains amber.

*These are actual receiver-emulator captures with simulated telemetry, enlarged for readability. They are not windshield photographs. [Screenshot provenance](docs/SCREENSHOTS-2.0.md).*

## Controls in iDrive

Open **Media/Radio → Performance HUD**. Settings save immediately and survive restart.

![Native Performance HUD settings page](docs/design/v23/native-main.png)

| Control | Behavior |
| --- | --- |
| Performance dashboard | Turn the performance row on or off |
| Dashboard style | Wave, Converge or Orbit |
| Tach color | Six base colors |
| Enable shift light | Disable the light independently of the dashboard |
| Flash shift light | Flash or steady indication |
| Shift light RPM | Rotary slider, 1,000–7,000 RPM in 100-RPM steps |

![Native rotary shift-light RPM slider](docs/design/v23/native-rpm-slider.png)

![Native dashboard style selection](docs/design/v23/native-layouts.png)

*Actual captured head-unit runtime, with disclosed emulator graphics artifacts. The slider is the same native control retained from the V2.2 implementation. [Color menu and capture details](docs/SCREENSHOTS-2.0.md).*

## What's in 2.0.1

- RPM, boost, factory HP/torque and verified manual gear display: N, R and 1–6 on the reference car.
- Three layouts, six colors and native settings wired to HUD behavior.
- Shift indication at the selected threshold, release hysteresis to reduce chatter, and independent flash timing.
- Reused diagnostic connections, bounded recovery after interruptions, and less repeated rendering work.
- Multi-session diagnostic/error retention and clearer worker-exit records.
- Permanent startup, with the corrected upgrade process preserving an already permanent installation.

RPM requests are response-paced with a **10 ms minimum interval**, and callbacks wake rendering. The installed idle check measured **14 ms p95 receipt gaps** and **15 ms p95 / 26 ms maximum receipt-to-selection ACK**, with zero >50 ms selections in that window. [Timing evidence](docs/V2-0-1-INSTALLED-2026-12-08.md). These are not guaranteed frame rates or engine-to-windshield latency. Unavailable or stale readings are withheld. The shift setting controls the display, not an engine limit.

## Install or upgrade

| Your starting point | Use |
| --- | --- |
| No HUD installed | [Fresh-install requirements and preparation](docs/INSTALL-2.0.1.md) |
| Existing compatible HUD | [Version-aware upgrade and rollback](docs/UPGRADE-2.0.1.md) |
| Running public 2.0/internal V2.3 | Use the worker-only 2.0.1 patch; retain settings and permanent startup |
| Already running internal 2.3.1 | You already have 2.0.1; no reinstall or rename is needed |
| Missing HUD, boost or gear | [Operation, logs and recovery](docs/OPERATIONS.md) |

The [compiled runtime ZIP](https://github.com/bryanmishkin/supra-native-hud/releases/download/v2.0.1/Supra-HUD-2.0.1-Runtime.zip) includes application binaries, the production menu and checksums. It is **not a universal installer**. A verified private drawing profile, target runtime audit, original startup files and exact rollback are required. Factory firmware, private vehicle data and SDKs are excluded.

Use the immutable [v2.0.1 source tag](https://github.com/bryanmishkin/supra-native-hud/tree/v2.0.1) for this release. Active HUD engineering is on `v2-ux`; the default branch's documentation does not imply its historical source tree builds 2.0.1. [Build environment](https://github.com/bryanmishkin/supra-native-hud/blob/v2.0.1/environment/README.md).

## Verification and scope

The reference installation is permanently enabled and passed an owner-performed normal iDrive restart on 8 December 2026, with machine checks for identity and advancing RPM/heartbeat. Previous car sessions confirmed manual gear mapping, menu behavior and factory navigation/radio return. Native menu and paired-receiver tests cover layouts, persistence and exact full-display cleanup. [Current status](APP-STATUS.md).

Extended road endurance and elimination of every intermittent boost fault remain unverified. This release does **not** provide the full 408 × 132 HUD area or modify receiver firmware. The separate V3 modified-emulator result is research, not a deployable feature.

## Documentation and development

[Documentation index](docs/INDEX.md) · [HUD development guide](docs/HUD-DEVELOPMENT-GUIDE.md) · [Agent instructions](AGENTS.md) · [Compatibility](COMPATIBILITY.md) · [Architecture](docs/APP-ARCHITECTURE.md)

Thanks to [ryseek](https://github.com/ryseek) for G30 PiP/native pixel-path research and [Sq00ky / nanaisu and the Supra Android Auto contributors](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto) for upstream work. Preserve [third-party notices](THIRD_PARTY_NOTICES.md) and the bundled licenses. Original project files have no additional blanket license grant. Prior V1 releases and recovery baselines remain preserved.
