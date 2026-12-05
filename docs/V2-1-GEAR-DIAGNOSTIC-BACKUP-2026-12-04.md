# Verified manual gear diagnostic recovery

Engineering `01ffc0977cc0ec81c0aa6a9e9dc78c749fb49514` is pushed to `origin/v2-ux`; remote readback matched. [Result and qualification](V2-1-GEAR-DIAGNOSTIC-2026-12-04.md).

[Private Drive recovery archive](https://drive.google.com/file/d/1WNicvmVb_KASfADOwlabL00by54_D4m3/view):14,787,004bytes, SHA256 `0729d9793ac13d107533fd9167b6877ba3b13b17167230f75cf405ccc6354945`, MD5 `d4b01518d2893ce46510087d3b691d73`. Drive metadata shows owner-only access and no sharing. A fresh downloaded copy matches both the complete archive hash and all105 mapped files;83 ZIP entries (82 unique payloads plus manifest) verify.

The archive contains full source at that engineering commit, an incremental Git bundle requiring checkpoint86df58c, native diagnostic scripts/results including failures, initialized RAM, exact retained FP/GP inputs, the original DME identity and held-gear evidence, pinned public diagnostic descriptions, source-contract checks, C++/Python verification, actual host-rendered pixels and their synthetic labels. No new vehicle observation is present. No SDK or licensing material was added.

Local receipt: `outputs/v21-gear-diagnostic-backup-20261204/drive-verification.json`. The content-addressed manifest restores paths, lengths, hashes and modes into a new private workspace. No restoration to a vehicle is authorized. [Prior gear follow-up recovery](V2-1-GEAR-FOLLOWUP-BACKUP-2026-12-04.md) and [installed V2.1 recovery](V2-1-INSTALLED-BACKUP-2026-12-04.md) remain valid.

This receipt is a subsequent documentation checkpoint; the archive's full source snapshot remains01ffc09. Installed V2.1 and disabled gear mapping, rollback, V4, startup and firmware were unchanged.
