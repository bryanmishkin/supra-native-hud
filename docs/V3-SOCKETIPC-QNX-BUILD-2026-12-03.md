# Separate QNX SocketIPC recorder: built and statically audited

**The local target-build blocker is resolved.** After the owner's Docker update/reopen, the retained licensed SDK image was available and the separate recorder compiled successfully. No target execution, live capture, vehicle deployment or startup change occurred. The [capture-start feasibility decision](V3-SOCKETIPC-FEASIBILITY-2026-12-03.md) otherwise remains unchanged: no independent early launch or observed natural-reconnect window is established.

Started from clean `v2-ux` checkpoint `c4892cd5ed4a47ec704fb0c86986274ba4b2c894`; preserved V1/V2, V4 and original inputs. No installed application components were rebuilt.

## Actual target artifact

Private file: `outputs/v3-socketipc-qnx-build-2026-12-03/attempt-03/target/passive_socketipc-qnx`.

| Property | Measured result |
| --- | --- |
| Size | 150,743 bytes |
| SHA-256 | `d92e2fbc83c3d16293056f5dc036527c0f0e4def765f87a21c97816ec64819c3` |
| C source SHA-256 | `05388287cfb08549b546a58c702fc69fd5ace7f6d28fba9bf6b424332ef9fac0` |
| ELF | ELF32, little-endian, ARM, ET_EXEC, EABI5 |
| ELF flags / OS ABI | `0x05000002`; SYSV, ABI version0 |
| Interpreter | `/usr/lib/ldqnx.so.2` |
| Required shared libraries | `libsocket.so.3`, `libc.so.3` |
| Compiler | Licensed QNX SDP6.5, qcc/GCC4.4.2, `gcc_ntoarmv7le` |
| Compiler configuration | ARMv7-A, little-endian, `-mfloat-abi=softfp`, VFPv3-D16, GNU99, `-Wall -Wextra -Werror -O2` |

The restored Docker engine is29.10.1/Desktop4.101.0. Image `supra-qnx650-build:local` retains ID `sha256:52937f3b16f779f85eb89365663979906cb0c8cbe2958c391c35455feb2ab5fb`, matching the prior licensed image record. Builds used isolated linux/amd64 containers, networking disabled, capabilities dropped, no-new-privileges, one CPU and1GiB memory. Source was mounted read-only; only a new private output directory was writable.

Two actual build failures exposed recipe issues and were retained:

1. QNX qcc rejects bare `-std=gnu99`. The recipe now forwards it as `-Wc,-std=gnu99`.
2. qcc writes its intermediate `.o` next to the input C file, so a read-only source mount failed. The recipe now copies just the recorder C file into the new private output directory before compiling there. The copied source hash equals the original.

Attempt3 exited0. The source checkout was not made writable to accommodate the compiler. The build continues to reject an existing output directory; a repeated invocation was refused and preserved the source/binary hashes. Only the three stopped containers created for these attempts were removed. Other running workloads were left alone.

## ABI and imported-symbol evidence

Both the existing `tools/audit_target.py` gate and the new `tools/v3_most_20261203/audit_recorder.py` pass. Independent SDK `ntoarm-readelf -h -l -d -A -V` output corroborates the target ELF, attributes and version requirement.

- All **60 strong imports** of the recorder resolve against the retained target libraries. Four weak imports exist; three remain unresolved optional imports. No required import is missing.
- Across the recorder plus its recursive two-library dependency set, all **196 strong import occurrences** resolve. Nine of12 weak occurrences remain unresolved; these are recorded, not silently converted into strong-import success.
- Eight socket imports require version **`libsocket.so.2` supplied by `libsocket.so.3`**. The retained socket library exports that version. This is a symbol-version requirement, not an additional missing `libsocket.so.2` file.
- Candidate ABI header fields and `.ARM.attributes` exactly match the prior passive-recorder binary. Both retained runtime libraries match ARM32, endianness, EABI flags and OS ABI. The compiler uses **softfp calling conventions**; VFP instructions/HardFP-use attributes do not mean a hard-float argument ABI.
- The target has defined `pcap_open_live`, `pcap_compile`, `pcap_dump` and `pcap_stats` symbols and no libpcap `DT_NEEDED` entry. Its libpcap code is linked into the executable. The existing libpcap notice is retained with the private artifact.

Compared retained library hashes:

| Library | SHA-256 |
| --- | --- |
| `libc.so.3` | `7d1199d75bd1187dc3e1842fa89320e9eb82d7215ccf4ce251edcf033cf46baf` |
| `libsocket.so.3` | `c81c1fc86b6497637004a9a3b690ab28398517e53288a6a0096eb56e6f20ec32` |

This is comparison against retained vehicle inputs, **not a fresh installed-library hash match**. The sectionless retained libc is read through its ELF dynamic segment; unavailable version tables would fail the new gate rather than silently pass.

## Validation and remaining requirements

All **13 host recorder/decoder test groups** pass after the build-recipe change. They cover framing, provenance, field distinctions, loss/truncation, actual packet bounds, late-SYN separation and refusal to overwrite evidence. Four additional static-audit tests pass: actual inputs, missing libraries, mismatched socket symbol versions despite matching names, and mismatched runtime ABI. Negative controls alter only host-side parsed metadata or use an empty temporary directory; original binary/library bytes remain unchanged.

These are host/static checks. The QNX binary was **not executed on the head unit or in a QNX runtime**. Remaining runtime requirements are the actual loader/library match, BPF permissions and veom0 capture support, clock/file behavior, and adequate writable capacity for PCAP plus sidecar. The64MiB PCAP limit must not be assumed to fit the retained28MiB/noexec RAM5 configuration.

The other prerequisite has not changed: recording must demonstrably precede the natural SocketIPC connection, or observe a genuinely established natural reconnect. A late capture alone still cannot establish startup registry completeness or message alignment. The separately reviewed early-launch design remains unapplied and is not a qualified vehicle procedure. No provider registration, receiver acceptance or full408×132 graphics capability follows from this successful compile.

Reproduce only within the retained licensed SDK environment, using a new private directory:

```sh
sh tools/v3_most_20261203/build_recorder.sh qnx /new/private/target
```

From the repository, static/offline validation:

```sh
../analysis-venv/bin/python tools/v3_most_20261203/audit_recorder.py /private/target/passive_socketipc-qnx --runtime ../../outputs/car-session-consolidated-2026-11-16/bundle/files --baseline ../../outputs/supra-passive-capture-kit/supra-passive-capture-qnx --out /new/private/abi-audit.json
SOCKETIPC_QNX_RECORDER=/private/target/passive_socketipc-qnx ../analysis-venv/bin/python -m unittest discover -s tools/v3_most_20261203 -p test_recorder_audit.py -v
```

Private evidence is in `outputs/v3-socketipc-qnx-build-2026-12-03/`: all three build logs, actual target and source copy, build manifest, compiler/linker commands, SDK readelf output, library/import/ABI reports, test results and owned-container cleanup records. Original firmware, SDK/license material and generated binaries remain outside Git.

[Verified GitHub and private Drive recovery receipt](V3-SOCKETIPC-QNX-BACKUP-2026-12-03.md).
