# MULTI acquisition and isolated client connection — 4 December

Saved: [verified GitHub/Drive recovery](V3-MULTI-CLIENT-BACKUP-2026-12-04.md).

**A suitable client family and a documented same-platform toolchain are identified, but no licensed client executable has been obtained or tested.** The new loopback relay passes an actual native-agent exchange in the isolated bootloader emulator. This is transport preparation, not INDRT2 negotiation, application admission, load/start or V3 activation.

Starting checkpoint: `d55fd71b8dd9a7b91f831d058c79035b2a8c5964`, branch `v2-ux`, initially clean. Original firmware, installed V1/V2, separate V4 work and the car were unchanged. No vendor form was submitted, agreement accepted, installer downloaded or license installed.

## Acquisition and compatibility decision

The exact retained bootloader identifies INTEGRITY11.0.4 and INDRT2v2.0.47; its original native availability reply explicitly requests rtserv2. These identities and the2 MiB download reservation are from the [preceding native evidence](V3-AGENT-EXTERNAL-CONTRACT-2026-12-04.md), not inferred from a generic manual.

| Source checked | What it establishes | What it does not establish |
|---|---|---|
|[Official GHS Downloads](https://support.ghs.com/downloads/)|Redirects unauthenticated access to login. The owner separately reports that signed-in access requires a recognized company/license agreement.|No public installer URL, download entitlement or compatible release was obtained.|
|[Official GHS contact](https://www.ghs.com/contact/email.php) and [license information](https://support.ghs.com/licensing/request-and-install-licenses/)|Vendor acquisition/request routes; host tools and RTOS development have licensing requirements.|Creating an account alone does not establish entitlement. No claim that rtserv2 alone requires a particular license feature was verified.|
|[Candera i.MX6 prerequisites](https://doc316en.candera.eu/books/target-setup-for-imx6-integrity-setup/page/imx6-integrity-prerequisites)|Documents a tested combination: MULTI6.1.6, compiler2014.1.6 plus patch9431, ARM INTEGRITY11.0.4, i.MX6 SABRE Automotive BSP and Vivante stack. Tools are explicitly excluded from its delivery and sourced from GHS.|This is a concrete candidate release, not certification against our receiver's agentv2.0.47 or its OEM configuration. It does not supply the client.|
|[Candera i.MX6 application workflow](https://doc316en.candera.eu/books/target-setup-for-imx6-integrity-setup/page/running-the-player-demo-application-on-imx6-integrity)|Uses rtserv2 after its own monolith is loaded to RAM through a probe; references int1104.|Not a Supra boot or standalone application-loader procedure. No hardware purchase/probe use proposed.|
|[ADaC evaluation process](https://adac.jp/eng/service/rental/ghs_rental.html)|Describes a30-day evaluation process including agreement, application, download information and license issuance.|No immediate binary download; availability for this owner, region, old release and use remains unconfirmed.|
|[Elektrobit evaluation](https://www.elektrobit.com/products/ecu/eb-tresos/evaluation-package/)|Lists an ARM MULTI toolchain for one AUTOSAR target; evaluation access requires approval.|Its stated package contents do not establish inclusion of rtserv2 or an INTEGRITY SDK. Not a demonstrated alternative source.|
|[GHS Sitara evaluation](https://ghs.com/contact/sitara_eval.php)|A separate evaluation request for a TI AM263x µ-velOSity SDK.|Different platform/RTOS; no evidence it supplies this INDRT2 client. Not selected.|

The bounded search covered vendor downloads/licensing, exact INTEGRITY11.0.4 and int1104 references, GHS/NXP/Renesas evaluation references, Candera's matching platform, ADaC and Elektrobit partner routes, and public INDRT2 client references. No verified freely downloadable compatible client or open-source replacement was located. This does not establish that none exists. The owner's reported account rejection is an acquisition prerequisite, not a receiver failure.

The concrete acquisition request is: **MULTI/rtserv2 supporting ARM32 INTEGRITY11.0.4, target INDRT2v2.0.47 over UDP; evaluate MULTI6.1.6 or a vendor-confirmed compatible later release. For application construction, include the matching INTEGRITY headers/libraries, integration tool `intex`, target configuration and a licensed host environment.** Compiler patch9431 is the cited partner's tested combination, not an independently established receiver requirement.

[Current official MULTI host information](https://www.ghs.com/products/MULTI_IDE.html) lists Linux and Windows. A native macOS client was not established. The eventual licensed host must access the relay's localhost endpoint in the same network namespace, or use a separately qualified local-only VM/container forward. A VM's own127.0.0.1 is not automatically the Mac endpoint. No external interface was opened to work around this.

## Supplied reference documents

The owner's [MULTI Debugging manual mirror](https://studylib.net/doc/27446691/debug), MULTI7 document set dated1 March2017, chapter4 pp61–70, explains that an INDRT2-capable MULTI distribution includes rtserv2. It describes INTEGRITY10+ run-mode connections, dynamic address-space downloads, default UDP2220 and custom hostname/port connections. This supports the command shape `rtserv2 -log=client.log 127.0.0.1:PORT` once an actual compatible installation is available; it is not a test of that executable or release.

The owner's [INTEGRITY Development Guide mirror](https://pdfcoffee.com/dev-guide-pdf-free.html), INTEGRITY11.7 document set dated9 August2018, §5.5 pp77–79, describes dynamic-download ELF applications composed of virtual address spaces without an included kernel, built through `intex`. The current adapter's raw patch component is not that application format. The guide supplies a packaging workflow, not receiver-specific symbols, target libraries, supported graphics hooks or executable admission.

[Qt's official dynamic-download instructions](https://doc.qt.io/qt-6/integrity-building-and-flashing-dd-project.html) provide a concrete MULTI connect/load/start/unload example for another board and Windows host. Its task names, memory sizes and board configuration were not copied into the Supra experiment. The prior owner-supplied RTI guide remains separately retained. None of these references contains the needed client binary.

## Implemented relay and measured result

`tools/v3_activation_20261204/agent_udp_relay.py` supplies a real loopback UDP endpoint for a separately installed client. It transports opaque payloads to the native agent via QEMU's private Ethernet socket, using the existing disclosed DHCP/ARP fixture. It does not implement INDRT2, generate loading commands, replace a receiver agent or accept a physical-network destination.

The relay pins one client endpoint and one emulator peer, checks IPv4/UDP lengths/checksums and expected endpoints, refuses fragments and payloads outside1–1472 bytes, and records ordered original datagrams and frames with monotonic times/hashes. Native IPv4 UDP checksum omission is accepted and remains visible in the raw bytes. Readiness follows a native configured-address ARP and one-second settling interval; it is not a client handshake. Defaults:45-second lifetime,2000 records and4 MiB raw evidence budget. Configuration is capped at60seconds,10000 records and16MiB. Evidence exhaustion stops forwarding before an unrecorded transmission. Metadata is separately bounded by the record count; the byte limit is not represented as a combined disk-space guarantee. No overwrites or unrelated process cleanup are allowed.

The extended `observe_boot_agent.py` keeps original inputs and the previously disclosed cache-model edit, GPIO layout4 and32MiB flash model. Two read-only startup observation points execute before detachment; subsequent client queries use normal native Ethernet processing, with no per-query debugger calls/writes. This remains the standalone GP bootloader environment, not the normal paired graphics application. The physical board identity remains unverified.

Authoritative private run: `outputs/v3-multi-client-2026-12-04/relay-b`. Independent audit: `relay-audit-b.json`.

| Measurement | Result |
|---|---|
|Distinct external host requests in QEMU PCAP|2: printable legacy inquiries, each captured in order|
|Native replies after each request|2 +2; all4 payloads delivered unchanged to the client socket|
|Complete PCAP records|21|
|Modeled DHCP responses|2, matched to native Discover/Request|
|Native-address readiness|5.833seconds after helper creation|
|Whole measured run|7.957seconds; only owned emulator stopped; sockets closed|
|Original section hashes|All8 match; disposable image matches exactly the one disclosed cache edit|
|INDRT2 session / application load or start|Not tested|

The legacy availability reply has no request identifier. Accordingly, the checker verifies two distinct request bytes, capture order, a drained interval, native replies in each serialized window and byte-for-byte socket correspondence. It does not claim protocol transaction correlation beyond that measured control.

### Failed initial control retained

`relay-a` generated two host requests but consumed two native replies to the first inquiry. The runner initially reported success, yet the independent PCAP audit caught that its second transmitted frame was absent from the final PCAP: QEMU was stopped before processing it. `relay-audit-a.json` and `verify-client-relay-a.py` retain the failure and checker identity. This is a test sequencing failure, not receiver rejection or an accepted two-request result. The corrected control drains duplicate replies and validates each distinct request and its subsequent response window before shutdown. No earlier evidence was overwritten.

Five offline control groups pass: opaque/different payloads, size/checksum/truncation/fragment bounds; real host-socket exchanges and pinned peer/client behavior; duration expiry without readiness; evidence-budget refusal before forwarding; evidence overwrite refusal. Socket closure and endpoint reuse pass. Modeled host replies in those controls are distinct from native QEMU reply evidence. Unsupported multicast/other startup frames are recorded and counted, not mistaken for missing agent replies.

## Next executable milestone and physical requirement

The immediate prerequisite is an actual usable rtserv2/MULTI installation on a supported host. Preserve its source, version and hashes privately; confirm its documented command syntax and host networking. Then connect through the prepared endpoint and record actual negotiation, reported kernel identity and loading capabilities. If an ordinary dynamic-download application is admitted, a small SDK-built address-space load/start/unload control should precede V3 integration. Neither stage has been executed, and generic2MiB reservation is not acceptance.

The existing V3 implementation changes11 application regions, including state allocation before construction and upload/removal/render callbacks. A separate downloaded task alone does not install those changes. Even successful rtserv2 loading would leave a supported way to enter the normal graphics environment, register equivalent callbacks/owned state, preserve factory behavior and unload/restore. See the [exact demonstrated modifications](HUD-DASHBOARD-CONTENTION-2026-12-04.md#actual-modifications-and-physical-activation-requirements).

**No V3 code has been loaded or started by this route.** Client acquisition remains unresolved; receiver module admission and normal-HMI integration remain subsequent measured requirements. No physical boot entry, RAM write, firmware flash, service restart, startup change or vehicle test is prepared or authorized by this result.
