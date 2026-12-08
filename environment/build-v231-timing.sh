#!/bin/sh
# Public 2.0.1 candidate / internal 2.3.1. Only the worker is rebuilt.
# The measured 10ms setting is explicit; historical/default builds stay intact.
set -eu
: "${QNX_HOST:?}"
: "${QNX_TARGET:?}"
: "${V231_OUTPUT:?Use a new private output directory}"
mkdir "$V231_OUTPUT"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS=10 \
 -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp \
 src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$V231_OUTPUT/supra-v231-worker-qnx"
