# Install Supra Performance HUD 2.2

This is a reference-target application runtime, not a universal installer. Supported evidence concerns the 2026 GR Supra 3.0 Premium 6MT, NBTevo_T24081I / QNX 6.5 ARM32 little-endian. Begin with [compatibility](../COMPATIBILITY.md). Existing HUD owners should use [the upgrade guide](UPGRADE-2.2.md).

## Download and verify

Download `Supra-HUD-2.2.0-Runtime.zip` and `SHA256SUMS.txt` from the [2.2.0 release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.2.0) into the same directory. On the Mac, run:

```sh
shasum -a 256 -c SHA256SUMS.txt
unzip Supra-HUD-2.2.0-Runtime.zip
cd Supra-HUD-2.2.0-Runtime
shasum -a 256 -c SHA256SUMS
```

The ZIP contains eight application components and five menu files, documentation, provenance and notices. The manifest identifies the exact compiled artifacts. No firmware, private profile, original configuration, SDK or credentials are supplied.

## Prepare the matched installation

A fresh install needs that vehicle's original startup/configuration files, verified drawing profile, exact runtime/dependency audit, menu permissions, sufficient storage, an established authorized connection, and byte-exact rollback. Preserve internal application paths and `SupraV22Settings` identity. Do not copy another vehicle's original startup files or replace expected hashes merely to pass a check.

Prepare and rehearse a private kit against those inputs. The [foundational persistent installer](../PERSISTENT-INSTALL.md) documents the original startup contract; it is historical, not a ready-made 2.2 command. Its startup gate, factory ownership, current worker/supervisor pair and organized My Vehicle menu must be reconciled in the matched kit before installation. This release does not advertise a newly qualified universal fresh-install script.

## Installation acceptance

At an authorized parked-car session, preserve logs and original identities first. Qualify staged application files, retain exact rollback, and use the matched transaction with permanent activation. Verify installed bytes and read-only menu storage; do not substitute a one-boot trial for permanent enable. After one normal owner-operated iDrive restart, verify advancing RPM/heartbeat, normal factory displays and retained settings.

Open **My Vehicle → Performance HUD**. The **View** selector chooses the display. **Shift cue** intentionally shows nothing below its RPM threshold or when the shift light is disabled; use a tach view for a visible functional check. Factory navigation and the radio selector retain priority. [Menu guide](SCREENSHOTS-2.2.md).

No receiver firmware flash is part of this application. A successful restart does not prove long-term road reliability. Preserve logs before resetting after an unexpected freeze or disappearance. [Operations and recovery](OPERATIONS.md).
