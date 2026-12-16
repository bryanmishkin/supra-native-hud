#!/bin/sh
# Build the affected supervisor/worker only. No deployment or target execution.
set -eu
: "${QNX_HOST:?}" "${QNX_TARGET:?}" "${OUT:?New private output directory}"
test ! -e "$OUT"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
scratch=$(mktemp -d /tmp/supra-recovery-build.XXXXXX)
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
cp -R src vendor "$scratch/"
mkdir "$scratch/tools"
cp tools/supra_resident.cpp tools/supra_standalone.cpp "$scratch/tools/"
cd "$scratch"
"$QNX_HOST/usr/bin/ntoarm-g++" --version > "$OUT/compiler.txt"
qcc="$QNX_HOST/usr/bin/qcc"
"$qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_MINIMAL_HUD -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS=10 -DSUPRA_FACTORY_DIAGNOSTICS \
 -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$OUT/supra-standalone-parked-qnx"
"$qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_V2_RESIDENT -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp \
 -lpcap -lsocket -o "$OUT/supra-resident-qnx"
for name in supra-resident-qnx supra-standalone-parked-qnx; do
 "$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws "$OUT/$name" > "$OUT/$name.readelf"
done
