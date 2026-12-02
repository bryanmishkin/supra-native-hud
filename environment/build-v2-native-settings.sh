#!/bin/sh
# Build-only prototype. No plugin installation or HMI restart.
set -eu
: "${QNX_HOST:?}"
: "${QNX_TARGET:?}"
: "${SUPRA_RUNTIME:?captured framework libraries required}"
mkdir -p build
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -fPIC -shared \
 -Isrc tools/v2_native_settings.cpp -L"$SUPRA_RUNTIME" -lAppFramework.A -lCoreFramework.A \
 -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -o build/libSupraV2Settings.so
