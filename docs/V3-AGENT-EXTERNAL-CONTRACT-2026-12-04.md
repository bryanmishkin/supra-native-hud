# External boot-agent reachability — 4 December

Saved: [verified GitHub/Drive recovery](V3-AGENT-NETWORK-BACKUP-2026-12-04.md).

**The original receiver development agent now replies to an external inquiry in the isolated emulator.** Two serial boots receive the native response `INDRT2 protocol required. Use rtserv2 to connect!` followed by `Connection is currently available.` A modeled DHCP server, using ordinary network packets, supplies the missing address configuration. No address, selector, readiness flag or admission result was written into the guest by the observer.

This resolves an actual network activation condition. **It does not demonstrate executable loading, a supported RAM application loader, V3 activation, normal-HMI integration or a physical deployment procedure.** The experiment sent only DHCP/ARP traffic and a printable protocol inquiry. It did not transfer a program or connect a development client.

## Exact scope and controls

Inputs and board assumptions are the same as the [boot-agent startup report](V3-BOOT-AGENT-2026-12-04.md): all eight original GP bootloader sections from FLSL00005ffa.007_001_001, matched through the retained Toyota package provenance. Main-section SHA256: `fb64a8cad28ecb8ebe3091e491d51344ee1ae137d31a1a0616319505e24e2340`.

This is a standalone GP boot, with modeled layout4 GPIO identification and32 MiB CFI, not a measured Supra board identity. The disposable image retains the previously disclosed one-byte CPU-cache compatibility change at40934593 (`0a` → `ea`). It must not be described as a wholly unmodified emulator image. Original inputs, native address configuration, driver selection and command admission remain unchanged. No FP, normal graphics application, populated vehicle flash environment or physical network is attached.

The observer uses instruction breakpoints and reads only. It never invokes a native callback or writes guest memory/registers. Inquiry traffic is generated outside QEMU and enters through its ordinary simulated Ethernet device. All host sockets bind/connect to loopback; the helper has no physical-interface or arbitrary remote-destination option. Only the test's own process and sockets are stopped. V1/V2, V4 and the car are unchanged.

## Actual driver and configuration owner

The earlier descriptor-getter findings did not establish which driver was selected. Original admission helpers now distinguish them:

| Original helper / descriptor | Name | Return |
|---|---|---|
|4081b7c0 /4096a32c|VirtualDebug|0x5c|
|4081b7c0 /40974fd8|StandardIODevice|0x5c|
|4081b9d4 /4096a330|VirtualDebugV2|0x5c|
|4081b9d4 /409711c0|FEC|0|

The initialized table at43225f80 actually contains one driver, type2 FEC; the connection count at431ea4d8 is1. StandardIODevice does not reach its constructor in this configuration. An unhit EtherDev-lookup breakpoint therefore does not prove a missing EtherDev device. The older Ethernet-agent array at4381dc7c is empty, but that separate path is not the selected FEC driver.

Actual external receive callback40818c52 runs with owner431eb600. At owner+158, the initial state/index/MAC-pointer/address are2,0,4381d6c8,0. Global configured port/interface4096a324 holds2220/0. A zero address at owner+164 causes the original receive logic to skip its development-agent IPv4 handling; the packet instead reaches the ordinary IP stack.

The address comes from a real initialized configuration owner:

1. FEC setup calls40906cd6 at4081b5f8.
2. Wrapper40906ada requests property0x78 for interface0 through the actual handle at43a95130+4.
3. Original object-property dispatch4092430c calls408537a9 on owner433daa18, whose installed getter slot+14 contains that exact callback.
4. Getter408537a8 reads interface data at4096a42c, stride0x32c, address field+8. It initially returns status0 and value0, observed at4081b5fc.
5. FEC setup copies that value into owner+164. Native management code4081a33c–4081a356 also contains the refresh path; that management callback's individual scheduling was not separately measured.

The zero is therefore an observed configuration value, not a fabricated failure return or an unexplained networking symptom.

## External DHCP supplies the missing value

The native receiver emits a DHCP Discover. The isolated host fixture responds with an Offer for192.0.2.2, then acknowledges the receiver's Request. Server192.0.2.1 and the offered address are documentation-network values used only within the emulator link. The fixture does not route traffic. Exact original requests, modeled replies, ARP and inquiry packets are retained with ordered timestamps, hashes and QEMU PCAP provenance.

In `external-inquiry-l`, original TCP/IP code calls40906e98 from408b8908, interface0, value`020200c0` (native integer0xc0000202). That wrapper supplies configuration property0x78. Original setter408539e0 stores the corresponding interface address; its code and registration are retained. The later native FEC owner and configuration table both contain0xc0000202. This is normal packet-driven native publication, not a direct host write to either field.

The helper waits one second after observing a native nonzero ARP address before its DHCP-control inquiry. Both measured positive boots accept the same printable `help\n` request and return the native protocol/availability response from UDP2220. The inquiry is bounded to at most five identical requests and40 seconds for the whole helper. DHCP responses are capped at10. Neither counter is a claim about all possible startup timing.

| Retained run | Measured result | Scope |
|---|---|---|
|external-inquiry-i|Initial native property0; exact inquiry reaches FEC; one ICMP port-unreachable; no agent reply|No DHCP fixture; negative network-configuration control|
|external-inquiry-k|Native configuration-owner trace; two DHCP replies; FEC address becomes192.0.2.2; one exact native agent reply|External agent reachability|
|external-inquiry-l|Actual address-publication caller captured; same FEC address and exact agent reply|Independent serial reproduction and publisher evidence|

