# SocketIPC reception and coverage recovery receipt

Engineering: `2efbf8019d58ea29b81ab5aed557264241ca5dba`; provenance clarification: `a46d4a98abb8c94e977757b95cdbb1c5d298dac8`. Both are pushed to `origin/v2-ux`, with the remote branch verified at the latter commit before this receipt.

[Private evidence archive on Drive](https://drive.google.com/file/d/1h8bB5iVJi7S6TzkVv4WuIkGfI-Zpj__6/view?usp=drivesdk)

- Size: **20,674,734 bytes**.
- SHA-256: `dcafd0a921f60ca6012a3d658338d18e93cc8b1df5be86b81f59509890c685ee`.
- MD5: `436d9f69dd694c1283d32d73c1d68098`.
- **686 mapped files / 363 unique payloads**. All internal lengths and SHA-256 values verified. Drive metadata readback matches local size and MD5.

Includes all162 loose PCAP files/copies from the audit (109 distinct hashes,107 valid captures and two explicit noncaptures),410 retained derived streams and inventories, original socket/route logs and lifecycle markers, new private native reports/disassembly and synthetic controls, every native binary/library loaded by the two fixtures, the historical registry source, source code, environment inventory and an incremental Git bundle. These proprietary inputs and original recordings remain outside Git.

Extract into a **new** recovery directory. `MANIFEST.json` maps workspace-relative paths to deduplicated `payload/<sha256>` members; verify each size/hash before restoring into a separate workspace. Follow `README.txt`. The verified incremental Git bundle requires checkpoint `7ef2676cad6081d7b94fe25635678a3fb7bcb01a`; [its prior recovery receipt](V3-MOST-BACKEND-BACKUP-2026-12-03.md) retains the selected Toyota boot package and other backend context. This incremental archive is not a complete booted head-unit/receiver emulator or an SDK distribution. No large source firmware archive was downloaded or duplicated.

Local archive, builder, manifest, checksums, environment and Drive readback: `outputs/v3-most-rx-backup-2026-12-03/`. Private execution outputs: `outputs/v3-most-rx-2026-12-03/`.

[Engineering decision](V3-MOST-RX-2026-12-03.md): retained logs establish the connection on veom0, but retained packet captures do not cover it. Host recorder/decoder validation passes; QNX target build remains unverified. Native automatic model delivery and complete Jacinto readiness have precise fixture boundaries. No original drawing-provider registration, compatible Supra drawing endpoint, receiver acceptance or full408×132 custom rendering was demonstrated. The passive procedure is prepared, not executed. V1/V2, original receiver inputs and the physical vehicle remain unchanged.
