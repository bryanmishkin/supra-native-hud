#!/bin/sh
# Build only the affected existing hook and supervisor, into a new private output.
# Does not load, install or execute any target artifact.
set -eu
: "${QNX_HOST:?}" "${QNX_TARGET:?}" "${OUT:?Set a new private directory}"
test ! -e "$OUT"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
# qcc emits intermediate objects beside relative input names. Keep those writes
# in a disposable source copy even when /source is mounted read-only.
scratch=$(mktemp -d /tmp/supra-handoff-build.XXXXXX)
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
cp -R src "$scratch/src"
mkdir "$scratch/tools"
cp tools/navigation_handoff_hook.cpp tools/supra_resident.cpp tools/supra_standalone.cpp "$scratch/tools/"
cd "$scratch"
qcc="$QNX_HOST/usr/bin/qcc"
"$qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -shared -fPIC \
 tools/navigation_handoff_hook.cpp -lsocket -o "$OUT/libsupra-navigation-handoff-experimental.so"
"$qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_V2_RESIDENT -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp \
 src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp -lpcap -lsocket -o "$OUT/supra-resident-qnx"
