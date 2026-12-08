# Verified installed V2.2 recovery — 7 December 2026

Engineering commit `d449836097006a7989480aa9b94703c1f669fa4a` is pushed on `v2-ux`. The private [completed installation recovery archive](https://drive.google.com/file/d/14-yDi-mIENoQwAhpYUmck9iD_k_FGyHK/view) preserves all installation-session commands/outputs, original failures, exact installed manifests, corrected menu controller, original install kit and repaired-V2.1 rollback, final restart/health evidence, and the explicitly shortened acceptance record.

- Archive: `Supra-V22-Installed-2026-12-07-private.zip`
- Bytes:25,126,581
- SHA-256:`6f52c7b27b3435aca8f07a2ceb3535bb9373c1846540640d20a8cabd803b3f7b`
- MD5:`4369a6a5263bffe7809e1f435ce14fb8`
- 2,804 mapped files /532 unique payloads.
- Private owner-only Drive metadata and uploaded size/MD5 verified.
- A fresh downloaded archive matched length/SHA-256/MD5, passed ZIP CRC, and every mapped payload matched its length/hash.

The original pre-change records also have their own [verified private archive](https://drive.google.com/file/d/1rylWmTn3eIVV0TQt8JBM3G0bf0yQsQQP/view):20,551,360bytes, SHA-256 `8af7187e6dfb5ddbd94820116fe3002770fddde77071bc5f824b3b8de490582d`,517 mapped files/315 unique payloads. These copies were preserved before stop/restart; they are not proof that all historical trips survived.

Local receipts are under `outputs/v22-installed-backup-20261207/`. The archive contains source at the engineering commit and an incremental Git bundle based on`d9bdf7ee7cc6476438f4868c2a83769763cae9b0`. This later receipt and the subsequent log analysis are not inside that immutable engineering archive. It is a standalone installation-evidence/recovery package, not a replacement for the separately saved emulator evidence archives.

Restore into a new private directory and verify the manifest; never automatically execute recovered procedures. The original portable kit is preserved unchanged. Its older menu-controller source predates the physical missing-parent correction: use the corrected controller in the archived repository/session when reviewing a future install. Retiring the menu and restoring the pair are separate guarded rollback steps; the retained exact V2.1 pair is not authorization to run them.

The subsequent [log-analysis report and separately verified supplement](V2-2-LOG-ANALYSIS-2026-12-07.md#verified-recovery) preserve the measured V2.2 dropout, older V2.1 fault correlation and logging-coverage findings. No installed code changed.
