# Upgrade to2.1.1

Verify the downloaded ZIP against `SHA256SUMS.txt`. The runtime contains the exact installed repaired files; it is not an automatic installer. Keep your saved settings and permanent startup intact.

| Current installation | Required path |
| --- | --- |
| Worker `bd2fa99…`, supervisor `29e7e82…`, handoff library `e8190ab…` and unchanged production2.1 menu | Already2.1.1. No reinstall or rearm. |
| Original public2.1.0 | Matched two-file supervisor/handoff repair with exact rollback and original factory ownership checks. The worker and menus remain unchanged. |
| Older version or unknown files | Prepare and review a baseline-matched private kit; do not install a withdrawn intermediate or bypass hashes. |

Exact new SHA-256 identities:

```
e8190abebb0beed9d03281494bcab19beca419ded262b4f64b2cc65b12da7676  libsupra-navigation-handoff-experimental.so
29e7e82a480877ef97478612d4db302c1705b4d7266a65be8e81fda355b3a6cf  supra-resident-qnx
bd2fa99f857aa9d0481dc88326843a6875de8929b829d3d2fa9293602fab9488  supra-standalone-parked-qnx
```

The existing `prepare_handoff_recovery.py` and `handoff_repair_transaction.py` in the source tag describe the qualified reference repair. That controller deliberately accepts the documented pre-send-coverage fault and exact baseline; it is **not** a general update command for an unfaulted or differently inhibited installation. It needs private rollback, matching audits and target fixture inputs. Do not feed this two-file change to the old worker-only upgrade controller or manually clear a fault. No new universal upgrade-tool ZIP is advertised by this patch release.

A separately authorized installation must first preserve logs, verify exact files and clean receiver ownership, retain rollback, qualify the staged files, cooperatively stop the HUD, replace only the matched two files while inhibited, and read them back. Preserve worker/menu/settings/permanent enable and restore only the transaction's own inhibition after its gates pass. One normal owner-operated restart loads the changed library; verify normal HUD return afterward. Restore exact prior files under inhibition if recovery is required. Firmware, factory startup files and unrelated processes are outside this repair.

[Original reference installation and qualification](https://github.com/bryanmishkin/supra-native-hud/blob/v2.1.1/docs/HANDOFF-REPAIR-INSTALLED-2026-12-09.md). Future stabilization changes are not part of2.1.1.
