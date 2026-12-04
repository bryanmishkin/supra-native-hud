#!/bin/sh
# Only loopback peers and synthetic/captured replay values. No vehicle connection.
set -eu
[ "$#" = 2 ] || { echo 'usage: test-v2-offline.sh PROFILE NEW_OUTPUT_DIRECTORY' >&2; exit 64; }
PROFILE=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
mkdir "$2"; OUT=$(cd "$2" && pwd)
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
CXX=${CXX:-c++}
"$CXX" -std=c++98 -Wall -Wextra -Werror -Isrc src/hud_core.cpp tests/test_boost_input.cpp -o "$OUT/boost-input"
"$OUT/boost-input"
"$CXX" -std=c++98 -Wall -Wextra -Werror -Isrc src/hud_core.cpp src/tach_bitmap.cpp tests/test_tach_bitmap.cpp -o "$OUT/bitmap"
"$OUT/bitmap"
"$CXX" -std=c++98 -Wall -Wextra -Werror -Isrc src/hud_core.cpp src/tach_bitmap.cpp tests/test_v2_shift_phase.cpp -o "$OUT/shift-phase"
"$OUT/shift-phase"
"$CXX" -std=c++98 -Wall -Wextra -Werror -DSUPRA_TEST -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp -lpcap -pthread -o "$OUT/worker"
python3 tests/v2_integration.py "$OUT/worker" "$PROFILE" "$OUT/integration"
python3 tests/standalone_integration.py "$OUT/worker" "$PROFILE" "$OUT/v1-regression"

# Same native RPM selection as the QNX build; substitute only the host feed boundary.
"$CXX" -std=c++98 -Wall -Wextra -Werror -DSUPRA_TEST -DSUPRA_FACTORY_RPM -Ivendor/nbt/src -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp tests/factory_rpm_stub.cpp tools/supra_standalone.cpp -lpcap -pthread -o "$OUT/worker-factory"
python3 tests/v2_integration.py "$OUT/worker-factory" "$PROFILE" "$OUT/factory-integration" --factory

# Combined pressure/gear path: real loopback pressure sockets, factory boundary fixtures.
"$CXX" -std=c++98 -Wall -Wextra -Werror -Ivendor/nbt/src -Isrc src/hud_core.cpp src/tach_bitmap.cpp tests/test_factory_gear.cpp -o "$OUT/factory-gear"
"$OUT/factory-gear"
"$CXX" -std=c++98 -Wall -Wextra -Werror -Ivendor/nbt/src -Isrc tests/test_factory_sport_feed.cpp -pthread -o "$OUT/factory-sport-feed"
"$OUT/factory-sport-feed"
python3 tests/v2_combined_integration.py "$OUT/worker-factory" "$PROFILE" "$OUT/combined-integration"

# Menu decoder, subscription-only observer and native-settings callback/file bridge.
"$CXX" -std=c++98 -Wall -Wextra -Werror -Ivendor/nbt/src -Isrc tests/test_v2_controller_menu.cpp -o "$OUT/controller-menu"
"$OUT/controller-menu"
"$CXX" -std=c++98 -Wall -Wextra -Werror -Ivendor/nbt/src -Isrc tests/test_v2_input_observer.cpp -pthread -o "$OUT/input-observer"
"$OUT/input-observer"
"$CXX" -std=c++98 -Wall -Wextra -Werror -Isrc tests/test_v2_native_settings.cpp -o "$OUT/native-settings"
"$OUT/native-settings"
python3 -m unittest discover -s tests -p 'test_sport_trial_summary.py'
