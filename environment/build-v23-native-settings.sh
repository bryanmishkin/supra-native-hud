#!/bin/sh
# Separate offline prototype: no head-unit loading or installation.
set -eu
: "${QNX_HOST:?}"
: "${SUPRA_RUNTIME:?Retained head-unit runtime library directory}"
mkdir -p build
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -fPIC -shared -DSUPRA_V23_SETTINGS -DSUPRA_V22_SETTINGS -Isrc tools/v2_native_settings.cpp -L"$SUPRA_RUNTIME" -lAppFramework.A -lCoreFramework.A -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -o build/libSupraV22Settings.so
