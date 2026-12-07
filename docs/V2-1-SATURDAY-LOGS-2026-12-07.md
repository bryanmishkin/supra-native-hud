# Saturday incident evidence recovered — 7 December

The surviving HUD evidence was copied before diagnostics or a drive. **Complete logs for all four Saturday drives did not survive.** Installed repaired V2.1 remains unchanged; all15 pinned identities match the repaired manifest `2d9812d9e21e9a5f987481ce566b9ada19c02343df791eb8e79a9b48d5af7d2b`.

## Collection and preservation

Owner initially parked, engine off, ENET connected. The known application host refused SSH; the established access utility's first attempt closed. Owner activated ordinary navigation guidance for the established access workflow, and the second attempt reopened SSH. Strict retained host-key verification and the existing credential mechanism were used. Access restoration is distinct from the read-only file collection. No application control, installation, startup edit, reset, recorder deployment, diagnostic polling or remote file write/clear was used during this phase.

The owner reported V2.1 not visible. Original machine evidence records one worker started at this wake and a clean `factory_navigation_request` exit before collection. Do not convert the visual observation into a claim that no worker ran. The new navigation handoff belongs to this collection session, not Saturday.

Copied80 unique regular-file paths across89 successful reads, with116 recorded commands. This includes every surviving top-level regular file in the two established HUD evidence directories, all five fault records, both retained boost journals, RAM pressure/display journals, hook/status/activation evidence, existing startup.pcap and installed identities. Full files were preserved before analysis; nine second reads retain their own bytes. Original commands, statuses, stderr, local UTC/monotonic timing, metadata and SHA256 values are private. The RAM launch directory was empty. Historical upgrade/rollback subdirectories were inventoried but not recursively recopied; this is not an all-filesystem or deleted-file recovery.

Absent: RAM previous display/pressure journals, resident.status and separate failed-request/reply files; persistent disabled, armed and shift-mode markers. Embedded failed-request/reply bytes survive in recent fault snapshots. Missing files are distinct from failed reads. `uptime` and `id` returned126 and their errors are retained. An initial installed-launcher read refused `/opt/hmi/bin` because it is a symlink; metadata resolved it to `/opt/hmi/ID5/bin`, whose concrete regular launcher then matched. This was not an identity bypass.

## What survived from Saturday

Reported head-unit wall times, converted to America/Chicago:

| Record | Reported time, 5 December | Saved result |
|---|---|---|
| fault-recent-0 |23:02:00 |Worker start5: bitmap pool occupied; `occupied tach bitmap: 0x01000008; no images created`; cleanup proved |
| fault-recent-1 |23:06:55 |Worker start12: `RPM stale`,668 frames; cleanup proved |
| fault-recent-2 |23:09:09 |Worker start13: navigation-request exit; resident reports factory transport closed |
| fault-recent-3 |23:09:09 |Resident terminal, quarantined, factory transport closed; cleanup proved |

These four records share one late-Saturday boot. They are **not four complete drive logs**. They embed up to64KiB excerpts of current/previous display journals, with partial first lines retained. `fault-first.json` predates the incident:18 November. The records establish repeated worker starts and specific failure categories; exact correlation with each visible disappearance is unavailable. A navigation-request exit alone is not proof of user-requested navigation.

Current head-unit `date` agreed with Mac UTC. `pidin` BootTime was invalid1979. Historical event wall times are reported timestamps, not independently verified trip boundaries. The owner's later-trip departure/return times remain unconfirmed.

## Why the boost history is incomplete

The separate persistent boost store has only current/previous64KiB journals. The new worker reports two rotations **before the first retrieval**. Both copied files contain only Monday7 December events: previous10:11:03–10:12:48, current10:12:49–10:13:51. RAM pressure history covers Monday10:09:20–10:13:51. No Saturday pressure failure survives in these files; today's engine-off failures must not be presented as Saturday's cause.

Fault snapshots survive separately and do not embed the pressure journal. This retention design does not preserve four complete trips. Before promising another unattended multi-trip investigation, improve session separation, failure coalescing and storage budgeting offline; do not merely enlarge logs without bounds or change the installed software as part of collection.

## Recovery

Private original bundle: [Saturday surviving logs](https://drive.google.com/file/d/1Ox7Ql6_OSGnfNkdpa-uYg2_PeQ1MDhp8/view). ZIP1988064bytes; SHA256 `3c7c457a20190094ea61383a8abfdb6701505850d6ee85f901a105bcad93642e`. Drive metadata is owner-only/unshared; a fresh download matched the archive hash, passed CRC and verified all395 mapped files by length and SHA256. No raw vehicle evidence is in Git.

Local root: `outputs/saturday-logs-20261207-101014/`; originals under `raw/`, path/read inventory `copies.json`, identity resolution `installed-identity.json`, analysis `analysis.json`, derived fault excerpts `derived-faults/`. Restore the content-addressed manifest into a new private Mac directory only; not onto the car.

After preservation, the owner separately requested finishing useful parked work and offered a short drive. See [manual gear result](V2-1-MANUAL-GEAR-VERIFIED-2026-12-07.md) and [boost drive/cable observation](V2-1-BOOST-OBSERVATION-2026-12-07.md). MOST startup capture remained explicitly deferred because its draft is rejected. No MOST/provider/full-area result is claimed.
