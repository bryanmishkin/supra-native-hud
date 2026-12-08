#!/bin/sh
# Offline ARM timing candidates only. Does not replace the released build.
set -eu
: "${QNX_HOST:?}"
: "${QNX_TARGET:?}"
: "${TIMING_OUTPUT:?Use a new private output directory}"
mkdir "$TIMING_OUTPUT"
for interval in 20 10 5; do
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
  -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS="$interval" \
  -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp \
  src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
  -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$TIMING_OUTPUT/supra-rpm-timing-$interval-qnx"
done
