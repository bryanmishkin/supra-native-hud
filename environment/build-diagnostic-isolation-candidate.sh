#!/bin/sh
# Private offline worker only. No deployment, supervisor, menu or package edits.
set -eu
: "${QNX_HOST:?}" "${QNX_TARGET:?}" "${DIAGNOSTIC_ISOLATION_OUTPUT:?New private output directory}"
mkdir "$DIAGNOSTIC_ISOLATION_OUTPUT"
"$QNX_HOST/usr/bin/ntoarm-g++" --version > "$DIAGNOSTIC_ISOLATION_OUTPUT/compiler.txt"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_MINIMAL_HUD -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS=10 -DSUPRA_FACTORY_DIAGNOSTICS -DSUPRA_DIAGNOSTIC_ISOLATION \
 -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$DIAGNOSTIC_ISOLATION_OUTPUT/supra-standalone-parked-qnx"
"$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws "$DIAGNOSTIC_ISOLATION_OUTPUT/supra-standalone-parked-qnx" > "$DIAGNOSTIC_ISOLATION_OUTPUT/worker.readelf"
