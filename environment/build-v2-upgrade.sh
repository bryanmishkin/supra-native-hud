#!/bin/sh
# Offline V2 binaries only. Existing V1 gate/hook binaries are preserved.
set -eu
: "${QNX_HOST:?}"
: "${QNX_TARGET:?}"
sh environment/build-v2-sport-worker.sh
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V2_RESIDENT -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp \
 src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp -lpcap -lsocket -o build/supra-v2-resident-qnx
