#!/bin/sh
set -eu
[ "$#" -eq 1 ] || { echo 'usage: build-host.sh NEW_OUTPUT_DIRECTORY' >&2; exit 64; }
mkdir "$1"; OUT=$(cd "$1" && pwd)
cd "$(dirname "$0")"
for width in 64 68; do
 renderer=composite_alt.cpp
 [ "$width" = 68 ] || renderer=composite_64.cpp
 "${CXX:-c++}" -std=c++98 -O2 -Wall -Wextra -Werror -Wno-misleading-indentation -DSUPRA_TEST -DSUPRA_TAIL_WIDTH="$width" -Ihost-only -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp "src/$renderer" src/single_shift.cpp tools/composite_worker.cpp -o "$OUT/composite-$width"
 "$OUT/composite-$width" --self-check
done
