#!/bin/sh
# Only the demand/bounded-Get + clean sport-recovery pair. Research notifications
# are excluded. No installation, menus or prepared package are changed.
set -eu
: "${QNX_HOST:?}" "${QNX_TARGET:?}" "${FACTORY_FEED_OUTPUT:?New private output directory}"
mkdir "$FACTORY_FEED_OUTPUT"
"$QNX_HOST/usr/bin/ntoarm-g++" --version > "$FACTORY_FEED_OUTPUT/compiler.txt"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_MINIMAL_HUD -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS=10 -DSUPRA_FACTORY_DIAGNOSTICS \
 -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$FACTORY_FEED_OUTPUT/supra-standalone-parked-qnx"
"$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws "$FACTORY_FEED_OUTPUT/supra-standalone-parked-qnx" > "$FACTORY_FEED_OUTPUT/worker.readelf"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -DSUPRA_V2_RESIDENT -DSUPRA_V22 -DSUPRA_V23 -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o "$FACTORY_FEED_OUTPUT/supra-resident-qnx"
"$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws "$FACTORY_FEED_OUTPUT/supra-resident-qnx" > "$FACTORY_FEED_OUTPUT/resident.readelf"
