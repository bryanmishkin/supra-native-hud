# Verified next-car preparation recovery

Engineering commit: `ca908bc51d4c4f08c66087e301ff9c229b52de07`, pushed to `origin/v2-ux` after reviewed checkpoint `62dbc4c4217e1262140681833c43f104e4f412a5`. Source includes the repaired manual runner,11 new failure-path test groups and [both next-session tasks with the startup gate](NEXT-CAR-MOST-AND-GEAR-2026-12-04.md). The car and installed repaired V2.1 are unchanged.

Private archive: [Supra MOST startup and manual-gear review](https://drive.google.com/file/d/1zwFLJlXMBqHQMakCaEIcEBOs87WgBYA-/view).

- Bytes: `4,359,131`.
- SHA-256: `c6b51437861f9333ba090b0745a8afff3753092ee52e8334cf056bb68d9c2c45`.
- MD5: `f08c14a1e4c1d0c5e1d0d44908681d5a`.
-227 mapped files,156 unique content-addressed payloads plus manifest; all157 ZIP entries pass CRC and every mapped size/SHA-256 passes on a **fresh Drive download**. Drive metadata independently matches both checksums/size and returns only an owner-user permission.

Includes the current private manual kit and exact repaired manifest, source archive and verified incremental Git bundle, exact unapplied startup diff/baseline/rollback, current installed-starter native results, original35-packet capture and failed runner records, retained installed starter/MOST/configuration, target-compatible shell evidence, early-component artifacts/audits, failed and passing offline logs, separate gear observation plan and machine-readable qualification decision. SDK/licenses are excluded. Superseded portable-kit instructions/manifest are retained under `historical-kit-not-current-instructions/`; use the new `CURRENT-READ-FIRST.txt` and combined plan.

Reconstruct paths from `MANIFEST.json` into a **new private local workspace**, checking sizes, hashes and modes. `source.tar` supplies complete tracked engineering source. `incremental.bundle` requires checkpoint `62dbc4c…`. This archive is an offline review/recovery kit, **not a startup installation package or authorization**. `startup_qualified` remains false. The earlier [gear recovery](V2-1-GEAR-DIAGNOSTIC-BACKUP-2026-12-04.md) retains its complete diagnostic-source/rendering evidence; the [installed recovery](V2-1-INSTALLED-BACKUP-2026-12-04.md) retains repaired V2.1 and exact V2 rollback.

Local verification receipts are in `outputs/most-next-session-backup-20261204/`. All47 focused offline test groups pass (23 kit,11 early host,13 decoder), plus native dependency controls using the captured installed starter. These establish offline preparation, not QNX early-start qualification, a fresh original registry, graphics-provider discovery or full408×132 receiver acceptance.
