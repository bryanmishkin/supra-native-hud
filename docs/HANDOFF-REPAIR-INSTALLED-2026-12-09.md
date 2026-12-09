# Handoff correction installed — 9 December 2026

The reference car now has the two-file handoff correction on top of public
2.1.0/internal 2.4.1. The guarded transaction completed and preserved permanent
startup, worker, production menus, saved preferences and factory startup bytes.
The owner then reported: “I have to disconnect HUD normal. Restarted”.
**Return after restart is owner-confirmed; a post-restart machine health check
was not completed because the owner needed to disconnect.** Road endurance and
a new observed factory-popup/navigation return remain unqualified.

## What changed

| Component | Installed SHA-256 |
| --- | --- |
| Handoff library | `e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676` |
| Supervisor | `29e7e82a480877ef97478612d4db302c1705b4d7266a65be8e81fda355b3a6cf` |
| Unchanged worker | `bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488` |

The hook retries temporary local connection failures only before registration
bytes are sent, within its existing bounded deadline. It never replays an
uncertain delivered request. The supervisor retains the first uncovered
factory message and mismatch details. The original car errno remains unknown;
the offline reproduction is not proof that every road failure is fixed.
See the [original incident and correction](ROAD-FAILURE-2026-12-09.md).

The exact old supervisor/hook, saved settings, original fault and clean-stop
status are retained in the transaction-owned directory. The existing permanent
enable token was retained throughout. Only after exact candidate readback,
native qualification and empty-resource checks did the controller archive the
specific `factory send without pre-send coverage` inhibition. No one-boot trial,
menu update, worker replacement, firmware change or factory startup edit was used.

## Evidence

- Fresh collection: 116 command records, 3,943,899 stdout bytes; all stdout/stderr
  hashes verified. Twenty installed identity checks matched before replacement.
  There were 96 successful commands, 19 explicitly absent files and one partial
  directory listing because the temporary HUD directory no longer existed.
  The earlier original road-failure collection remains preserved separately.
- The fresh private ZIP is 631,673 bytes, SHA-256
  `15de819b275ad3a434624b1464070a31a1fe45bd10e35247c7a8f56b6dad56f0`.
  Downloaded Drive readback and every manifest member matched; access is private.
- Actual QNX qualification: both factory ABIs, five private AF_UNIX cases each:
  CLEAN, fragmented CLEAN, lost reply, silent-reply deadline, and missing broker
  with legacy cleanup. Exact registration bytes, role and one fake-factory send
  were verified. CLEAN took 2 ms, fragmented CLEAN 24/25 ms, and the deadlines
  returned at 3,003/3,002 ms. These were separate test processes, not injection
  into or attachment to factory processes; no factory endpoint was contacted.
- The candidate supervisor loaded and executed its `--sync-state` path. This
  qualifies loading, not its whole production lifecycle. The prior host
  coverage-failure tests retain their separate scope.
- Two read-only receiver ownership checks found all ten reserved resource IDs
  absent. The transaction retained the clean-stop fault guard and checked process
  absence, all baseline/candidate identities, settings and enable repeatedly.
- 536 recorded transaction commands completed successfully. Candidate and
  unchanged-file readback passed before the owner restart. No post-restart RPM,
  heartbeat, loaded-library or factory-return machine claim is made.

The native fixture source is `tests/handoff_target_broker_selftest.cpp`; its
licensed QNX build command, helper binaries, original outputs and hashes are
private. `tools/handoff_repair_session.py` supplies the real verified-session
backend to the previously rehearsed transaction core. Qualification runs before
replacement; activation rechecks the same exact qualified bytes. This controller
only accepts the captured old baseline and exact fault, and is not a general
fault-reset or reinstall command.

## Connection correction

The activation gateway and SSH host are different endpoints. Bavarian had been
given the head unit's SSH address for its diagnostic connection, causing a
connection refusal before activation. The saved gateway accepted a connection
over Ethernet; using it in Bavarian enabled SSH and normal strict-known-host
authentication succeeded. Separately, the session-local SSH connector was bound
to an address the Mac no longer held and was corrected to the current Ethernet
address. No Wi-Fi settings or persistent route configuration were changed.

For future sessions, read the current Ethernet source and verify the route to
each endpoint independently. Do not reuse a stale source address, confuse the
gateway with the SSH host, or infer that navigation guidance enables SSH. Exact
addresses and original checks are in the private session record.

## Next-session boundary

Use `tools/verify_installed_v241_handoff_baseline.py` for the current reference-car
hash contract. Keep the released v2.1.0 contract and exact rollback immutable.
The previous Ramp package assumes the old supervisor/hook and must be regenerated
against this installed baseline before another upgrade.

No car work remains active. At the next separately authorized session, collect
surviving logs first, verify these files and permanent enable, then check advancing
RPM/heartbeat and the repaired factory handoff. Do not repeat a full installation
merely to finish those observations. The owner can road-test the installed repair;
continued stability is a measured outcome still to be established.

[Private recovery verification](evidence/handoff-installed-recovery-20261209.json)
records the downloaded 9,015,625-byte installation archive and all 1,382 file
hashes. It retains original readings, exact candidate/rollback, target fixture
artifacts, source and an incremental Git bundle. The archive remains private.
