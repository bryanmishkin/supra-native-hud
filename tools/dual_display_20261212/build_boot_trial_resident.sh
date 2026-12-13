#!/bin/sh
# Compile only the changed own supervisor in the retained isolated SDK.
set -eu
[ "$#" = 1 ] || { echo 'Usage: build_boot_trial_resident.sh NEW_OUTPUT'; exit 2; }
repo=$(cd "$(dirname "$0")/../.." && pwd)
test ! -e "$1";mkdir -p "$1";out=$(cd "$1" && pwd)
sdk=${QNX_BUILD_IMAGE:-supra-qnx650-build:local}
docker image inspect --format '{{.Id}}' "$sdk" > "$out/sdk-image-id.txt"
docker run --rm --platform linux/amd64 --network none --cap-drop ALL --security-opt no-new-privileges \
 --mount "type=bind,src=$repo,dst=/source,readonly" --mount "type=bind,src=$out,dst=/out" \
 --env QNX_CONFIGURATION=/etc/qnx "$sdk" sh -c '
 set -eu
 mkdir /tmp/source;cp -R /source/src /source/tools /tmp/source/;cd /tmp/source
 "$QNX_HOST/usr/bin/ntoarm-g++" --version > /out/compiler.txt
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
  -DSUPRA_DUAL_DISPLAY -DSUPRA_MINIMAL_HUD -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_V2_RESIDENT \
  -Isrc src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp \
  src/factory_lease.cpp src/factory_stream.cpp tools/supra_resident.cpp -lpcap -lsocket -o /out/supra-resident-qnx
 "$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws /out/supra-resident-qnx > /out/supra-resident-qnx.readelf
 '
