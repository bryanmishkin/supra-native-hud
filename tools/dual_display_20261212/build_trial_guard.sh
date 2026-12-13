#!/bin/sh
# Compile only the offline-prepared trial guard; no application rebuild/install.
set -eu
[ "$#" = 1 ] || exit 64
repo=$(cd "$(dirname "$0")/../.." && pwd)
test ! -e "$1";mkdir -p "$1";out=$(cd "$1" && pwd)
sdk=${QNX_BUILD_IMAGE:-supra-qnx650-build:local}
docker image inspect --format '{{.Id}}' "$sdk" > "$out/sdk-image-id.txt"
docker run --rm --platform linux/amd64 --network none --cap-drop ALL --security-opt no-new-privileges \
 --mount "type=bind,src=$repo,dst=/source,readonly" --mount "type=bind,src=$out,dst=/out" \
 --env QNX_CONFIGURATION=/etc/qnx "$sdk" sh -c '
 set -eu
 "$QNX_HOST/usr/bin/ntoarm-g++" --version > /out/compiler.txt
 mkdir /tmp/source;cp -R /source/src /source/tools /tmp/source/;cd /tmp/source
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
  -Isrc tools/dual_display_20261212/trial_guard.cpp -o /out/supra-dual-trial-guard-qnx
 "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
  -Isrc tools/dual_display_20261212/trial_guard_native_rehearsal.cpp -o /out/trial-guard-native-rehearsal-qnx
 "$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V -Ws /out/supra-dual-trial-guard-qnx > /out/guard.readelf
 '
