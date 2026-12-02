#!/bin/sh
set -eu
[ "$#" = 2 ] || exit 64
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PROFILE=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
mkdir "$2"; OUT=$(cd "$2" && pwd)
cd "$ROOT"
COMMON='src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp'
c++ -std=c++98 -Wall -Wextra -Werror -DSUPRA_TEST -DSUPRA_FACTORY_RPM -Ivendor/nbt/src -Isrc $COMMON tests/factory_rpm_stub.cpp tools/supra_standalone.cpp -lpcap -pthread -o "$OUT/worker"
c++ -std=c++98 -Wall -Wextra -Werror -DSUPRA_TEST -DSUPRA_V2_RESIDENT -Isrc $COMMON src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp -lpcap -pthread -o "$OUT/resident"
python3 tests/v2_resident_integration.py "$OUT/resident" "$OUT/worker" "$PROFILE" "$OUT/lifecycle.json"

# Installer fault injection and production asynchronous log/thread lifetime.
python3 tests/test_v2_upgrade.py
c++ -std=c++98 -Wall -Wextra -Werror -fsanitize=address,undefined -Isrc tests/test_async_boost_lifetime.cpp -pthread -o "$OUT/async-lifetime"
"$OUT/async-lifetime"
