# Actual compiler linkage and the next host requirement

The normal MULTI linker accepted the companion compiler and generated the installation link. The unchanged `rtserv2` now reports **`No licenses available for rtserv`**, exits with status 1 and sends no target datagrams. The previous missing-linkage problem is resolved. Receiver negotiation, executable loading and V3 activation remain untested by this client.

Starting checkpoint: `abb20720868cd66d4a7793a3e336f3f566d7f57b`, clean `v2-ux`. All experiments used a separately named, non-root, network-none Wine container. No car connection, firmware or V1/V2/V4 change occurred. The container was stopped after exporting evidence and the linked IDE copy. Original tools and inputs remain unchanged.

## Compiler acquisition and normal linkage

The pinned source repository has the actual companion installation at [TL120A_Cplr/tools](https://github.com/chenfbox2/NxtrEps_RH850_FORD_T3T6/tree/5f187e829b5fa854934572e31937692566c75c01/TL120A_Cplr/tools). Its identity is Compiler2015.1.7 for **V800/RH850**, with Probe5.2.2. Its release notes explicitly list MULTI6.1.6 as supported. This establishes a host-linkage candidate, not an ARM compiler suitable for the receiver application.

All 3,238 selected tool files (668,874,730 bytes) were acquired and independently checked against the complete pinned compiler tree `f0793b88e5d34824f59f9c7995a1df154df74d66`, file sizes, Git blob identities and SHA-256. The other installation's `tools/config/license.cfg` was deliberately excluded; it is not a software dependency or an entitlement for this user. No license keys or external license server settings were imported.

The owner's 57-file IDE selection omitted its original `.about`. The exact 38-byte file was obtained from the same pinned IDE revision, independently verified and added only to the disposable IDE copy. Git blob: `c8f1570c2d156f335f4f5a8fdcac929fcec5a66e`; SHA-256: `6e4e5d6054154db44656af1338b4ea7cd590162b382e5daf9b42b8e17fa6db19`.

The matching vendor `edit.pdf`, printed page 173, documents running `gcomplink` with the IDE and compiler directories. [The vendor distributor's installation instructions](https://adac.jp/support/ghs/inst_guide/inst-guide-ginst.html) also describe this procedure. The unchanged `gcomplink.exe` was executed with:

```text
gcomplink.exe Z:\tmp\client-home\ide Z:\evidence\compiler-source\tools
```

The actual dialog requested confirmation. Ordinary mouse confirmation in the private virtual display produced **“Successfully linked IDE to compiler”** and the native-generated `.redirect_tools` containing `Z:\evidence\compiler-source\tools`. Its SHA-256 is `3746dac7a292e18e8d1412f41b27f633f978830f9103e8a8e2552c19d2d68f7d`. Before/after inventories show this was the only linker-created change; all executables, libraries and compatibility metadata retained their original bytes.

The GUI process did not exit before the 45-second harness deadline. Do not claim a clean `gcomplink` exit. The native acknowledgment, generated configuration, complete file comparison and subsequent client behavior establish the installation change. Earlier 20-second and unconfirmed 45-second timeouts, initial UI dependency failure and screenshots are retained separately.

## Actual linked-client execution

The existing bounded observer was reused unchanged, with an inert loopback UDP recorder that sends no replies. It is not an emulator or a protocol substitute. Both observations retained the exact client SHA-256 `73212b7f4311d632b0c0062a23f2caf838017a14e42170db3aa04452df1d0255`.

| Observation | Duration | Exit before cleanup | Target datagrams | Native result |
| --- | ---: | ---: | ---: | --- |
| `linked-connect` | 15.003 s | 1 | 0 | No licenses available for rtserv |
| `linked-connect-30` | 30.003 s | 1 | 0 | No licenses available for rtserv |

Both logs explicitly report `GHS_LMHOST = N/A`, `GHS_LMPORT = N/A`, the IDE license configuration path and `C:\ghs\licenses`. Neither contains the previous distribution-linkage error. The observation limits were not exceeded and the client exited before cleanup. This is an observed license failure in this installation, not a receiver rejection or a finding about licenses on other machines.

The independent audit verifies all compiler payloads, all 59 files in the exported linked IDE, the unchanged client, generated linkage and both bounded results. Six negative controls reject changed-client, unexpected-traffic, non-loopback-target, truncated-window, old-linkage-error and cleanup-killed-client evidence. Source:

- `tools/v3_activation_20261204/link_companion.py`: bounded execution of the normal vendor linker, retaining changes and timeout state.
- `tools/v3_activation_20261204/verify_linkage.py`: saved-evidence audit; no executable or network activity.
- Existing `probe_client_startup.py`: unchanged client startup observation.

```sh
python3 tools/v3_activation_20261204/verify_linkage.py \
  --evidence ../../outputs/v3-rtserv2-linkage-2026-12-04 \
  --prior ../../outputs/v3-rtserv2-client-2026-12-04 \
  --out /path/to/new-verification.json
```

The output must be new. No new QEMU run was justified: the unmodified host client terminates before sending anything to a target.

## Exact next requirement and deployment scope

No additional compiler download is needed to reproduce the resolved **host linkage**. A valid license covering the **`rtserv` feature for MULTI6.1.6 / RTserv2 INDRT2 v2.1.0** is the next requirement. The receiver agent's retained reported version is v2.0.47; compatibility between these versions remains untested.

The exact [Green Hills license request form](https://support.ghs.com/licensing/request-license/) accepts a license request; its [instructions](https://support.ghs.com/licensing/request-and-install-licenses/) describe host identification and installation. [ADaC's evaluation page](https://adac.jp/eng/service/rental/ghs_rental.html) offers a 30-day evaluation process for prospective customers, subject to its terms. Neither page proves this user's eligibility, availability of the older version, or Wine support. No request, agreement acceptance or message was sent. Choose the actual intended licensed host before generating host-bound license information; do not request a key for an ephemeral container identity.

After normal licensing is available, the next executable test is the unchanged client's handshake through the already audited isolated emulator relay. Only an observed successful session can resolve exact client/agent compatibility. A receiver-matched ARM/INTEGRITY build and application admission/start remain separate from this V800 host companion. A loaded task would still need the actual graphics ownership, upload interception, lifecycle and cleanup connections supplied by the modified-emulator adapter; generic loading does not automatically integrate those changes into normal HMI operation.

There is no newly deployable physical V3 package. Installed V1/V2, physical receiver state and firmware are unchanged. The concrete stopping condition is the observed host `rtserv` license requirement, not a missing compiler-link hypothesis or a conclusion that the receiver rejects this client.

Private evidence is retained in `outputs/v3-rtserv2-linkage-2026-12-04`: complete source manifest and payloads, acquisition script, matched manuals, successful-linkage screenshot, all failed setup attempts, actual client logs, unchanged source snapshots, container configuration/package list, linked IDE export and audit results. Proprietary payloads stay outside Git; prior [host recovery](V3-RTSERV2-HOST-BACKUP-2026-12-04.md) remains a dependency.

[Verified GitHub and private Drive recovery](V3-RTSERV2-LINKAGE-BACKUP-2026-12-04.md).

## License availability follow-up

The observed refusal is operational: the client's help works, but both actual connect attempts print the license failure, exit with status1 and send no datagrams. It is not merely a precautionary licensing check imposed by this investigation. No claim is made that every historical client build was tested.

A new scoped metadata search of Downloads, Applications, the local Codex workspace, `/opt` and `/usr/local` found only the supplied tools, copies and recovery archive. No additional installation or common-name GHS license configuration was found; the agent process has no `GHS_` environment variables. Known acquired tool directories were excluded because their identity and missing license configuration are already audited. Custom-named files or other machines remain outside this scope. No external license server was contacted.

The exact matched MULTI6 licensing manual was acquired from the same pinned IDE tree: `tools/manuals/license.pdf`, 900,123 bytes, Git blob `cea8fd0bf0286d275362310f31dc6f2bbc7bcd62`. It describes issued computer/dongle, floating and named-user licenses; it supplies no license or documented license-free connection mode. The current [GHS instructions](https://support.ghs.com/licensing/request-and-install-licenses/) likewise describe host/server-bound keys.

The [public request form](https://support.ghs.com/licensing/request-license/) is accessible without the support-download login. Its actual HTML offers `MULTI`, `MULTI/AdaMULTI 6.x or 7.x`, `ARM`, and `Temporary`. Login is described as optional prefilling; use of a personal email is described as delaying a request. **This establishes a suitable request path, not issuance, eligibility or a promised response.** A request would need to identify the `rtserv` feature, MULTI6.1.6 / RTserv2 INDRT2v2.1.0, the retained agent v2.0.47, ARM Cortex-A9/INTEGRITY context and the actual intended licensed host. No request was submitted or agreement accepted.

Searches of vendor and partner sources did not yield an immediately usable, licensed download for this combination. ADaC offers a separately issued 30-day evaluation for prospective customers. The [TI Sitara evaluation](https://ghs.com/contact/sitara_eval.php) is specifically for AM263x/µ-velOSity, and [Renesas starter-kit trials](https://community.renesas.com/mcu/rh850/f/rh850-rl78f/34116/is-it-possible-to-run-the-board-without-an-ide) are RH850 offerings; neither establishes the required ARM/INTEGRITY `rtserv` entitlement. No hardware purchase or unrelated trial registration is justified by those pages.

The immediate executable prerequisite remains an issued compatible `rtserv` license or authorized use of an existing licensed installation. A temporary/evaluation license may satisfy that requirement; a permanent purchase is not yet established as necessary. Saved public forms, parsed choices, the exact manual identity and the scoped search result are in `outputs/v3-rtserv2-license-options-2026-12-04`. No client/receiver code, installed V1/V2, V4 or vehicle state changed in this follow-up.
