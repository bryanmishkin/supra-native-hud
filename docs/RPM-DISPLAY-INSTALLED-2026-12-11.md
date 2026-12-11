# RPM/display correction installed — 11 December 2026

**Internal 2.4.6-rpm-display / public 2.2.0-candidate is installed and verified through one normal restart.** Original logs were copied first. Both installed binaries, eight settings, permanent enable, unchanged My Vehicle menu and read-only menu storage passed the final machine checks. The owner confirmed that the HUD returned and updated with both factory displays normal. The owned SSH connection is closed and no further car action is required for this installation.

## Logs and original state

All 173 planned reads completed in 7.36 seconds: 133 successful and 40 absent files. The 8,692,987 returned bytes and all 346 stdout/stderr files were hash-verified. Every installed baseline and menu identity matched the exact 2.4.5 contract. This retrieves the surviving files, not necessarily every earlier drive record. Collection preceded staging, stopping or restarting the HUD.

The Mac had an active Ethernet link but a competing Wi-Fi route for the link-local addresses. The existing interface-bound connection arrangement was used without changing global routes. Bavarian reported maintenance access enabled; ordinary SSH authenticated against the saved host identity. The first short connection did not leave a durable master and produced a zero-read collection; that failed attempt is retained beside the complete second collection.

## Installed correction and preservation

| Component | Installed SHA-256 | Exact 2.4.5 rollback SHA-256 |
| --- | --- | --- |
| Supervisor | `6f7b5ee088ba77a5099eb0115a6b1f69abeabdafdd30549d7a73289bc5046b0b` | `12249170fc4dee37683d01040fccb6ea4011fdf5df4e5e71354ca594b9d8849c` |
| Worker | `ba0eb7a7d5331a8a81a9f2f59ac6c7dcf520dfc04b2662a326b677fc3a8add0a` | `757be76a0e3806a83a0627e2fb9c36391ef2e1d4ab6bb533bd2d0fd40a19d9a0` |

The existing QNX encoder/loader and diagnostic-format checks passed on the staged worker. The diagnostic check preserved full-width unsigned/signed values and the 64-bit request timestamp. The first host wrapper incorrectly expected an additional boolean field; it stopped before freezing. The original successful target response was then checked against the actual documented fields. The supervisor's sync-only loader check passed too. No malformed output was accepted and no diagnostic request was needed for these checks.

The current worker stopped with acknowledged clean cleanup. The owner confirmed the performance row was gone and both factory displays were normal. The prepared guarded transaction then switched only the worker/supervisor pair, verified the unchanged menu, and used permanent activation. All eight preference files/absences remained exact. There was no one-boot arm, firmware operation, menu reinstall, startup-file edit or clearing of an unexpected fault. Exact 2.4.5 rollback remains staged and in the private package.

## Restart verification and limits

After one owner normal iDrive restart, authenticated access was reopened for read-only verification. Exact candidate hashes, advancing RPM/heartbeat, all settings, permanent enable and menu contents passed again. The final supervisor snapshot had uptime 133,825 ms, `worker_starts=2`, a running worker, availability true and quarantine false. The second worker start is explicitly retained; this check does not establish uninterrupted worker 1 operation or explain every start. No additional five-minute trial or road test was performed.

The [qualified correction](RPM-DISPLAY-RECOVERY-2026-12-11.md) fixes fresh-cache rejection and permits clean supervised recovery after an exactly correlated late display read. Permanently missing replies and ambiguous mutations still retain protection against unverified cleanup. This installation does not prove the previous pickup incident's transport cause is eliminated. Fast offline response evidence remains distinct from physical engine-to-windshield latency and road endurance.

The owner was told to disconnect immediately after final verification and connection closure. Any future vehicle access requires a new owner-authorized session. Continue analysis offline from the original collection at `outputs/rpm-display-car-20261211T162609Z`, relative to the workspace root. The retained records include failed attempts, original outputs, self-checks, exact transaction steps, settings comparisons and post-restart verification.

[Sanitized installation evidence](evidence/rpm-display-installed-20261211.json). Public 2.1.1 and the separate V4/factory-feed research remain unchanged.

Private recovery is complete. The owner-only Drive archive contains the original logs, all failed controls, native checks, transaction/readback records, exact upgrade/rollback package and verified incremental Git bundle. The downloaded archive and all 1,220 manifested members matched their hashes. [Recovery receipt](evidence/rpm-display-install-private-recovery-20261211.json). The owner subsequently confirmed they were back inside; no new vehicle connection was made.
