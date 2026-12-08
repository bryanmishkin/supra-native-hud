#!/bin/sh
# Public2.1 development (internal2.4): isolated outputs only, no installation.
set -eu
: "${QNX_HOST:?}"
: "${QNX_TARGET:?}"
: "${SUPRA_RUNTIME:?}"
: "${V21_OUTPUT:?New private output directory required}"
mkdir "$V21_OUTPUT"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS=10 \
 -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp \
 src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$V21_OUTPUT/supra-public21-worker-qnx"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -fPIC -shared \
 -DSUPRA_V24_SETTINGS -DSUPRA_V23_SETTINGS -DSUPRA_V22_SETTINGS -Isrc tools/v2_native_settings.cpp \
 -L"$SUPRA_RUNTIME" -lAppFramework.A -lCoreFramework.A -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -o "$V21_OUTPUT/libSupraV22Settings.so"
