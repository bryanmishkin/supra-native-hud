#!/bin/sh
# Next revision: isolated worker/menu build only. No installation or release.
set -eu
: "${QNX_HOST:?}" "${QNX_TARGET:?}" "${SUPRA_RUNTIME:?}" "${RAMP_OUTPUT:?New private output directory}"
mkdir "$RAMP_OUTPUT"
export CABLEFREE_OUTPUT="$RAMP_OUTPUT/worker"
sh environment/build-cablefree-candidate.sh
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le_gpp -lang-c++ -Wc,-std=gnu++98 -Wall -Wextra -Werror -O2 -fPIC -shared \
 -DSUPRA_V24_SETTINGS -DSUPRA_V23_SETTINGS -DSUPRA_V22_SETTINGS -Isrc tools/v2_native_settings.cpp \
 -L"$SUPRA_RUNTIME" -lAppFramework.A -lCoreFramework.A -Wl,-rpath,/opt/sys/lib:/boot/lib:/lib -o "$RAMP_OUTPUT/libSupraV22Settings.so"
