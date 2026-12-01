#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
: "${QNX_HOST:?licensed SDK required}"
: "${QNX_TARGET:?matching target required}"
mkdir -p build
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 \
 -Ivendor/nbt/src -Isrc tools/factory_torque_probe.cpp vendor/nbt/src/dsi_client.cpp \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -lsocket -o build/supra-factory-torque-raw-qnx
