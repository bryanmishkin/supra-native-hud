# Non-flashing activation evidence

These tools inspect disposable emulator state and execute bounded original-code
fixtures. They do not connect to a vehicle, install a component, or provide an
application loader. See [findings and activation boundary](../../docs/V3-NONFLASH-ACTIVATION-2026-12-04.md).

- `observe_names.py`: read-only paired-emulator OS ResourceManager observation.
  Uses the established local debugger port and a temporary instruction
  breakpoint, removed before reading. No memory/register writes or native calls.
- `audit_names.py`: replays the original hash/lookup against the captured owner,
  buckets and records, with a fresh CPU context per independent lookup. Asserts
  exact original inputs and complete-display cleanup. It does not simulate a
  server or an executable admission result.
- `verify_services.py`: executes Supra GALcore's registration prefix and the
  retained Mid Dynamic Loader initializer/task prefixes. Every modeled OS
  boundary is recorded. Validates native boot tables and section metadata.
  Neither modeled task creation nor a reached registration call establishes
  external accessibility or acceptance of an uploaded application.

From the repository, using existing private inputs:

```sh
../analysis-venv/bin/python tools/v3_activation_20261204/audit_names.py \
  --workspace ../.. \
  --run ../../outputs/v3-nonflash-activation-2026-12-04/paired-a \
  --output /absolute/new/namespace-review.json
../analysis-venv/bin/python tools/v3_activation_20261204/verify_services.py \
  --workspace ../.. --output /absolute/new/service-review
```

Both output destinations must be new; create their parent directories first.
The already completed paired observation need not be rerun for native lookup or
service-prefix validation. Its frozen observer is in `paired-a/source/` and its
original run configuration/console remain private. To obtain a genuinely new
snapshot, use the existing `stock-service-environment/prepare.py`/`run.py`
workflow with this observer and a new isolated directory, serially with any
other paired run. Never overwrite a completed scene directory.

Successful evidence: `namespace-with-loader-server.json`, `services-final/report.json`.
The original lookup-context failure and traced controls remain retained. No
firmware, profile, descriptor payloads or generated binaries belong in Git.

## Boot and programming admission follow-up

[Measured result and remaining activation requirement](../../docs/V3-BOOT-ADMISSION-2026-12-04.md).
These tools never access a device or execute a flash-programming routine:

- `inspect_boot_packages.py` verifies the six selected package members against
  the retained archive listing, decodes NRV segments, then decodes the embedded
  eight-section GP bootloader. The native header uses a section count at +0x0c
  and records at +0x10. `--norboot` identifies the older reference tool for
  provenance; its incorrect count-as-offset parser is not executed.
- `verify_boot_source.py` runs original boot-manager copying/decompression to
  the pre-jump boundary. UART, timer, cache/MMU, secondary-worker management and
  board-shutdown boundaries are modeled and logged. Original NOR sources are
  read-only. It verifies eight bootloader and16 application sections exactly;
  it neither admits custom code nor performs a complete kernel boot.
- `verify_download_ranges.py` executes26 original-code range/predicate/receive
  controls. The four receive tests use disclosed synthetic role/status/request
  data. Native checks remain intact. Only logging/forwarding/outbound delivery
  boundaries are modeled; no physical connection or programming is performed.

Run from the repository with existing retained inputs and new output directories:

```sh
../analysis-venv/bin/python tools/v3_activation_20261204/inspect_boot_packages.py \
  --input ../../outputs/v3-receiver-boot-admission-2026-12-04/exact \
  --listing ../../outputs/hud-full-archive-2026-11-30/archive-list.txt \
  --unpacker ../hmiemu-reference/hmiemu/setup/swfl_unpack.py \
  --norboot ../hmiemu-reference/hmiemu/setup/norboot_unpack.py \
  --out /absolute/new/decoded
../analysis-venv/bin/python tools/v3_activation_20261204/verify_boot_source.py \
  --decoded /absolute/new/decoded \
  --supra008 ../../outputs/hud-external-command-2026-11-30/decoded008 \
  --out /absolute/new/native-boot
../analysis-venv/bin/python tools/v3_activation_20261204/verify_download_ranges.py \
  --decoded /absolute/new/decoded --out /absolute/new/admission
```

