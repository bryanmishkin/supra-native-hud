#!/bin/sh
# Offline target build only; no deployment or execution.
set -eu
: "${QNX_HOST:?}"
: "${QNX_TARGET:?}"
mkdir -p build
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o build/supra-v23-sport-worker-qnx

"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_V2_RESIDENT -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp \
 src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp -lpcap -lsocket -o build/supra-v23-resident-qnx
