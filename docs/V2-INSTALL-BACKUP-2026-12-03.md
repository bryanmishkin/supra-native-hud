# V2 installation preparation — recovery receipt

Engineering commit `0b99029ca49eb79e418deb5e1a0a773ef34a8ab9` is pushed to `origin/v2-ux`; remote readback matched. Base checkpoint: `d56bc8532bcbe600904609156c49cfebc4f8dafe`. See [results and remaining car acceptance](V2-INSTALL-READY-2026-12-03.md).

| Private Drive archive | Bytes | SHA256 |
|---|---:|---|
| [Portable install kit](https://drive.google.com/file/d/1Enbft2g1lRdybY7BhziaXugPRNbFAAFq/view) |560,507 |`5351c68f88d6acb297328a8a0593dd71feab87352a0b1309b405c16175746ee5` |
| [Engineering evidence and recovery](https://drive.google.com/file/d/1x2U3oSsoJ8ZmoL2HyW0sYSNoT4YHiiwA/view) |3,866,822 |`7920d68db7854fdd295bdb264c911c651807ae92cb2981af4ca19dd14aec93ae` |

Drive metadata readback matches both sizes and MD5 values (`bbdfeb2248709252b40b6d8e47007706`, `8a1fbceeb41bb14737ab188ea3332c16`). Returned permissions contain only the owner. Every archive member was verified locally before upload. The portable kit has 25 SHA256-listed files plus its checksum list; its copied controller prints the plan without the working checkout. Changed V2 and repaired-V1 files were separately rejected.

The recovery archive contains **1,719 mapped files / 1,332 unique payloads**, each checked for length and SHA256: exact V2 targets, all15 repaired-V1 rollback/identity files, portable controller, source snapshot, build commands/logs and static audits, host validation, receiver replay bytes/frames/cleanup, unchanged-image records, current source/docs and an incremental Git bundle. The bundle requires the base checkpoint above. Existing firmware/runtime inputs remain in prior recovery chains; the included receipts and seven image hashes identify that dependency. The redundant bulk emulator working copy is excluded. No SDK installation, licenses or credentials are included.

Extract to a **new private directory**. The portable ZIP contains `release/README.md` and `release/SHA256SUMS`. For the evidence archive, check `MANIFEST.json` against each `payload/<sha256>` before restoring its workspace-relative path into a separate workspace. Do not restore directly to vehicle paths or put private rollback/profile bytes in Git.

Local artifacts and verification records: `outputs/v2-install-backup-2026-12-03/`. No car connection, deployment, firmware/startup change or persistent acceptance occurred. QNX compilation/static audit, host execution, receiver rendering and future on-car acceptance remain separate claims. V3 early capture and V4 were not changed.
