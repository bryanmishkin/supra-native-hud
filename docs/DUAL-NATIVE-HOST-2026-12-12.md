# Continued dual-display qualification — 12 December 2026

The goal remains a qualified next car run. The previous failure report is not completion. All work is offline and the installation gate remains false.

## Ready-line defect

The retained GP peripheral calls its `link_pin` function on repeated writes of the same GPIO level. Its previous ready handling cleared the pending-transfer wait and restarted the ready-age clock even without an edge. The isolated model now changes those only when the ready level changes. Original receiver instructions are unchanged.

An execution of the actual generated `link_pin` C function with inert timer/GPIO boundaries distinguishes the old and corrected behavior: the unchanged-level control fails before the correction and passes afterward; real edges, other pins and initial delivery are preserved. This is a peripheral contract test, not native receiver or vehicle qualification.

The next paired run records 354 same-level writes while waiting for an acknowledgment. It reaches native graphics initialization with no SPI wait209, capture-start failure or supervision failure in its bounded window, but still fails the exact factory baseline: cluster speed remains zero and HUD is blank. No dashboard drawing starts. This control remains a failed qualification; the defect correction is not claimed as the complete cause.

## Native host control

The retained receiver emulator binary is Intel x86-64 while the Mac is ARM64. A separate ARM64 build is compiled using the same QEMU sources and original receiver inputs, with the corrected peripheral objects. The Intel build is preserved. No vehicle files, security controls, firmware instructions or watchdog outcomes are modified.

GLib 2.88.2 source was downloaded from its official GNOME source server and checked against the accompanying SHA-256 list. Native dependencies build only into a private output prefix. The initial configure/link failures remain retained: the host auto-detected incompatible Intel gettext and libgcrypt libraries. The native dependency build uses GLib's pinned portable gettext fallback; unused QEMU encrypted-disk/TLS backends are omitted from the host build. This has no effect on receiver firmware validation or the native supervision checks.

The next executable experiment is the existing serial sustained/guarded/restarted paired-display qualification against the native host binary. Acceptance still requires complete expected pixels, repeated visible updates, factory handoffs, exact two-display restoration, and no native capture/supervision error. A faster host build alone is not qualification or a measured car refresh rate.

The ARM64 QEMU binary and its private GLib dependency closure now build. Both patched peripheral source hashes match the Intel control exactly. The serial qualification is running as `restart-qualification-05`; no passing result is asserted before it completes.

## Native host runtime failure and correction

The first ARM64 paired attempt stopped in host `g_unix_open_pipe` before any receiver instruction executed. The retained macOS crash report identifies a null call; a direct runtime symbol probe confirms `pipe2` is absent while `pipe` and `fcntl` are present. SDK link probing had incorrectly enabled `HAVE_PIPE2`. The private GLib build now selects its existing pipe/fcntl implementation. This is a host build configuration correction, not a receiver or watchdog modification.

Actual pipe/write/read/close and native QEMU machine initialization now pass. All eight failed-runtime dynamic libraries were reconstructed from retained original source/configuration and match their original recorded SHA-256 hashes; they are retained separately. The corrected native emulator's full non-system dependency closure is pinned, seven ARM64 artifacts. Run06 is the new receiver acceptance attempt. A harness improvement rejects a stopped receiver process immediately instead of spending the remaining factory-baseline timeout waiting for images.

Run06 executed both receiver processors but failed before the expected factory baseline: 41 SPI wait209 errors, no native reset or supervision error in the bounded window, and no custom application drawing. The first exchanges never reached the one-byte acknowledgment phase seen in the retained passing startup. Run07 keeps the same ARM64 host and peripheral objects but restores the original FP `shift=2,sleep=on` instruction clock. The earlier free-running host-clock control is preserved. Neither host runtime success nor this new control is receiver qualification.

## Capture register contracts and retained negative control

The original IPU peripheral stores every buffer-ready write as set, ignoring the GPR write-one-clear selection. The processor reference manual (i.MX6DQRM Rev2, sections37.5.46 and37.5.76-83) specifies both modes. The isolated model now implements those register semantics. Ten extracted-C controls cover ready ownership, double-buffer order, source/CSI/DMA disable, pending-IRQ preservation, other display channels, and all eight ready registers.

Run09 reached the factory baseline but deliberately failed display acceptance after90 posts: imposing ARM-producer buffer readiness on single-buffer CSI prevented all input frames. The actual native driver never sets channel0 ready and uses single-buffer input. That disproves the original blanket-trigger assumption; neither host test success nor a generic manual section qualified this flow. The failed model/run/test remain retained. Build14 preserves source-triggered single-buffer CSI and uses ready consumption only for the modeled double-buffer case. It writes selected buffer data before completion and honors GPR clearing. Run10 is an observation run using native lifecycle trace points, not an untraced acceptance result.

The manual is retained privately with its source identity and relevant rendered pages. Public reference: [i.MX6 IPU reference-manual extract](https://people.freebsd.org/~gonzo/arm/iMX6-IPU.pdf). This reference and the native register trace justify targeted peripheral work; they do not establish all display-chip or physical timing semantics.

## Normal-boot containment implementation in progress

The candidate resident now has an opt-in normal-entry guard. With no trial request it executes its existing entry directly. With the exact request it atomically claims a persistent consumed marker, starts the same resident entry in an owned child session, and bounds it to120seconds plus8seconds graceful cleanup. A forced kill is unknown cleanup. A consumed request refuses another boot until reviewed. Existing permanent enable and preferences are not consumed or rewritten; no startup file or factory executable changes. The two original factory gates retain their existing bounded readiness/fallback behavior. This is an application candidate change, not installed software.

Fourteen real host-process cases pass, including timeout, early exit, unclean/polluted/stale cleanup, duplicate and next-boot refusal, signal, and untouched enabled/settings inode/mtime/bytes. The host time limit is explicitly shortened to1second. These tests use inert child logic and do not qualify QNX execution, native factory admission or Screen routing. The changed supervisor target build is in progress; package selection remains unchanged.

[M18 verified private checkpoint](https://drive.google.com/file/d/17w4e0la4tbDQGKxVRiXBxUg3N52Bd2cW/view) retains prior host-build failures, corrected libraries and serial runs04-06. Its downloaded archive and all201 manifest entries match;1,983 nested source files match commit0bd0312. [Artifact index](https://drive.google.com/file/d/1Y7Z-RvUdeGF_3RE5Iqn7m8eY3QFBrSqj/view) also matches downloaded bytes. Subsequent work is pending its next checkpoint.
