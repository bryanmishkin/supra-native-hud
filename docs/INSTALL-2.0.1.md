# Install Supra Performance HUD 2.0.1

**Withdrawn:** compiled2.0.x downloads are no longer published because boost/gear could remain unavailable without ENET. Use [2.1.0](RELEASE-2.1.md). This document is historical; private recovery and source tags remain.

Public **2.0.1** is the installed internal **2.3.1** timing build. This guide separates downloading it from preparing a vehicle-specific installation. There is no supported universal one-command fresh installer in the release ZIP.

If a HUD is already installed, use [Upgrade to 2.0.1](UPGRADE-2.0.1.md). Do not run fresh-install staging over an existing application directory. Already installed internal 2.3.1 requires no reinstall. Internal V2.3/public 2.0 uses the worker-only patch procedure.

## 1. Establish compatibility and access

The reference is a 2026 GR Supra 3.0 Premium **six-speed manual**, NBTevo_T24081I, QNX 6.5 ARM32 little-endian. Read [compatibility](../COMPATIBILITY.md) before adapting this to another configuration. The verified manual gear mapping is not an automatic-transmission compatibility claim.

You need an OBD-II ENET cable, Ethernet-capable laptop, Python 3 for the installation tools, and already authorized, host-verified SSH access to the head unit. ENET alone does not grant shell access; this project is not an access-unlocking tool. A compatible licensed QNX SDK is needed only to rebuild source.

The laptop/cable are installation and diagnostic equipment. The accepted application runs on the head unit after they are disconnected.

## 2. Download and verify

Download **Supra-HUD-2.0.1-Runtime.zip** and **SHA256SUMS.txt** from the [2.0.1 release](https://github.com/bryanmishkin/supra-native-hud/releases/tag/v2.0.1), into the same new local directory. On macOS:

```sh
shasum -a 256 -c SHA256SUMS.txt
unzip -l Supra-HUD-2.0.1-Runtime.zip
unzip Supra-HUD-2.0.1-Runtime.zip -d Supra-HUD-2.0.1
```

Use the release checksum file for the exact ZIP identity; do not reuse the original 2.0 checksum. Its internal manifest/checksums identify the eight runtime components and five production menu files. Inspect the bundled README before using them. GitHub's automatic source ZIP does not contain the compiled runtime.

Internal filenames, the `v1` installation directory and the `SupraV22Settings` plugin identity intentionally remain unchanged. Renaming them to match the public version would break the validated installation contract.

## 3. Prepare the private target kit

Before scheduling an installation, retain and verify:

- Exact original startup configurations and target navigation/HMI executable identities.
- Target runtime libraries and ABI/import compatibility with these ARM binaries.
- The vehicle's verified private drawing profile and its successful display/cleanup evidence.
- Available storage, menu location/permissions, current activation state, and a byte-exact rollback plan.
- The intended source revision, application/menu hashes and a new evidence directory.

The public download deliberately excludes factory firmware, runtime libraries, drawing profiles, startup configurations, captured traffic and credentials. A package built for the reference vehicle does not establish these inputs for another vehicle.

The [foundational installer](../PERSISTENT-INSTALL.md) documents the existing startup gates, exact configuration substitutions and private-kit format. It is the **historical V1 fresh-install contract**, including its trial/acceptance gates. It has not been converted into a universally qualified fresh 2.0.1 installer with menus. A fresh 2.0.1 deployment therefore requires a reviewed target-specific kit that accounts for both the base startup installation and the menu transaction. Do not substitute the runtime ZIP for that kit or bypass an identity refusal.

## 4. Installation acceptance

During an explicitly authorized parked session, preserve logs and fresh identities first. Install only the prepared, matched application/menu transaction; restore read-only protection and verify rollback before activation. Original factory executable bytes and receiver firmware are not replaced. Any base-install startup configuration edits must be shown and backed up explicitly; a normal version upgrade does not need to repeat them.

Acceptance records distinguish saved permanent startup, exact installed bytes, machine health, the owner's visible HUD, factory handoff/return, and a normal head-unit restart. A successful file copy or one-boot trial is not a permanent installation. Preserve logs and use the exact rollback if a required check fails.

The reference car's 2.0.1 acceptance is [already complete](../APP-STATUS.md). This guide does not authorize another car connection or repeat that installation.

## After installation

Use **Media/Radio → Performance HUD** for dashboard, style, color and shift settings. [Menu screenshots](SCREENSHOTS-2.0.md). If readings disappear, save the surviving logs **before restarting**; see [operations](OPERATIONS.md). Road endurance and fault recovery are ongoing evidence, not guaranteed by compilation or a parked test.
