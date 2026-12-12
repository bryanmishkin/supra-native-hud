#!/bin/sh
# Build only the renderer fixture and bounded native panel probe. No worker,
# resident, menu, startup, SDK image, or vehicle changes.
set -eu
[ "$#" = 2 ] || { echo 'Usage: build_components.sh retained-libscreen.so.1 NEW_OUTPUT'; exit 2; }
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
LIB=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
test -f "$LIB";test ! -e "$2";mkdir -p "$2";OUT=$(cd "$2" && pwd)
IMAGE=${QNX_BUILD_IMAGE:-supra-qnx650-build:local}
docker image inspect --format '{{.Id}}' "$IMAGE" > "$OUT/sdk-image-id.txt"
docker run --rm --platform linux/amd64 --network none --cap-drop ALL --security-opt no-new-privileges \
 --mount "type=bind,src=$ROOT,dst=/source,readonly" \
 --mount "type=bind,src=$LIB,dst=/target/libscreen.so,readonly" \
 --mount "type=bind,src=$OUT,dst=/out" --env QNX_CONFIGURATION=/etc/qnx "$IMAGE" sh -c '
 set -eu
 "$QNX_HOST/usr/bin/ntoarm-g++" --version > /out/compiler.txt
 cp /source/tools/dual_display_20261212/render.cpp /tmp/cluster-render.cpp
 cp /source/tools/dual_display_20261212/native_probe.cpp /tmp/native-probe.cpp
 cp /source/tools/dual_display_20261212/screen_inventory.cpp /tmp/screen-inventory.cpp
 cp /source/tools/dual_display_20261212/screen_rehearsal.cpp /tmp/screen-rehearsal.cpp
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -I/source/src /tmp/cluster-render.cpp -o /out/cluster-render-qnx
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++0x -Wall -Wextra -Werror -O2 \
 -I/source/src -I/source/tools/dual_display_20261212 -I/source/tools/pip/include -I/source/vendor/ryseek-pip \
 /tmp/native-probe.cpp -L/target -Wl,-rpath,/usr/lib:/lib -lscreen -lsocket -o /out/dual-panel-probe-qnx
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++0x -Wall -Wextra -Werror -O2 \
 -I/source/tools/dual_display_20261212 -I/source/tools/pip/include -I/source/vendor/ryseek-pip \
 /tmp/screen-inventory.cpp -L/target -Wl,-rpath,/usr/lib:/lib -lscreen -o /out/screen-inventory-qnx
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++0x -Wall -Wextra -Werror -O2 \
 -I/source/src -I/source/tools/dual_display_20261212 -I/source/tools/pip/include -I/source/vendor/ryseek-pip \
 /tmp/screen-rehearsal.cpp -L/target -Wl,-rpath,/usr/lib:/lib -lscreen -o /out/screen-rehearsal-qnx
 '
