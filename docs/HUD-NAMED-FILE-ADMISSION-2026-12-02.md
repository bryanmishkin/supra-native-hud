# Named-provider filesystem admission — 2 December 2026

External admission into TestBmp's named-resource provider is still unproved. This experiment tests the real filesystem client in the initialized paired emulator, rather than repeating numeric-image ordering or substituting host file contents.

## Paired-emulator result

The unchanged native `fopen` at `0x395348` was called in the initialized UI task for `/tmp/supra-v3-provider-probe.ce51` and `Asset_Target_part_init.bin`, using read-only mode. Both returned null. Both reached filesystem callback `0x1df46`, then returned `0xd1` from connection initialization at `0x1df70`. Neither reached pathname-request dispatch at `0x1e036`.

This is **connection initialization failure before file opening**, not file-not-found and not package rejection. The client initializer `0x1d6fc → 0x1d6dc → 0x1d642` seeks the OS resource `__ghs_VFSClientConnection`; a still-empty handle after its bounded lookup path produces `0xd1`. This run does not prove the physical receiver lacks that service, or that every possible external provider is unavailable.

The named-file adapter remains `0x1b27a0 → 0x1ac3c2 → 0x2fa030`, with stream open `0x2fa0e0 → 0x384e40 → fopen`. A working filesystem connection would still require an external content writer and admitted package registration/rebinding. No such wire contract was established here.

The debugger supplied owned pathname strings and directed native calls; it saved/restored the complete register packet and CPSR. This is runtime availability research, not external delivery. The 4 KiB scratch allocation was freed. No package was registered, no image was bound, and no numeric image was uploaded. Final STOP was acknowledged; both final images were pixel-identical to baseline (HUD 480×240, cluster 1280×480).

Raw evidence contains 1,577 observations of generic IPC entry `0x3a247c`, which can include other tasks. They are deliberately **not counted as filesystem requests**. The checked-in observer removes that overly broad breakpoint; the exact executed source is preserved beside the raw run.

## Separate boot-service lead

The original secondary application `5ffc-49490000.bin` contains a legacy TFTP warning and a source-command startup branch. A bounded Unicorn execution starts after its boot-mode query at `0x161bc`, supplies four query results (0, 1, 2, 0xffffffff), and runs the original instructions. All reach `0x16250` without reaching the legacy warning or source invocation. Non-1 results hit `movw/movt r0,0` at `0x161c0/0x161c4` and the unconditional-in-effect zero branch at `0x161ca`; result 1 bypasses it earlier.

This rules out that particular startup branch as evidence of an enabled legacy loading mechanism in this binary. It is not a proof about every shell command, OS loader, or external service. The test does not execute OS services and does not modify the binary.

## Reproduction and evidence

Research source: `tools/emulator_picture_selection_008/named-file-admission/`. The existing runner requires the private paired-emulator dependencies. `prepare.py --workspace /absolute/workspace --experiment /absolute/new-directory` creates a separate copy and hashes eight images. Use `run.py --help` for runner arguments. `check_boot_gate.py --image /absolute/5ffc-49490000.bin --out /absolute/result.json` performs the bounded boot-branch test.

Private evidence: `outputs/v3-named-file-admission-2026-12-02`, including exact executed source, native call records, boot-branch traces, cleanup images and comparisons, transport and emulator logs. Original firmware, installed V1/V2 and the car were unchanged.

The next concrete requirement for this filesystem route is evidence of an available VFS server and its externally writable mount/admission mechanism. Providing a host-side fake filesystem would establish neither. Other named-provider routes remain open; this report does not declare them exhausted.

## Saved evidence

Source commit `ca7cc18` is pushed to `v2-ux`. [Drive evidence archive](https://drive.google.com/file/d/1YQ7IwQOmJkD68iSeA8-7z4XHf0yjT6rL/view) contains 21 verified entries, 77,469 compressed bytes. SHA256 `433be0c135c8d61921f0ac20ac1e428dca92b3e195901d3ab01402f300af9b83`. Drive size and MD5 match; returned permissions list only the owner. Eight protected original-image hashes were rechecked unchanged. Firmware and emulator working-image copies are excluded.
