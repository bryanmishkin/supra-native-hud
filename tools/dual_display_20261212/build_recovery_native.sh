#!/bin/sh
set -eu
[ "$#" = 1 ] || exit 2
repo=$(cd "$(dirname "$0")/../.." && pwd)
test ! -e "$1";mkdir "$1";out=$(cd "$1" && pwd)
docker run --rm --platform linux/amd64 --network none --cap-drop ALL --security-opt no-new-privileges --mount "type=bind,src=$repo,dst=/source,readonly" --mount "type=bind,src=$out,dst=/out" --env QNX_CONFIGURATION=/etc/qnx supra-qnx650-build:local sh -c '
set -eu
mkdir /tmp/source
cp -R /source/src /source/tools /source/tests /tmp/source/
cd /tmp/source
qcc="$QNX_HOST/usr/bin/qcc"
"$qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -DSUPRA_DUAL_DISPLAY -DSUPRA_MINIMAL_HUD -DSUPRA_V24 -DSUPRA_V23 -DSUPRA_V22 -DSUPRA_V2_RESIDENT -Isrc tools/dual_display_20261212/recovery_native.cpp src/hud_core.cpp src/tach_bitmap.cpp src/standalone_wire.cpp src/navigation_guard.cpp src/factory_lease.cpp src/factory_stream.cpp -lpcap -lsocket -o /out/recovery-native-qnx
"$qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -Isrc tools/dual_display_20261212/normal_boot_trial_native.cpp -o /out/normal-boot-trial-native-qnx
'
