#!/bin/sh
# Compile/link only in the existing owner-authorized licensed QNX 6.5 SDK.
# Never launches any generated binary. Never uses the host pcap stub.
set -eu
[ "$#" -eq 1 ] || { echo 'usage: build-target-audit.sh NEW_OUTPUT_DIRECTORY' >&2; exit 64; }
: "${QNX_HOST:?Existing authorized QNX SDK host directory required}"
: "${QNX_TARGET:?Existing authorized QNX SDK target directory required}"
export QNX_HOST QNX_TARGET
qcc="$QNX_HOST/usr/bin/qcc"
[ -x "$qcc" ] || { echo 'Licensed qcc not found' >&2; exit 2; }
[ -d "$QNX_TARGET/armle-v7" ] || [ -d "$QNX_TARGET/armle" ] || { echo 'ARM target SDK not found' >&2; exit 2; }
mkdir "$1"; OUT=$(cd "$1" && pwd)
cd "$(dirname "$0")"
"$qcc" -V > "$OUT/compiler-versions.txt" 2>&1
for width in 64 68; do
 renderer=composite_alt.cpp
 [ "$width" = 68 ] || renderer=composite_64.cpp
 # Separate translation units; no LTO. No macro approving runtime or host stubs.
 "$qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -O2 \
   -DSUPRA_BUILD_AUDIT_ONLY -DSUPRA_FACTORY_RPM -DSUPRA_TAIL_WIDTH="$width" \
   -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp \
   src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp \
   "src/$renderer" src/single_shift.cpp src/target_audit_gate.cpp tools/composite_worker.cpp \
   -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$OUT/composite-$width-audit-only-qnx"
done
# Record exact source identity, not SDK/license contents.
find src tools vendor/nbt -type f -print | LC_ALL=C sort | while IFS= read -r f; do sha256sum "$f"; done > "$OUT/source-SHA256SUMS"
(cd "$OUT" && sha256sum composite-*-audit-only-qnx > binary-SHA256SUMS)
printf '%s\n' 'Compiled audit-only candidates. No execution, deployment or live approval.'
