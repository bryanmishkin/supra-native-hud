# Supra telemetry endpoint and firmware IP trace — 30 November 2026

## Answer

There is no firmware-proven IP address for a menu to bind/listen on for vehicle readings. The validated diagnostic-read path is a **TCP client connection** to the vehicle diagnostic gateway on port **6801**:

| Caller / network | Source | Read endpoint | Evidence and scope |
|---|---|---|---|
| Mac over ENET | Current Mac ENET link-local address, read at session start | `169.254.106.96:6801` | Read-only RPM requests and actual positive DME replies were captured; source/interface are session-specific. |
| Native head-unit process over internal VLAN 73 | `160.48.199.119` | `160.48.199.16:6801` | Existing V1 startup evidence and process arguments identify this internal route; actual RPM samples were captured. This is a client connection, not an inbound menu listener. |
| HUD rendering/control | Head unit | Cluster `160.48.199.96:30502` | Separate RIC/rendering endpoint. It is not the diagnostic readings source. |

The persistent V1 RPM feed has since moved to the factory `EngineSpeed2` DSI/MOST source. The gateway route remains used by bounded diagnostic probes and optional pressure reads; it should not be described as the installed persistent RPM feed.

## Firmware inspection

The exact recovered 008 receiver members were scanned for dotted IPv4 literals. SWFL `00005ffc` contains `127.0.0.1` and multicast `239.192.255.251`; SWFL `00005ffb`, `00005ffd`, and `00005ffe` contain no dotted IPv4 literals. The receiver firmware therefore does not expose a fixed externally reachable listener address as a literal in these images. These strings alone do not identify a socket's caller, port, or bind semantics.

The hash-pinned `HmiMain3D` binary contains a literal `160.48.199.16` at file offset `0x30bd716`. A string hit is not itself proof of a bind or a caller. Separately, the existing captured runtime configuration and live read records establish `160.48.199.119 → 160.48.199.16:6801` as the head-unit diagnostic-client route. A dedicated code cross-reference to that literal was not established by this trace.

Firmware artifacts checked:

| Artifact | Size | SHA-256 |
|---|---:|---|
| `HmiMain3D` | 59,792,948 | `fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935` |
| `swfl_00005ffb.bin.008_000_000` | 741,859 | `c68e47fc677b7b59d0043a704bf8c154fb3a2dadf0ecf5b0285ac462715285db` |
| `swfl_00005ffc.bin.008_000_000` | 12,361,461 | `43a89d5344ca7f6f4ab970715a9ed2d99d17d1edf80e82c9663e01304eb49dff` |
| `swfl_00005ffd.bin.008_000_000` | 524,595 | `9746280f195ecd813e045a16d8982f71136ee06add872270c41aa3acb994d2e4` |
| `swfl_00005ffe.bin.008_000_000` | 9,210,560 | `efe1713891a02bf1a0794054a692ed3d78414753880ac21fd2009ff20129e152` |

## Evidence references

- `CIRCLE-RPM-NAV-NEXT-TEST.md`: captured external DME RPM replies through `169.254.106.96:6801`.
- `docs/V1-COLD-START.md` and `docs/V1-COLD-START-ACCEPTANCE.md`: internal VLAN route, verified read samples, and current factory DSI/MOST RPM source.
- `tools/rpm_feed.py`: explicit TCP client connection to gateway port 6801; no listening socket is opened.
- Private offline 008 emulator record: receiver transactions were isolated to `127.0.0.1`; emulator port mappings are ephemeral and are not car addresses.

## Task ledger update

- **Closed:** identify the previously demonstrated diagnostic read endpoint and distinguish it from the rendering endpoint and any inbound listener.
- **Remaining:** if a particular third-party menu needs a host address to listen on, identify that menu's exact app/configuration and required direction/protocol. The Supra firmware evidence here does not supply a fixed inbound listener address for it.