Each positive PCAP has18 complete records, two modeled DHCP replies, one inquiry and one agent UDP response; no ICMP rejection. The negative control has13 records, one inquiry and one correlated ICMP rejection. Received inquiry bytes match the original external Ethernet frame exactly, with the device's additional four CRC bytes explicitly accounted for.

## Validation and preserved failures

`verify_agent_inquiry.py` checks original section hashes, the entire disposable image against the one allowed compatibility edit, exact observer/helper identities, initialized owner/driver selection, PCAP completeness, raw-packet provenance, IP checksums and source/destination/payload correspondence. IPv4 UDP checksum omission is recorded separately; the native agent response has a zero UDP checksum. It is not mislabeled a checksum-validated UDP payload.

Nine unique native controls execute original code with no callee replacements: four driver-admission cases, three legacy-classifier cases, and two original configuration-getter cases including rejection of interface5. Three packet-framing controls and four DHCP malformed-input controls also pass. The native classifier controls establish only their bounded local behavior; external reachability comes from the actual boot/packet evidence.

Authoritative audits: `inquiry-audit-i.json`, `inquiry-audit-k2.json`, `inquiry-audit-l.json`. `inquiry-audit-a.json` retains the earlier FEC-only negative audit. Original failed runs remain unchanged:

- a/b: initial peer lacked valid configured addressing or ARP participation; harness limitations.
- c: captured ICMP response, but the first checker used the wrong quoted-port offset.
- d/e: observation points belonged to a separate unselected agent/descriptor path.
- g: the address getter was reached successfully; the observer then waited for driver startup that had already occurred. The failed whole-run assertion is preserved. h/i correct the observation order.
- j: one AutoIP-publication candidate was not reached during its30-second observation; the configuration table remained zero. This is not universal absence of address publication. The DHCP result supersedes the tentative configuration blocker.
- First k audit: incorrectly required a nonzero UDP checksum. The native IPv4 response legitimately omits it; original failure/source remain saved, and k2 applies the correct check.

No negative result was converted into an externally successful loader claim.

## Owner-supplied RTI manual and bootloader layout

The supplied [RTI Connext7.7 embedded-systems guide, sections3.1 and3.2.3–3.2.5](https://community.rti.com/static/documentation/connext-dds/7.7.0/doc/manuals/connext_dds_professional/getting_started_platforms/embedded_systems_addendum/RTI_ConnextDDS_CoreLibraries_GettingStarted_EmbeddedSystemsAddendum.pdf) documents an INDRT2 connection using `rtserv2 -port udp@<target>`, module loading into separate address spaces, and starting an application's Initial task. Its example first builds a kernel with configured download/core capacity. It supplies client-side workflow, not the client executable, wire protocol, or a Supra-specific admission/integration guarantee. No kernel rebuild from that example was applied.

That concrete prerequisite prompted a new check of the **bootloader**, not a repeat of the normal application's closed loader census. `inspect_agent_layout.py` validates all58 linked section records in original metadata40943e80:

| Bootloader record | Start | Bytes |
|---|---|---|
|`.loadertext`|40943e20|0|
|`.download`|453f8e00|0|
|`.mr_rwe__download`|453f9000|2,097,152|
|`.mr__core`|455f9000|2,097,152|

Thus this bootloader has a nonzero2 MiB download-region reservation. Do not transpose the normal application's zero-region result onto it, or treat the zero `.download` payload alone as absence. Conversely, linked metadata does not establish that the external agent will allocate, admit or start a module in that region. It says nothing about loading the complete normal graphics application or integrating the11-region V3 changes. Private result: `agent-layout-a.json`.

## Remaining activation requirement

The strongest tested lead is now a **reachable native INDRT2 agent in the matching bootloader emulator**, rather than a configured port or a skipped initializer. Its own reply calls for `rtserv2`. No matching installation was found in the retained project, Downloads, Applications or the host's indexed filename search. Those searches are limited to available local/indexed material; they do not establish vendor unavailability.

The next justified experiment needs a compatible, licensed client plus verification of the documented load/start workflow against this receiver, or equivalent concrete native contract evidence. The owner's manual supplies workflow instructions; an actual client is still unavailable locally. The test would connect only to this isolated emulator and establish whether the agent admits and starts an appropriate volatile image. **The inquiry and reserved region do not establish that the agent supports that operation, nor that a generic MULTI example applies to this target.** No improvised executable transfer or client-validation bypass was attempted.

Physical activation still additionally requires:

- A verified way to enter and leave this actual receiver boot environment without changing flashed inputs or disrupting installed V1/V2. No physical entry/recovery procedure is qualified here.
- An admitted image format, memory/ownership contract and native start/handoff into the normal graphics environment. Standalone boot-agent reachability supplies none of these by itself.
- Integration of the [actual11-region adapter](HUD-DASHBOARD-CONTENTION-2026-12-04.md#actual-modifications-and-physical-activation-requirements): larger RIC state before construction, upload/removal callbacks, graphics-task rendering and resource lifecycle. A separately loaded task alone does not supply those modifications.
- Target-runtime arbitration, unload/recovery and physical board/version validation under separately authorized work.

No stock external full-area dashboard route or deployable non-flashing V3 package has been demonstrated. This result removes a concrete emulator network obstacle; it does not complete the activation objective or prove universal impossibility.

Private evidence root: `outputs/v3-boot-agent-activation-2026-12-04/`. [Runnable commands and controls](../tools/v3_activation_20261204/README.md#external-agent-inquiry). Preserve original firmware and captured native objects outside Git.
