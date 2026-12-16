# Recovery-record and optional-demand correction — prepared, not installed

The car remains on internal **2.4.6-frame-stability**, installed December 16.
This private candidate is **2.4.6-recovery-records**. Both map to unpublished
2.2.1-candidate engineering, not two public releases. No new vehicle action is
authorized by this document. Public 2.2 and the suspended dual trial are not the
baseline for this transaction.

The pair replaces the supervisor's stream-based completion/evidence reading and
the worker's stream-based boost logging. It also requests HP/TQ only when the
selected layout/fields need them. Fast RPM, first-on shift cues, diagnostic
ownership, factory priority, existing frame corrections and cleanup rules remain.
This does **not** contain a battery-sleep fix or the experimental split sender.

## Exact transaction

Use the newly generated `recovery-upgrade-kit`, its `manifest.json`, static
audits and packaged controller. It contains exact installed rollback bytes and
the unchanged My Vehicle menu. Baseline supervisor is `6f7b5ee…`, worker
`c800d66…`; candidate identities are pinned in
`tools/recovery_records_upgrade_contract.py`. Do not substitute the older
`upgrade-kit-final` or edit hash checks. The controller refuses an unknown pair,
changed handoff component, existing unrelated fault, or mismatched menu.

For a separately authorized parked session:

1. Pull surviving HUD/system logs before any restart. Preserve exact battery
   warning wording/identifier if present. Do not clear faults or infer a battery
   diagnosis from voltage alone.
2. Reverify current pair, eight settings, menu, permanent enable, runtime and
   rollback. Run the existing worker loader/self-check and boost-logging check
   on the new artifact. Compilation is not target execution. The revised
   supervisor also requires target loading and an owned recovery-path check
   before promoting it as qualified. The separately built
   `target/recovery-records-self-check-qnx` is ready for that check, with its
   static audit and hash retained alongside the kit. It creates private
   temporary files and child processes, runs real reaping/evidence logic,
   and cleans only its own files; no capture or service connection. This is
   not read-only and requires the same separately authorized session.
   No full-HU reboot-cause fix is claimed.
3. Use the existing stop/verified cleanup, settings snapshot, pair switch and
   permanent **activate** transaction. Menu bytes, hook, startup file and
   permanent enable remain unchanged. Never use a one-boot trial as permanent
   activation. If any requirement fails, leave or restore the exact baseline.
4. One normal owner restart and a brief advancing RPM/heartbeat check; no
   unrelated trial or five-minute endurance requirement. Verify settings and
   permanent enable, retrieve evidence, then close owned connections.

The rollback uses the same package's exact `v1` pair and unchanged menu checks;
it preserves choices made after the upgrade. Restoration must not overwrite a
foreign fault or reuse an ambiguous transaction outcome.

## Battery investigation boundary

There is no qualified ignition/sleep input in this candidate. Zero RPM can mean
key-on with the engine stopped. Minimal-mode traffic reduction is measured, but
electrical sleep and battery drain are not. A native lifecycle-information
registration exists; state semantics, subscription delivery and compatibility
with our client remain unqualified. No lifecycle-control command, startup change,
guessed timeout, fault clear or battery coding is proposed here.

The missing physical evidence is the exact energy-management warning/fault and
shutdown/awake-state history. Capture it through an already qualified read-only
diagnostic workflow when separately authorized. An ENET/SSH session itself can
change wake conditions; an open maintenance connection is not a natural-sleep
test. Any deliberate shutdown observation needs a reviewed finite procedure.
