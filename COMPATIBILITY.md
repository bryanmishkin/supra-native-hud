# Compatibility and installing on another vehicle

**Reference target:** 2026 Toyota GR Supra 3.0 Premium six-speed manual, NBTevo_T24081I, QNX 6.5 ARM. [Public 2.2.0 / internal 2.4.6-rpm-display](docs/RELEASE-2.2.md) is installed with permanent startup and one normal restart verified. Extended road endurance remains unverified; older V1 drive results are historical and do not transfer to this build.

The repository is sufficient to understand and build the source with an appropriate SDK. It is **not a self-contained generic installation kit**: factory captures, runtime libraries and the measured drawing profile are private inputs. The current installer pins exact images; it does not discover or adapt another firmware.

## Target assumptions to verify

| Contract | Current implementation | Where it is enforced or used |
| --- | --- | --- |
| CPU/OS | QNX 6.5 ARM32 little-endian; reviewed loader `/usr/lib/ldqnx.so.2` | ELF audit, live identity, target execution |
| Head-unit diagnostic SSH | `169.254.199.119` | Installer `--head` changes only the SSH destination |
| RPM input | Factory EngineSpeed2, DSI/MOST Vehicle 05/00 function 0x0cd0, provider 0x5000, big-endian quarter RPM | `src/factory_rpm.*` |
| Cluster and internal interface | `160.48.199.96:30502`, `vlan73` | Resident, worker, hook and stream classifier |
| Guidance/list contracts | services `0xb006`/`0xb00e`, instances `200`/`100`, reviewed visibility models | Lease, wire encoder and profile |
| Resource pool and geometry | IDs `0x01000000`–`0x01000009`; app uses last two; 230 × 36 in public 2.2 (historical V1: 150 × 36) | Worker and wire encoder |
| Color/symbol behavior | Verified channel swap and empty-high/direction-zero graph | Native encoder and private profile |
| Factory startup | Exact nav/HMI configuration paths and XML process contracts | `prepare_persistent.TARGETS` and transactions |
| Factory ABI | Nav `TWeakPtr`, HMI `std::weak_ptr`; required SomeIP accessors | Hook and live HMI export preflight |
| HMI preload | Exact three-library graphics preload | Startup gate |

Changing `--head` does **not** port the app: the resident addresses, service/model constants, hook destination and profile remain unchanged. Even matching firmware text is not a substitute for matching configuration/executable bytes, dependency exports and actual display behavior.

## Evidence required for a new vehicle

1. Obtain owner authorization, identify vehicle/firmware/HUD hardware, and establish normal navigation/radio operation and a known normal head-unit restart/recovery method.
2. Read and retain original startup files, factory executables, relevant runtime/dependency libraries, network/interface state and identity. Use that vehicle's originals for its rollback kit. Do not reuse another owner's original configuration images.
3. Compare every contract above. Review both factory adapter ABIs and graphics preload. A hash mismatch is a compatibility investigation, not permission to replace expected hashes until the check passes.
4. Verify the RPM source read-only and compare plausible idle values with the factory gauge. Verify actual cluster guidance/list traffic and successful idle/active commit formats. Do not infer idle from silence.
5. Establish a target-appropriate profile and cleanup proof. The current profile builder accepts one particular captured static symbol-free trace layout; it is not a universal profile generator. A known profile may be considered only after the target contracts are established, and still needs that vehicle's bounded drawing/removal validation.
6. Build/audit against that target, run offline regressions, then perform the full [persistent installation acceptance](PERSISTENT-INSTALL.md). Save visual observations and machine evidence separately.

If a contract differs, port and review the relevant code offline before live installation. Keep the existing supported target working; do not relax unknown-state admission, ACK matching, resource ownership or exact-image rollback to make a different target pass.

## Distribution and missing inputs

The tested kit is private and includes proprietary factory bytes. Do not publish it as a universal release. QNX ARM SDK access is supplied separately; the build does not provide licensing or activation. Original project source currently has no public license grant; the scoped `vendor/nbt` extract has its own noncommercial terms. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Documentation for reuse does not settle redistribution rights.

The earlier DSI adapter investigation is preserved in [historical compatibility notes](docs/history/COMPATIBILITY-RESEARCH.md). Its absent registry service does not block the now-working Ethernet guidance renderer.

## Upstream support is feature-specific

NBT-AAD explicitly supports J29 and lists the same `NBTevo_T24081I` navigation label; CarPlay Advanced implements J29 Ethernet guidance. Later physical G30 reports supersede its broad “not car-verified” wording for those reported configurations. These facts do not establish identical binaries, MOST drawing-service availability, full408×132 custom rendering or a receiver executable loader. Public J29 packaging has unresolved build provenance; wired CarPlay on the same platform is unverified on this exact Supra, not disproved. See the [pinned feature-level assessment](https://github.com/bryanmishkin/supra-native-hud/blob/v2.2.0/docs/V3-MOST-NATIVE-2026-12-03.md#compatibility-by-feature).
