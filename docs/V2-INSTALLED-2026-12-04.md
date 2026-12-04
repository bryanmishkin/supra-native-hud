# V2 installed and committed — 4 December 2026

The reference car now runs the 230×36 V2 performance HUD persistently. The owner confirmed its initial startup, radio-selection handoff and automatic return, navigation handoff and automatic return, and its return and updating after the final post-commit normal iDrive restart. The exact repaired V1 rollback remains retained. V3 activation/licensing is paused; this session did not change receiver firmware or the separate V4 work.

## Installation and verification

Only the existing resident and worker were replaced. All other 13 pinned installation files, including the existing startup configuration, remained byte-identical. The transaction retained both V1 and V2 binaries. The original Gold and repaired V1 records remain historical recovery references.

| Installed component | SHA256 |
|---|---|
| Resident | `9447b9fe9a42e18561d36d7eec37999747cca04ae551c40d42e3ce64b0e383c2` |
| Worker | `232ee63db8fe5980abdfa96e387836636207bbe5fca8884379d3f75e977306d0` |
| Upgrade manifest | `77b904199027d91323e4902997c5cd484ff285bbb08163c7b317def4027c3e4b` |

V1 stopped cooperatively with verified cleanup and owner-confirmed clear displays. The exact two-file switch happened while startup was inhibited; a one-boot trial preceded persistent activation. The acceptance interval measured 301,734 ms with an unchanged worker-start count of four. The radio/navigation return checks have both machine counters and separate owner observations. The persistent enabled token was verified after commit.

The later read-only health check verified all15 installed hashes, enabled activation, absence of disabled/unconsumed armed markers, available/non-quarantined worker state, stable worker identity and advancing data: RPM samples advanced from1,033,590 to1,034,908 ms (661 to666 RPM); heartbeat advanced from1,033,750 to1,035,004. These are the native logged timestamps, not optical latency measurements.

The final restart closed SSH. The owner confirmed **“Restarted—V2 updating, both normal.”** This is post-commit visual restart verification; no post-restart machine inspection was completed. Pre-restart health, owner restart confirmation, long-drive endurance and shift-light response remain distinct evidence. The latter two were not measured in this session.

## Installer corrections retained with failed controls

The target lacks `sync` in its command path. A matching stock QNX utility from the retained licensed SDK was statically audited, copied only into the transaction directory, hash-checked and successfully executed. It does not replace a factory command. Its SHA256 is `d433e6bf971e62d2e35e8c95a3177a6e53adf6434f3658dbac8abf3fa34fbfe9`. That transaction-owned helper persists with rollback files.

The controller now resumes only a complete, byte-exact stage; an incomplete or unknown stage still refuses. It no longer requires the terminal resident-status file before requesting a live resident's cooperative stop. Packaged sync support is installed only when an authorized write phase requires flushing; read-only verification does not install or execute it. All29 focused upgrade tests pass, including altered helper rejection, partial-stage refusal and the missing-terminal-file case. Original failures and the intermediate controller snapshot are retained privately.

## Manual gear evidence

The existing Vehicle05/00 property0x228 journal recorded2 with reverse selected, and0 in neutral, first, second and third while stationary. Fourth was selected as the test ended, without a separately qualified held window. **Zero is not a verified neutral label or forward gear number.** The owner reports the factory cluster displays the selected forward gear while stationary, so movement is not a justified prerequisite. V2 keeps unvalidated gear mapping disabled. V2.1 needs the actual cluster gear source/decoding; no automatic-selector mapping was substituted.

## Fresh read-only bundle

Private originals are under `outputs/supra-readonly-2026-12-04-141534/`, with original command outputs, local timing brackets, local SHA256/size manifest, and the correct original `IMG_2352.MOV`. `IMG_2290.MOV` is explicitly excluded. The video is6.285 seconds; extracted sample frames show the performance row and changing RPM above the factory speed display. Its metadata and the recorded user cue do not establish frame-exact telemetry synchronization.

| Requested evidence | Collected result |
|---|---|
| Current HUD | All15 pinned files read and hashed; activation, acceptance, heartbeat and RPM progression |
| Current startup configuration |216,236 bytes; two matching reads; SHA256 `813ee236ccf33eea80842ac9da0783c95fba895acd9f8f40048a0db53904a65c` |
| Current MOST executable |761,284 bytes; two matching reads; SHA256 `b114af0fed2a02a89245c133b79f68e0df0120084b5b67ab1fb4abba444af511` |
| Current starter executable |174,644 bytes; two matching reads; SHA256 `dc6bac6dd079bc414fb278c03b27b025f2537c16d32d1bca7408caf12f465d4a` |
| Processes | Arguments/PIDs and available memory/user/FD metadata for starter8197, MOST32792, resident225334, worker1470545 |
| Network | Full interface/route/TCP snapshots; established `160.48.199.254:65520 → 160.48.199.253:5555` |
| RAM5/BPF | RAM5 total14,335 KiB/free9,640 KiB; `/tmp` link and mount metadata; existing BPF node metadata only |
| Identity/time | QNX6.5 ARM identity, target UTC and Mac brackets, session UID/GID/effective/saved IDs0 |
| Existing logs | Existing startup PCAP, active/previous journals, pressure journal, hook/worker/resident logs and state files; originals copied without clearing |

The available mapped-object output gives complete library basenames, not absolute loaded-object paths. The starter plugin name appears in process arguments but not in the returned mapped-object list. No guessed plugin/library path was copied or presented as a proven loaded path. The initial incorrect memory-format attempts remain in the evidence; the corrected object-name format follows the [QNX pidin reference](https://www.qnx.com/developers/docs/6.5.0SP1.update/com.qnx.doc.neutrino_utilities/p/pidin.html).

`id` was unavailable; supplementary groups were not recovered. `pidin info` returned an unreliable1979 boot date, so it does not establish OS boot time. Persistent historical fault-file names/sizes/times were inventoried, but their contents were not recopied; current activation/quarantine state was captured. Existing startup PCAP comes from the resident's vlan73 capture, not a new veom0 capture. The live SocketIPC connection establishes neither packet contents nor a drawing-provider registration.

Collection used the existing verified connection only. It launched no new target recorder, changed no configuration, cleared no logs, and opened neither `/dev/starter/watchdog` nor `/dev/starter/processproblems`. The owner separately performed the final restart after this bundle was saved. All private binaries, profiles, original logs and video stay outside Git.

Saved: [verified installed-session and diagnostics recovery](V2-INSTALLED-BACKUP-2026-12-04.md).
