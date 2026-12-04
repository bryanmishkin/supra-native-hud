# Agent entry point

This repository contains a working vehicle-specific persistent HUD tachometer and substantial earlier research. Start with [APP-STATUS.md](APP-STATUS.md), [docs/AGENT-HANDOFF.md](docs/AGENT-HANDOFF.md), [docs/APP-ARCHITECTURE.md](docs/APP-ARCHITECTURE.md), and [PERSISTENT-INSTALL.md](PERSISTENT-INSTALL.md).

- 19 November installed supervisor correction: read docs/V1-CURRENT-RECOVERY.json and docs/V1-ADMISSION-RECOVERY-2026-11-19.md first. Owner confirmed V1 visible and updating after restart; extended-drive validation remains open. Worker/startup unchanged.
- Prior installed baseline: `v1-baseline-2026-11-18`; read docs/V1-BASELINE.md and docs/V1-BASELINE.json first. Final worker uses factory EngineSpeed2 and only tach slots 8/9; supervisor retains bounded retries and permanent logging.
- Exact final build passed restart and one owner-confirmed no-visible-loss drive. Six clean factory handoffs occurred; no new permanent fault records. Repeated final-build cold starts/endurance remain unverified.
- Read COMPATIBILITY.md before proposing another vehicle installation. Hard-coded network, model, resource and ABI values are not universal configuration defaults. Do not bypass failed identity, hash, ACK or admission checks.
- For an accepted persistent install, leave it running when requested. Do not automatically roll back at the end of a successful session.
- Keep factory captures, private profiles, generated kits/binaries, SDK/license material and credentials out of Git. Preserve exact original startup files and installer state privately for rollback.
- Update current docs when behavior or acceptance changes. Mark historical evidence as historical rather than rewriting old failures into successes. Record machine evidence and human display observations separately.
- Documentation-only changes need link/command/source consistency checks; do not connect to the vehicle or rerun live tests for prose edits.

## V2 branch

Current install candidate: read [3 December preparation](docs/V2-INSTALL-READY-2026-12-03.md) and [portable kit instructions](docs/V2-INSTALL-KIT-README.md). Use the gear-gated worker and read-only pre-staging health checks. Preparation does not authorize installation. The earlier bounded-test rules below still apply to RAM trials; the persistent upgrade has its own exact two-binary transaction.

On `v2-ux`, read [docs/V2-UX.md](docs/V2-UX.md) first. V2 has explicit bounded test modes; the default persistent worker still selects V1 sport. Use docs/V2-CAR-TEST.md to pause V1 cleanly, test from RAM, then verify V1 after a normal restart. Never run both workers together or replace installed V1 files for this test. Preserve the Gold Master tag and distinguish synthetic PSI previews from live telemetry. Start within 150 × 36; larger-space experiments need separate proof.

## Current V3 evidence

Newest: [external boot-agent contract](docs/V3-AGENT-EXTERNAL-CONTRACT-2026-12-04.md). Original FEC driver receives external traffic; a normal modeled DHCP exchange publishes the address through native configuration code and yields two reproduced INDRT2 availability replies. Preserve the no-DHCP negative control and source versions. This establishes agent reachability, not executable admission or V3 activation. The compatible client/load-start contract and normal-HMI integration remain unqualified; no physical entry or loading procedure is authorized. Do not force configuration fields or reopen the eliminated diagnostic-download path.

Newest: [bootloader agent startup](docs/V3-BOOT-AGENT-2026-12-04.md). Use native GPIO identification to qualify the flash layout; changing only CFI size leaves the duplicate PNOR failure. Layout4 is an explicitly modeled control, not a physical identity. Do not suppress resource registration or force GIPC state. Native driver success and DHCP output do not establish external program loading. The next unqualified lead is that actual driver/task and its external contract; keep bootloader and normal HMI integration distinct.

