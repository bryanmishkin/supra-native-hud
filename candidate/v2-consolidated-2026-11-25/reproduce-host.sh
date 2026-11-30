#!/bin/sh
# Existing host tools only. No target build, network or vehicle connection.
# The normal host test executables and their mock servers use localhost only.
set -eu
[ "$#" = 2 ] || { echo 'usage: sh reproduce-host.sh ARCHIVE_DIRECTORY NEW_OUTPUT_DIRECTORY' >&2; exit 64; }
ARCHIVES=$(cd "$1" && pwd); mkdir "$2"; OUT=$(cd "$2" && pwd)
ROOT=$(cd "$(dirname "$0")" && pwd); cd "$ROOT"
CXX=${CXX:-c++}; PYTHON=${PYTHON:-python3}
"$CXX" -std=c++98 -O2 -shared -fPIC -Itools tools/navigation_guard-original.cpp tools/navigation_guard_bridge.cpp -o "$OUT/old.so"
"$CXX" -std=c++98 -O2 -shared -fPIC -Itools candidate/worker/src/navigation_guard.cpp tools/navigation_guard_bridge.cpp -o "$OUT/new.so"
"$CXX" -std=c++98 -O2 -Wall -Wextra -Werror -Wno-misleading-indentation -Icandidate/worker/src candidate/worker/src/navigation_guard.cpp tools/test_guard_expansion.cpp -o "$OUT/guard-tests"
"$OUT/guard-tests"
"$PYTHON" tools/audit_factory_coverage.py "$ARCHIVES/Supra-MOST-HUD-Canvas-Live-2026-11-19.zip" "$OUT/old.so" "$OUT/factory-original.json"
"$PYTHON" tools/audit_factory_coverage.py "$ARCHIVES/Supra-MOST-HUD-Canvas-Live-2026-11-19.zip" "$OUT/new.so" "$OUT/factory-candidate.json"
"$PYTHON" tools/differential_guard_replay.py "$ARCHIVES" "$OUT/old.so" "$OUT/new.so" "$OUT/corpus.json"
"$PYTHON" tools/audit_startup_ownership.py "$ARCHIVES" "$OUT/corpus.json" "$OUT/ownership.json"
# Raw packet fixture is temporary and never packaged.
"$PYTHON" tools/extract_changed_packets.py "$ARCHIVES" "$OUT/corpus.json" "$OUT/old.so" "$OUT/new.so" "$OUT/changed-private.bin" "$OUT/changed-provenance.json"
trap 'rm -f "$OUT/changed-private.bin"' EXIT HUP INT TERM
(cd candidate/worker; "$CXX" -std=c++98 -O2 -Wall -Wextra -Werror -Wno-misleading-indentation -DSUPRA_TEST -DSUPRA_TAIL_WIDTH=64 -I"$ROOT/tools/test-pcap-seam" -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp src/composite_64.cpp src/single_shift.cpp "$ROOT/tools/test_monitor_capture_seam.cpp" -o "$OUT/monitor-tests")
"$OUT/monitor-tests" "$OUT/changed-private.bin"
rm "$OUT/changed-private.bin"
sh candidate/worker/build-audit-host.sh "$OUT/audit-host"
"$PYTHON" previous-tools/test_audit_artifact.py "$OUT/audit-host" "$OUT/audit-mode-tests.json"
sh candidate/worker/build-host.sh "$OUT/loopback-host"
for width in 64 68; do
 "$PYTHON" previous-tools/test_composite_loopback.py "$OUT/loopback-host" fixtures/accepted-profile.bin "$OUT/full-$width" --width "$width"
 "$PYTHON" previous-tools/test_composite_loopback.py "$OUT/loopback-host" fixtures/accepted-profile.bin "$OUT/retained-$width" --width "$width" --retain-unchanged
done
"$PYTHON" tools/measure_narrow_tail.py "$ARCHIVES/Supra-HUD-Full-Viewport-2026-11-20.zip" "$OUT/optical"