All three tools refuse existing output directories. Original `decoded` and
`decoded-b` are retained exploratory decoder results; `decoded-c`, `native-b`
and `admission-a` contain the successful follow-up. The old reference unpacker's
zero-section output is a parser limitation, not native rejection. Static source
addresses and final runtime addresses are distinguished in the report.

## Bootloader agent startup

[Native results and activation boundary](../../docs/V3-BOOT-AGENT-2026-12-04.md).

- `verify_boot_agent.py`: original early walker/device constructors, descriptor
  getters, hardware-ID flash-size selection and GIPC constructor/property tests.
  Models only fixture memory/CPU inputs; no native callee substitution.
- `observe_boot_agent.py`: serial, bounded isolated GP boot. Optional one-byte
  cache compatibility edit; modeled clocks, CFI and GPIO identification inputs.
  The observer cannot send memory/register writes or injected calls. `driver`
  checks original initialization; `regions` records actual registration results;
  `gipc` records lookup/property/module results. All network sockets are loopback.
  Only its own QEMU process is stopped. No vehicle or other running emulator is used.
- `audit_boot_agent.py`: reads saved source/image hashes, native events, console
  outcomes and complete PCAP records. Checks exactly one disclosed image-byte
  change and unchanged original sections. It makes no connection.

Use new private output paths; each tool refuses existing results:

```sh
../analysis-venv/bin/python tools/v3_activation_20261204/verify_boot_agent.py \
  --decoded ../../outputs/v3-receiver-boot-admission-2026-12-04/decoded-c \
  --out /absolute/new/native
../analysis-venv/bin/python tools/v3_activation_20261204/observe_boot_agent.py \
  --workspace ../.. \
  --decoded ../../outputs/v3-receiver-boot-admission-2026-12-04/decoded-c \
  --out /absolute/new/boot --cache-model --board-model \
  --layout 4 --flash-mib 32 --observe driver
../analysis-venv/bin/python tools/v3_activation_20261204/audit_boot_agent.py \
  --evidence ../../outputs/v3-boot-agent-activation-2026-12-04 \
  --out /absolute/new/audit.json
```

For the preserved duplicate-region control use `--layout 0 --flash-mib 128
--observe regions`. For the GIPC condition use layout4/32 MiB with `--observe gipc`. These are test configurations, not
verified physical-board settings. Without the optional inquiry flags below,
these startup commands send no host packet, application or dashboard.
Native boot success is not a loading demonstration.

## External agent inquiry

[Measured external response, native address publication and remaining requirements](../../docs/V3-AGENT-EXTERNAL-CONTRACT-2026-12-04.md).

- `boot_agent_probe.py` sends only a printable `help` inquiry to UDP2220 over the
  isolated loopback Ethernet link. It learns the native peer address from ARP,
  provides ARP replies for its own address, and retains exact packets and timing.
  `--dhcp-model` enables a disclosed, bounded DHCP Offer/ACK fixture. No physical
  interface, arbitrary remote target, program transfer or memory command exists.
- `observe_boot_agent.py` freezes its source/helper with the run manifest.
  `fec-owner` observes the actual configuration property owner then external FEC
  reception. `dhcp-publication` observes the native address setter and its caller
  then reception. `fec-rx` and `fec-property` are narrower observations. Earlier
  `rx-gate`, `bindings` and `autoip` modes preserve specific unhit-path controls;
  they are not preferred positive tests or automatic absence proofs.
- `verify_agent_inquiry.py` is network-free. It verifies the entire image/source
  provenance, actual native owner, raw packets/PCAP and response; executes nine
  original-code controls; checks malformed packet/DHCP inputs. `--expect available`
  requires the actual agent response and matched DHCP exchange. The default
  requires the saved no-DHCP ICMP-negative control. Both explicitly report that
  executable admission and V3 activation were not demonstrated.

Run boots serially, with new private output directories:

