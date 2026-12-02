# Capture, coding, Gold Master and composite-admission evidence audit

2026-12-02. Offline only. No vehicle connections, writes, firmware changes or packet replay.

## Executed coverage

`capture_inventory.py` enumerated every loose `.pcap`/`.pcapng`-named file under `outputs` and `work`: 162 paths / 109 content hashes. One is the QEMU/u-boot `README.pcap` text file, one is an empty failed-stress capture, and one original has a TCP gap. 106 unique files passed the strict TCP extraction routine. These totals include derived sink-only captures and synthetic/emulator evidence; they are NOT 106 independent car trips. The JSON retains every source path and exclusion.

`archive_gold_inventory.py` opened all 512 ZIP central directories, found 239 PCAP members, and read/hash-compared every member under the 64 MiB bound. Zero archive-only capture hashes, zero ZIP errors. This closes the specific possibility of an unseen PCAP hidden only in a local ZIP; it does not inspect nested ZIP contents recursively or 7z/tar members.

Across decoded loose data, service IDs were B006 (90213 messages), FFFF (10190), B002 (294), B011 (456), B001 (1908), B00E (3498), B003 (8768), B009 (46). Counts include request/response and derived capture overlap. Twenty-four B009 selection events all describe scale1, 460×237, selection1. This is the previously known Kombi contract, not evidence for a custom windshield sink. Content-hash deduplication is not event deduplication.

Every raw capture was scanned for exact `__ghs_VFSClientConnection`, `TestBmp`, `MaskImage`, `Composite`, `Candera`, `.kmz`, `/mnt/share/nav/`: zero hits. This is a literal inventory, NOT proof of absence of compressed packages, numeric references, native IPC or an opaque property format.

## Gold Master proof

All **701** files listed in `outputs/Supra-HUD-v1-Gold-Master-2026-11-17/SHA256SUMS` match. Original baseline source commit is `4c64d04ea513ee8310f3ca9921331ff8468bc780`, tag `v1.0.0-gold-master`. This preserved release is historical; `docs/V1-CURRENT-RECOVERY.json` records a later supervisor override, so Gold hashes are not assumed to describe every installed file now.

Read actual archived `source/src/standalone_wire.cpp`: `bitmapBody` uses numeric IDs `0x01000008/09`, type1, 150×36 pixels, B006 requests, profile model200. `encodeRle` accepts exactly21600 RGBA bytes. This establishes that V1 did use custom artwork, but through the numeric Guidance resource namespace, not Candera named packages. `gold-wire-flows.json` independently decodes the original committed startup capture: B006 upload/reference/remove/check calls and replies are present. B001/B002/B003 traffic is associated with the other observed endpoint `.97`; it must not be presented as additional registrations in the main receiver `.96` registry.

## Evidence matrix

| Evidence | Actually inspected/executed | Supports | Does not establish / remaining coverage |
|---|---|---|---|
| All loose PCAP-named files | Full byte hash/literal scan; strict TCP extraction, service/B009 decoding | Captured wire shapes, source deduplication, measured selection tuple | Full semantic decoding of every method; bus-wide or preboot visibility; opaque payload semantics |
| ZIP corpus |512 central directories,239 PCAP members read | No unseen ZIP-only captures | Nested archives and non-PCAP traces are separate |
| PiP handshake |`docs/PIP-NATIVE-HANDSHAKE-2026-11-19.md`, current transport source contract and actual B009 selections | ACK/selection/completion transport for captured460×237 tuple | Pixel identity or TestBmp package registration |
| V1 Gold |701 checksum matches; archived bitmap/profile source and actual wire-flow decode | Existing custom bitmap transport and ownership/recovery foundation | Arbitrary named path, composite upload or full408×132 consumer |
| Existing UDP research |`outputs/hud-root-viewport-2026-11-20/udp-corpus.json` inspected | Prior UDP/SOME-IP classification; unknown mDNS and8-byte multicast flows retained | New audit does not decode UDP semantics; literal scan covers raw bytes only |
| MOST snapshots |`tools/capture_most_snapshot.py` inspected |15-second registry/header observer with explicit scope | It sets `payloads_captured:false` and `bus_wide_capture:false`; cannot prove absence of package data elsewhere |
| HU coding guard |Actual `HUD-CODING-GUARD.md` and native branch JSON provenance | Ethernet coding value3 bypasses legacy MOST HUD flag setup | These flags cannot be treated as tested B006/B009 canvas control; no live four-flag value capture implied |
| Receiver coding |`hud-actual-coding-dependencies.../findings.json`, actual area copies | Emulator coding inputs/one-shot HUD-enable dependency already traced | Those are emulator configuration, not measured car coding; internal message0x46 is not a CAN ID |
| Serialized composite/MaskImage |`HUD-NONFLASH-EXTENSION...md` examined with path register | Native composite-loader alias registration32f3bc→308d50 and serialized-value caller32f880→virtual+bc→308e28→1ca4d6 | Parsed records/source ownership were fixtures; native provider slot+104 does not identify external producer |

## Additional data that would materially discriminate hypotheses

These are precise optional future captures, not executed remotely and not a request to modify the receiver:

1. **Stock startup producer visibility.** With parked car and normal installed V1/V2, start the existing passive interface recorder before a normal user-initiated head-unit restart; retain full snap length and both directions, start timestamps, dropped-packet statistics, and60seconds after services settle. Simultaneously save `pidin ar`, `netstat -an`, `ifconfig -a`, and the existing mount/process-map snapshot. Hypothesis: a stock named-package producer appears only during initialization and is missing from later intervals. Negative result excludes only the captured interface/time, not native receiver IPC. A laptop-only ENET capture does not guarantee HU↔receiver traffic visibility; use the established on-HU observer interface, without changing its capture scope silently.
2. **Existing navigation file import contract.** Only if the stock UI actually offers a supported import, capture a normal import of a benign valid route package while recording a before/after listing of `/mnt/share/nav`, complete passive network traffic, timestamps and navigation application logs. Hypothesis: MapImportRequest FBlock52/function0CB3 has a runtime-bound producer/target that delivers beyond HU navigation storage. Observe filename and exact endpoint; do not infer receiver linkage from a successful UI import. Do not run malformed assets or guessed service requests.
3. **Factory resource lifecycle.** During one bounded passive session, mark radio popup open/close, normal voice UI, and normal navigation guidance start/stop, with synchronized windshield video and full capture. Existing traces cover these actions; recapture is useful ONLY if expanded startup/service/IPC logging is available or an exact new candidate message has been identified. Repeating the same narrow B006/B009 capture without that change adds no evidence.
4. **Receiver filesystem distinction.** Existing HU mount listings show HU disk paths, not receiver VFS. A read-only receiver service/process/mount diagnostic, if an existing supported diagnostic exposes it, would distinguish absent server from missing emulator initialization. No such exposed command is established here; do not invent a read command or use HU `mount` output as receiver evidence.

No existing capture demonstrates externally supplied serialized Candera composite admission, named package ownership transfer or TestBmp named-provider population. This audit does not prove all interfaces absent. It identifies exactly why generic additional packet captures would be insufficient and which visibility changes would matter.
