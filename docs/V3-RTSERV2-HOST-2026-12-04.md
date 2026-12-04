# Supplied rtserv2: verified identity and actual host launch

Saved: [verified GitHub/Drive recovery](V3-RTSERV2-HOST-BACKUP-2026-12-04.md).

**The supplied executable runs, but its normal connection attempt stops at missing MULTI-to-Compiler installation linkage. No INDRT2 handshake or receiver application loading occurred.** The former missing-file prerequisite is resolved. The exact client/receiver pairing remains untested; this result is a host installation boundary, not receiver rejection.

Starting checkpoint: `ae6255e0876cfc76c35d28ccc31ba5ed99b8aad7`, clean `v2-ux`. Installed V1/V2, V4, original receiver inputs and the car were untouched. The existing emulator relay remains available. No new QEMU boot was needed after the host failed before transmitting.

## Package identity

The owner supplied `GHS-MULTI-6.1.6-rtserv2-Tools.zip` and the discrete executable. ZIP CRC, paths, sizes, SHA-256 and Git blob identities were checked. All57 software/configuration entries independently match the saved GitHub API trees at revision `5f187e829b5fa854934572e31937692566c75c01` of the owner's specified repository. This establishes repository identity, not a vendor signature, distribution completeness or license entitlement.

| Input | Bytes | SHA-256 |
|---|---:|---|
|Owner ZIP|10,321,773|`0522b6423010dd8935da4bd2629a05217408014236f1e956f6c210eaf5a637f0`|
|rtserv2.exe|1,789,952|`73212b7f4311d632b0c0062a23f2caf838017a14e42170db3aa04452df1d0255`|

PE inspection confirms x86/PE32, a console executable, and imports from Windows system DLLs. Embedded identities are MULTI6.1.6 and RTserv2/INDRT2v2.1.0; ARM/Cortex-A9 identifiers are present. These remain static capabilities, not negotiated target support. The packaged `ghs_lclient.so` and `osa_integrity.so` are Windows PE modules despite their suffixes.

No GHS files enter Git. Private root: `outputs/v3-rtserv2-client-2026-12-04`. Package and remote-tree identities, complete original console logs, failed controls, runtime configuration and source snapshots are retained there.

## Actual host execution

A separate Ubuntu22.04 amd64 container runs Wine6.0.3 with its32-bit components and Xvfb. Existing SDK images and unrelated containers were not changed. The experiment runs as UID1000, with a read-only package mount, private ephemeral Wine home, no added capabilities, no privilege escalation, a2GiB memory limit and Docker `network=none`. Only loopback is UP, with no non-loopback IPv4 route. Wine's normal initialization was allowed; no GHS binary, linkage, compatibility or licensing check was altered.

Base image: `sha256:f111668376a0786066422f8283c36ba831a7f928317c09d62ae43140e4e423fd`.

Separate runtime image: `sha256:d524e46092b7c3bd2495a9f0ed348723e16b3524346e8b254efa046b9e5c9e79`.

| Check | Observed result |
|---|---|
|Actual `rtserv2.exe -help`|Runs and prints this executable's syntax: `-udp target[:port]`, serial, CRC and MTU options.|
|Normal `-udp 127.0.0.1:PORT` invocation|Reports missing IDE/Compiler linkage.|
|Independent target-port observation|Zero datagrams in15.003seconds; no replies were simulated or sent.|
|Process return status|Zero despite the reported error. It is explicitly **not** treated as successful connection.|
|Licensing checkout|Not established; no observed licensing rejection or successful checkout.|
|Receiver negotiation / load / start|Not reached.|

Authoritative run: `measured-connect-persistent-display/`. Its complete client log contains the native error, “The MULTI IDE installation is not linked to a MULTI Compiler installation.” The listener is an inert loopback observation point, **not an emulator**. The clean persistent-display rerun removes the initial GUI teardown artifact and reproduces the same linkage error with zero traffic.

