#!/bin/sh
# Separate bounded observer; no display, controller commands or deployment.
set -eu
: "${QNX_HOST:?}"
: "${QNX_TARGET:?}"
mkdir -p build
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -Ivendor/nbt/src -Isrc tools/probe_v2_inputs.cpp vendor/nbt/src/dsi_client.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lsocket -o build/supra-v2-input-observer-qnx