```sh
../analysis-venv/bin/python tools/v3_activation_20261204/observe_boot_agent.py \
  --workspace ../.. \
  --decoded ../../outputs/v3-receiver-boot-admission-2026-12-04/decoded-c \
  --out /absolute/new/agent-dhcp --cache-model --board-model \
  --layout 4 --flash-mib 32 --observe fec-owner --legacy-inquiry --dhcp-model
../analysis-venv/bin/python tools/v3_activation_20261204/verify_agent_inquiry.py \
  --run /absolute/new/agent-dhcp --expect available --out /absolute/new/audit.json
```

For native publisher observation use `--observe dhcp-publication`. For the
negative control omit `--dhcp-model` and omit `--expect available`. The observer
never sets the IP configuration itself. The native agent responds only after
the modeled DHCP exchange publishes the address through original receiver code.
The inquiry is not a compatible `rtserv2` client and cannot load an application.

Authoritative existing runs are `external-inquiry-i` (negative),
`external-inquiry-k` (owner/DHCP/response), and `external-inquiry-l`
(publisher/DHCP/response) under the boot-agent private evidence root. Audits are
`inquiry-audit-i.json`, `inquiry-audit-k2.json`, and `inquiry-audit-l.json`.
All failed controls, earlier checker mistakes and exact source versions remain
private; do not overwrite them or put captured native objects/firmware in Git.

The owner-supplied RTI loading instructions prompted an exact **bootloader**
layout check, distinct from the earlier normal-application loader census:

```sh
../analysis-venv/bin/python tools/v3_activation_20261204/inspect_agent_layout.py \
  --decoded ../../outputs/v3-receiver-boot-admission-2026-12-04/decoded-c \
  --out /absolute/new/agent-layout.json
```

This validates all58 linked metadata records and reports the2 MiB
`.mr_rwe__download` reservation. It does not allocate memory, admit a module,
call a loader or prove that our complete graphics application fits/starts.
Authoritative private result: `agent-layout-a.json`.

## Licensed client preparation

[Acquisition, compatibility and measured relay result](../../docs/V3-MULTI-CLIENT-2026-12-04.md).
The same-platform published toolchain is MULTI6.1.6/ARM INTEGRITY11.0.4;
compatibility with the receiver's exact INDRT2v2.0.47 is not yet tested. Official
downloads require recognized entitlement; no client binary is included here.

`agent_udp_relay.py` exposes one loopback UDP endpoint for a separately installed
client. It is an Ethernet/UDP relay, not rtserv2 or a loader. It uses the existing
isolated DHCP/ARP model, pins one client, preserves raw evidence and limits
duration/data. Only unfragmented1–1472-byte UDP payloads are supported. Larger or
fragmented client traffic would be an explicit unimplemented transport boundary.

Run the serial native transport control in a new private directory:

```sh
../analysis-venv/bin/python tools/v3_activation_20261204/observe_boot_agent.py \
  --workspace ../.. \
  --decoded ../../outputs/v3-receiver-boot-admission-2026-12-04/decoded-c \
  --out /absolute/new/client-relay --cache-model --board-model \
  --layout 4 --flash-mib 32 --observe driver --dhcp-model \
  --client-relay --relay-control
../analysis-venv/bin/python tools/v3_activation_20261204/verify_client_relay.py \
  --run /absolute/new/client-relay --out /absolute/new/relay-audit.json
```

Authoritative run `outputs/v3-multi-client-2026-12-04/relay-b` has two distinct
host inquiries, each followed by two native replies;21 complete PCAP records.
The initial `relay-a` runner consumed a duplicate response too early and stopped
before the second request reached the PCAP. Its failed independent audit and
source are preserved. The checker now validates ordered distinct request windows.
Five separate host-only control groups exercise framing, real socket forwarding,
peer ownership, duration/data bounds, cleanup and overwrite refusal.

For a future licensed-client handshake, omit `--relay-control`, optionally choose
`--relay-port PORT`, and wait for `relay-ready.json`. Lifetime defaults to45seconds
and is capped at60seconds. The documented MULTI custom connection shape is
`rtserv2 -log=client.log 127.0.0.1:PORT`; confirm it with the acquired release.
No client invocation has been tested. A Linux/Windows VM needs a separately
qualified local connection to the host endpoint; its localhost is not the Mac's.
The bounded window is for initial connection qualification, not a promise that
a complete application download fits. No receiver program is supplied or loaded.
