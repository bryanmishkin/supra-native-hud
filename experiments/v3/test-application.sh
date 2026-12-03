#!/bin/sh
set -eu
# Offline, host-only. Output must stay outside the source checkout.
OUT=${1:?provide an output directory}
mkdir -p "$OUT"
c++ -std=c++11 -g -fsanitize=address,undefined -fno-omit-frame-pointer -Wall -Wextra -Werror -Isrc tests/test_v3_application.cpp src/hud_core.cpp src/tach_bitmap.cpp -o "$OUT/v3-application-test"
"$OUT/v3-application-test" > "$OUT/application-test.txt"
c++ -std=c++11 -O2 -Isrc experiments/v3/benchmark.cpp src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp -o "$OUT/render-benchmark"
"$OUT/render-benchmark" "$OUT/preview.bgra" > "$OUT/benchmark.json"
