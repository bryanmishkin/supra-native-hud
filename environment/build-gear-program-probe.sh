#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
: "${QNX_HOST:?licensed SDK required}"
: "${QNX_TARGET:?matching target required}"
: "${GEAR_PROBE_OUTPUT:?new private output pathname required}"
test ! -e "$GEAR_PROBE_OUTPUT"
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 \
 -Wall -Wextra -Werror -O2 -Ivendor/nbt/src -Isrc \
 tools/gear_program_probe.cpp vendor/nbt/src/dsi_client.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lsocket -o "$GEAR_PROBE_OUTPUT"
