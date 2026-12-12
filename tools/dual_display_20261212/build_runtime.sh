#!/bin/sh
# Isolated target compilation. Never installs or replaces an existing component.
set -eu
[ "$#" = 3 ] || { echo 'Usage: build_runtime.sh RETAINED_RUNTIME RETAINED_SCREEN_LIBRARY NEW_OUTPUT'; exit 2; }
repo=$(cd "$(dirname "$0")/../.." && pwd)
runtime=$(cd "$1" && pwd)
screen=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
test -f "$screen";test ! -e "$3";mkdir -p "$3";out=$(cd "$3" && pwd)
sdk=${QNX_BUILD_IMAGE:-supra-qnx650-build:local}
docker image inspect --format '{{.Id}}' "$sdk" > "$out/sdk-image-id.txt"
docker run --rm --platform linux/amd64 --network none --cap-drop ALL --security-opt no-new-privileges \
 --mount "type=bind,src=$repo,dst=/source,readonly" --mount "type=bind,src=$runtime,dst=/runtime,readonly" \
 --mount "type=bind,src=$screen,dst=/target/libscreen.so,readonly" --mount "type=bind,src=$out,dst=/out" \
 --env QNX_CONFIGURATION=/etc/qnx "$sdk" sh -c '
 set -eu
 mkdir /tmp/source;cp -R /source/src /source/tools /source/vendor /tmp/source/;cd /tmp/source
 "$QNX_HOST/usr/bin/ntoarm-g++" --version > /out/compiler.txt
 qcc="$QNX_HOST/usr/bin/qcc"
 common="-V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2"
 defs="-DSUPRA_DUAL_DISPLAY -DSUPRA_MINIMAL_HUD -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22"
 $qcc $common $defs -DSUPRA_FACTORY_RPM -DSUPRA_FACTORY_RPM_FAST -DSUPRA_FACTORY_RPM_POLL_MS=10 -DSUPRA_FACTORY_DIAGNOSTICS \
  -Ivendor/nbt/src -Isrc src/factory_rpm.cpp vendor/nbt/src/dsi_client.cpp src/hud_core.cpp src/tach_bitmap.cpp \
  src/standalone_wire.cpp src/navigation_guard.cpp tools/supra_standalone.cpp \
  -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lpcap -lsocket -o /out/supra-standalone-parked-qnx
 $qcc $common $defs -DSUPRA_V2_RESIDENT -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp \
  src/navigation_guard.cpp src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp \
  -lpcap -lsocket -o /out/supra-resident-qnx
 $qcc -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++0x -Wall -Wextra -Werror -O2 \
  -Isrc -Itools/dual_display_20261212 -Itools/pip/include -Ivendor/ryseek-pip \
  tools/dual_display_20261212/cluster_producer.cpp -L/target -Wl,-rpath,/usr/lib:/lib -lscreen -lsocket -o /out/supra-cluster-producer-qnx
 for kind in production rehearsal;do
  mkdir /out/$kind
  if [ "$kind" = production ];then source_file=tools/v2_native_settings.cpp;else source_file=tools/v23_menu_rehearsal.cpp;fi
  $qcc $common -fPIC -shared -DSUPRA_DUAL_DISPLAY_SETTINGS -DSUPRA_MINIMAL_SETTINGS -DSUPRA_V24_SETTINGS -DSUPRA_V23_SETTINGS -DSUPRA_V22_SETTINGS \
   -Isrc "$source_file" -L/runtime -lAppFramework.A -lCoreFramework.A -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -o /out/$kind/libSupraV22Settings.so
 done
 for binary in supra-standalone-parked-qnx supra-resident-qnx supra-cluster-producer-qnx production/libSupraV22Settings.so;do
  "$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws /out/$binary > /out/$(basename "$binary").readelf
 done
 '
