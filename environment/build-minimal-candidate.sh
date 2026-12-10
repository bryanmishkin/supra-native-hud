#!/bin/sh
# Isolated target worker and native menus; no deployment.
set -eu
: "${QNX_HOST:?}" "${QNX_TARGET:?}" "${SUPRA_RUNTIME:?}" "${MINIMAL_OUTPUT:?New private output directory}"
mkdir "$MINIMAL_OUTPUT"
"$QNX_HOST/usr/bin/ntoarm-g++" --version > "$MINIMAL_OUTPUT/compiler.txt"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_MINIMAL_HUD -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS=10 -DSUPRA_FACTORY_DIAGNOSTICS \
 -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$MINIMAL_OUTPUT/supra-standalone-parked-qnx"
for kind in production rehearsal; do
 if [ "$kind" = production ]; then source_file=tools/v2_native_settings.cpp; else source_file=tools/v23_menu_rehearsal.cpp; fi
 mkdir "$MINIMAL_OUTPUT/$kind"
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -fPIC -shared \
 -DSUPRA_MINIMAL_SETTINGS -DSUPRA_V24_SETTINGS -DSUPRA_V23_SETTINGS -DSUPRA_V22_SETTINGS -Isrc "$source_file" \
 -L"$SUPRA_RUNTIME" -lAppFramework.A -lCoreFramework.A -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -o "$MINIMAL_OUTPUT/$kind/libSupraV22Settings.so"
done
"$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws "$MINIMAL_OUTPUT/supra-standalone-parked-qnx" > "$MINIMAL_OUTPUT/worker.readelf"