`probe_client_startup.py` bounds duration, log bytes and datagram count, records monotonic times and raw input, checks the executable hash, refuses existing output directories and non-loopback active networking, and stops only its own process group. Remaining Wine helper lifetime belongs to the dedicated container. `verify_client_startup.py` independently checks all57 files against saved remote tree entries, source hashes, invocation, scope, logs and counts. Three altered-evidence controls (packet count, source identity and exhausted capture limit) are rejected. Evidence overwrite is also refused. There is no target packet/framing interpretation to validate because this client transmitted none.

Preserved setup failures: the first Wine home incorrectly used `/tmp` ownership; corrected to a UID-owned directory. The initial probe rejected DOWN kernel tunnel interfaces; corrected to check UP interfaces plus routes. Docker copy into the mounted temporary filesystem did not materialize the helper; transfer through the owned container's standard input succeeded. The first display wrapper ended before its child linkage dialog, yielding GUI errors; wrapping the whole observation keeps the display alive. These are host setup failures, not firmware behavior.

## Installation boundary and source check

The exact-revision MULTI6.1.6 release notes, printed pp3 and10, list INTEGRITY11.0.4 among supported OS releases and explain that IDE and Compiler products live in separately linked installation directories. Those documents were independently hash-matched to the same source tree. They support the observed installation requirement; they do not prove this target/client version pairing.

A targeted inventory of the same repository's `TL120A_Cplr` found Compiler2015.1.7 / Probe5.2.2 **for V800**, with RH850/V850 executables and V800 metadata. It does not provide the ARM compiler/target libraries required to construct the Supra application. Only metadata was fetched; that compiler was not downloaded, installed or linked. Its use as a generic host companion was not tested, so this report does not claim that an RH850 installation would necessarily fail the rtserv2 host check. No fake compiler directory, edited compatibility metadata or substituted licensing component was used.

The selected57-file bundle is not a full configured MULTI installation. The immediate next prerequisite is a complete compatible installation with its normal compiler linkage and ordinary licensing configuration. After normal host startup succeeds, use the existing local emulator relay for the actual v2.1.0-to-v2.0.47 negotiation. Full Windows support under Wine remains unqualified beyond the measured startup paths; the supplied executable can also be tested on an existing supported Windows host if one becomes available.

## What remains for V3

1. Complete normal host installation and establish actual client/agent negotiation.
2. Obtain receiver-applicable application packaging, ARM/INTEGRITY headers/libraries and integration configuration; test ordinary load/start/unload in a disposable emulator.
3. Establish how a loaded component enters the normal graphics lifecycle and supplies the [actual adapter modifications](HUD-DASHBOARD-CONTENTION-2026-12-04.md#actual-modifications-and-physical-activation-requirements). The present adapter changes11 application regions and relocates its owner storage; a standalone downloaded task does not automatically perform those changes.

The existing full-area dashboard result remains an explicitly modified emulator application. **No supported physical V3 activation or deployment package is established.** A future physical entry, loading, graphics integration and recovery procedure would require separate evidence and authorization. This turn prepared none and changed no vehicle state.

## Reproduction

Use the isolated runtime, mount only the owner package read-only, and set a UID-owned `HOME` and `WINEPREFIX`. The container must have `--network none`; the probe checks active interfaces and routes again. Run the whole probe inside the virtual display:

```sh
xvfb-run -a python3 probe_client_startup.py --tools /input/tools \
  --out /tmp/new-client-observation --mode connect --seconds 15
```

Export evidence before stopping only that disposable container. On the host, audit the retained canonical evidence without execution:

```sh
python3 tools/v3_activation_20261204/verify_client_startup.py \
  --evidence ../../outputs/v3-rtserv2-client-2026-12-04 \
  --out /absolute/new-audit.json
```

The Dockerfile is a reproducible recipe using the separately identified existing base; the measured image was created by committing the completed isolated package-install container. Resolved package versions and build logs are retained privately. Rebuilding later is not claimed to reproduce an identical image digest.
