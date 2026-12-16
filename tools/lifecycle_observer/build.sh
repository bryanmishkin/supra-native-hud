#!/bin/sh
set -eu
[ "$#" = 2 ] || { echo 'Usage: build.sh host|qnx NEW_OUTPUT_DIRECTORY' >&2; exit 64; }
REPO=$(cd "$(dirname "$0")/../.." && pwd)
[ ! -e "$2" ] || { echo 'Refusing existing output' >&2; exit 73; }
mkdir -p "$2"
OUT=$(cd "$2" && pwd)
case "$1" in
host)
 "${CXX:-c++}" -DLIFECYCLE_OBSERVER_TEST -std=c++98 -O2 -Wall -Wextra -Werror -I"$REPO/vendor/nbt/src" "$REPO/tools/lifecycle_observer/observer.cpp" "$REPO/tools/lifecycle_observer/fixture.cpp" -pthread -o "$OUT/observer-fixture"
 ;;
qnx)
 : "${QNX_HOST:?}"; : "${QNX_TARGET:?}"
 # qcc writes intermediate objects beside inputs; copy to private build output.
 cp "$REPO/tools/lifecycle_observer/observer.cpp" "$OUT/observer.cpp"
 cp "$REPO/vendor/nbt/src/dsi_client.cpp" "$OUT/dsi_client.cpp"
 (cd "$OUT"; "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -O2 -Wall -Wextra -Werror -I"$REPO/vendor/nbt/src" observer.cpp dsi_client.cpp -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lsocket -o lifecycle-observer-qnx
 "$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws lifecycle-observer-qnx > readelf.txt
 "$QNX_HOST/usr/bin/ntoarm-g++" --version > compiler.txt)
 ;;
*) echo 'Expected host or qnx' >&2; exit 64 ;;
esac