Newest boot activation follow-up: [exact bootloader and native download admission](docs/V3-BOOT-ADMISSION-2026-12-04.md). Original fixed-NOR boot copying is verified; the actual graphics bootloader rejects relevant RAM destinations through its native receiving callback. This is not an external RAM loader or full boot. The eight-section bootloader required correcting the older NOR parser's count/offset confusion; preserve decoded-c/native-b/admission-a and failed exploratory results. Do not reopen this diagnostic-programming path as an activation candidate without new contract evidence.

Newest activation finding: [initialized namespace and actual loader comparison](docs/V3-NONFLASH-ACTIVATION-2026-12-04.md). GCSConnection is local GALcore IPC. Mid has an actual Dynamic Loader module/task; Supra's tested module table and103-entry namespace lack it. Zero loadertext alone is not absence proof. No supported Supra activation route exists in the demonstrated evidence. Reopen with a concrete receiver-matched loading/extension contract, not another generic service census or a Mid loader transplanted into Supra.

Newest follow-up: [contention correction and precise warning return](docs/HUD-DASHBOARD-CONTENTION-2026-12-04.md). Preserve pending removal/STOP semantics; GPU ownership alone is not a completion check. Compiled-ARM lock schedules are distinct from normal paired rendering. First warning-return generation 50/frame 19 matches the complete original upload. Physical activation still requires a supported receiver extension and graphics lifecycle access; no car package or stock loader is established.

Newest: [externally fed full-area modified-emulator dashboard](docs/HUD-EXTERNAL-DASHBOARD-2026-12-04.md). B00E source-to-native-renderer adapter passes complete408×132 correspondence, repeated IDs, stale/removal cleanup and captured refuel handoff. This includes receiver application modifications and native-owner relocation in disposable copies. It is not a stock binding, supported loader or deployment package. Preserve the failed source-storage/observer trials and all original inputs.

Latest follow-through: [receiver queue recipient](docs/V3-RECEIVER-QUEUE-2026-12-03.md). The9B/EA lead is B011 check-control text; all11 unique queue callback selections and two text-cache updates execute with original constructors plus disclosed OS models. Do not substitute apparent heap objects for unresolved physical-dump pointers. No new artwork ingress; Track A remains partial, early capture paused.

Newest bounded alternatives: [current-registry query](docs/V3-REGISTRY-QUERY-2026-12-03.md) and [receiver adapters](docs/V3-RECEIVER-ADAPTERS-2026-12-03.md). Query native tests did not complete after a platform interruption; historical NetworkMaster1001 is not a current destination or synthetic-source proof. Preserve client validation and do not claim fresh replies from registry snapshots. Adapter inventory bounds502 descriptors and initialized fixed-data owners; no full-area artwork route or receiver-wide closure. Early-capture engineering remains paused and its kit unchanged.

Newest: [independent early-capture implementation](docs/V3-EARLY-CAPTURE-2026-12-03.md). Native core dependency tests and host failure rehearsals pass; both separate QNX binaries build/audit. The exact startup draft is unapplied and not cleared for installation. Verify QNX readiness publication/removal and whole-boot supervision allowance first. The starter plugin is now recovered from retained boot IFS; do not repeat the FIL-only missing-plugin conclusion.

Latest follow-up: [separate QNX SocketIPC recorder is built and statically audited](docs/V3-SOCKETIPC-QNX-BUILD-2026-12-03.md). Docker recovery resolved the local build blocker. Target execution and capture-start ordering remain unqualified; do not treat compilation as vehicle readiness or provider evidence.

Read [SocketIPC capture feasibility](docs/V3-SOCKETIPC-FEASIBILITY-2026-12-03.md) for the remaining ordering requirement. The local build blocker is resolved, but no complete-startup capture is qualified: no established independent early-launch ordering or natural reconnect window. A separate startup-wrapper design is review-only. Do not repoint the V1 resident, treat late PSH/A01 bytes as aligned, or replace provider evidence with more sender-fixture work.

Read [SocketIPC receive and provider decision](docs/V3-MOST-RX-2026-12-03.md) before further MOST experiments. Original logs prove the connection on veom0, but retained PCAPs do not cover it. No actual drawing provider is established. Native fixture delivery and QNX recorder build boundaries are explicit; do not promote synthetic registrations or host-only validation into car readiness.
