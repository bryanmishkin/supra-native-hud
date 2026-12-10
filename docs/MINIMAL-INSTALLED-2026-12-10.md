# Stabilized minimal modes and My Vehicle installation — 10 December 2026

The reference car now has internal **2.4.4-minimal / public 2.2.0-candidate** and **My Vehicle → Performance HUD**. The owner confirmed one normal restart, an updating HUD, normal factory displays, and the new menu entry. All eight saved preferences/absences and permanent enable were verified unchanged after restart and again before disconnecting. Exact public2.1.1 rollback remains retained. This is not a new public release or a road-stability acceptance.

The owner reported blank fields except RPM after startup. Fresh original logs established a stuck diagnostic request, followed later by fresh boost and gear after normal factory handoff restarted the worker. The owner explicitly chose **“Keep new build; fix recovery offline.”** No rollback or second deployment was performed. All owned SSH sessions were closed; the owner was told the car work was finished. Subsequent work is offline.

## Installation and preservation

Logs were collected first. The exact repaired public2.1.1 baseline, runtime/menu, saved settings, permanent enable and storage were checked. The candidate worker passed its existing QNX loader/encoder and diagnostic-logging self-checks. Cooperative freeze proved cleanup and the owner confirmed both displays clear before the paired executables and five-file menu were activated through the existing guarded transactions. Plugin storage was returned to read-only. Permanent enable remained present throughout; no one-boot arm, firmware operation or factory startup-file edit was used.

| Installed artifact | SHA-256 |
|---|---|
|Supervisor|`0bbd0f4fbb6ec73f21abbdea448586189ebc5fc31ac383d57c3073fc81c82866`|
|Worker|`ee4a73f59c00929302328cbf8c32a6835b78d23ebcdc69e86fd05b73e01b1d1a`|
|My Vehicle menu XML|`3aa252d3ec470030742ff541119e924fa073416a6b66b8149cba2d483333b27e`|
|HUD upgrade manifest|`22ad701c4fbd26a5823f573dafb65dc826acd0b33785fef623dbf68db5c993ab`|

The handoff library stayed exact. The [evidence record](evidence/minimal-installed-20261210.json) lists all menu and rollback identities. Physical selection of each minimal mode was not requested or completed during this short visit; previous native-menu/receiver emulator results remain separate evidence.

## Original records and failure

Three read-only collections completed: before installation, during blank readings, and after recovery. Each performed171 planned reads and retained342 hash-verified stdout/stderr files. Returned bytes were7,967,718,8,141,903 and8,453,066 respectively. Missing files are explicit observations; active append-only journals can end with a partial line. Only complete JSON records were analyzed. The collector's historical baseline comparison is false after the intentional upgrade; separate exact candidate verification passed. It is not evidence of file corruption.

At monotonic51,183ms the factory diagnostic request for pressure DID0x4205 was dispatched. At51,286ms its caller recorded `factory_reply_deadline`, with no received callback. The route moved to abandoned/waiting. At125,087ms, boost and gear still referenced pressure samples50,978/51,042ms and gear51,105ms, and were correctly withheld as stale. RPM remained current. The records thus establish more than73 seconds without fresh optional readings after the timeout. They do not identify why the external reply failed to arrive.

The same frame records identify valid zero-valued factory HP/TQ at idle. The owner's broader “everything blank except RPM” observation is retained, but this does not prove that HP/TQ suffered the same diagnostic failure; those values have a separate factory source.

Critical events record three clean `factory_navigation_request` exits and a clean zero-frame `admission_denied` retry. Later worker5 records fresh pressure and manual gear, with valid boost/gear in its frame. The owner confirmed readings returned and My Vehicle opened. Recovery came through the normal factory handoff/new worker lifecycle; it was **not** automatic recovery inside the abandoned diagnostic request.

The brief connection loss was separately explained by the owner accidentally unplugging ENET. It was reconnected; authenticated access and final checks succeeded. Do not label it a HUD or SSH-enablement failure.

## Next work

The [offline diagnostic recovery correction](DIAGNOSTIC-RECOVERY-2026-12-10.md) addresses indefinite application waiting without clearing or reusing an outstanding request. Its new executables are **not installed**. A matched correction package must use the now-installed2.4.4-minimal pair as its baseline and preserve this menu/settings/startup; the original2.1.1 upgrade kit is now a transaction/recovery record, not a pending installation.

Private recovery is verified: original car records, exact installed kit/rollback, offline binaries, source, test failures and results, and the engineering bundle were backed up to owner-only Drive. Downloaded ordered parts reconstructed the exact archive; all3,034 manifested files passed size and SHA-256 checks. [Verification receipt](evidence/minimal-installed-recovery-backup-20261210.json).
