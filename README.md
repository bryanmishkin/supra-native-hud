# Supra Performance HUD

**[Download release 2.0](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.0)** · **[Release details](docs/RELEASE-2.0.md)** · **[Current verification](APP-STATUS.md)**

Public **2.0.0** is the exact internal **V2.3** build, permanently enabled and restart-verified on the reference 2026 Toyota GR Supra 3.0 Premium six-speed manual. Internal names remain unchanged so the release matches the installed binaries. The prior [V1 baseline release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v1-baseline-2026-11-18) and Gold Master tag are preserved.

A native QNX head-unit application that adds a configurable performance dashboard to the factory windshield HUD. It runs without a connected computer, yields to factory navigation and the radio selector, and returns after acknowledged release.

<p align="center"><img src="docs/design/v23/layouts-receiver.png" width="750" alt="Wave, Converge and Orbit performance HUD layouts"></p>

*Actual paired receiver emulator captures with simulated telemetry, enlarged for readability. Each layout occupies 230 × 36 pixels; these are not windshield photographs.*

## Features

- Wave, Converge and Orbit layouts, with six tach colors.
- RPM, boost, factory HP/torque and the reference car's verified manual gear signal.
- Native **Media/Radio → Performance HUD** settings: dashboard On/Off, layout/color, shift-light enable, steady/flash and an RPM slider.
- Immediate shift assertion at the selected threshold, release hysteresis and independent flash timing.
- Diagnostic connection reuse, bounded outage recovery and multi-trip/error logging.
- Permanent startup and factory navigation/radio handoff with automatic return.

RPM polling targets a 100 ms cadence; fresh notifications can wake drawing earlier. This is not a guaranteed end-to-end windshield latency. Invalid or stale readings are withheld. The chosen shift RPM is a display preference, not an engine-limit recommendation.

## Download and installation

The compiled runtime ZIP contains the exact application components, production menu, checksums and notices. It is **not a universal installation kit**: a verified private drawing profile, target runtime audit, original startup files and target-specific rollback are required. The reference target is NBTevo_T24081I / QNX 6.5 ARM32 little-endian. Other vehicles require their own compatibility evidence.

The current upgrade controller preserves permanent enable through normal upgrades. Use the [V2.3/internal upgrade instructions](docs/V2-3-INSTALL-KIT-README.md) and [permanent-upgrade procedure](docs/PERSISTENT-UPGRADES-2026-12-08.md). Historical one-boot trial tools are not the normal upgrade procedure. Downloading the public release does not reinstall or alter the reference car.

## Verification

The exact installed build passed one owner-performed normal iDrive restart and the short post-restart health check on 8 December 2026. The owner confirmed the HUD updating with both displays normal; machine evidence confirms saved permanent enable and advancing RPM/heartbeat. Earlier vehicle sessions establish gear mapping, native settings and visual factory return. Emulator tests cover selectable layouts, settings persistence and exact full-display cleanup.

Extended road endurance and elimination of every intermittent boost fault remain unverified. This release does not implement full 408 × 132 rendering or modify receiver firmware. See [the installation record](docs/V2-3-PERMANENT-2026-12-08.md) and [release scope](docs/RELEASE-2.0.md).

## Start here

| Need | Read |
| --- | --- |
| Equipment and initial setup | [Getting started](docs/GETTING-STARTED.md) |
| Upgrade and rollback | [Current upgrade instructions](docs/V2-3-INSTALL-KIT-README.md) |
| Foundational installation contracts | [Persistent installation](PERSISTENT-INSTALL.md) |
| Missing or stopped display | [Operations and recovery](docs/OPERATIONS.md) |
| Another vehicle | [Compatibility](COMPATIBILITY.md) |
| Build and test offline | [Build environments](environment/README.md) |
| Continue engineering | [AGENTS.md](AGENTS.md), [current status](APP-STATUS.md) |

Building from source requires a compatible ARM-capable QNX SDK and target audit inputs. Vehicle captures, factory binaries/configurations, drawing profiles, SDKs, credentials and license material stay outside public downloads. See [third-party notices](THIRD_PARTY_NOTICES.md); no additional blanket license grant is made for original project files.

## Credits

Thanks to **[ryseek](https://github.com/ryseek)** for the G30 PiP and native pixel-path research, and **[Sq00ky / nanaisu and the Supra Android Auto contributors](https://github.com/Sq00ky/Supra-iDrive6-Android-Auto)** for the upstream work. [Exact references and licensing](THIRD_PARTY_NOTICES.md). The separate G30/V3/V4 investigations are not features of this release.
