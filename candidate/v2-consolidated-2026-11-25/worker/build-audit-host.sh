#!/bin/sh
# Test the audit-only gate with real source + vendor DSI linkage on Linux.
# These host artifacts use the non-capturing stub and are not QNX builds.
set -eu
[ "$#" -eq 1 ] || exit 64
mkdir "$1"; OUT=$(cd "$1" && pwd)
cd "$(dirname "$0")"
for width in 64 68; do
 renderer=composite_alt.cpp
 [ "$width" = 68 ] || renderer=composite_64.cpp
 "${CXX:-c++}" -std=c++98 -O2 -Wall -Wextra -Werror -Wno-misleading-indentation \
  -DSUPRA_TEST -DSUPRA_BUILD_AUDIT_ONLY -DSUPRA_FACTORY_RPM -DSUPRA_TAIL_WIDTH="$width" \
  -Ihost-only -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp \
  src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp \
  "src/$renderer" src/single_shift.cpp src/target_audit_gate.cpp tools/composite_worker.cpp \
  -ldl -pthread -o "$OUT/composite-$width-audit-only-host"
done
