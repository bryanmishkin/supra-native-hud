#!/bin/sh
set -eu
export QNX_HOST=/opt/qnx650/host/linux/x86
export QNX_TARGET=/opt/qnx650/target/qnx6
export QNX_CONFIGURATION=/etc/qnx
export PATH="$QNX_HOST/usr/bin:$PATH"
cd /output
cp /source/qnx_name_probe.c .
qcc -V4.4.2,gcc_ntox86 -Wc,-std=gnu99 -Wall -Wextra -Werror -O2 qnx_name_probe.c -o qnx-name-probe
mkifs -vv /source/qnx-name.build qnx-name.ifs
sha256sum "$QNX_TARGET/x86/boot/sys/procnto" "$QNX_TARGET/x86/boot/sys/startup-bios" "$QNX_TARGET/x86/lib/libc.so.3" qnx-name-probe qnx-name.ifs > runtime-input-hashes.txt
ntox86-readelf -h -l -d qnx-name-probe > qnx-name-probe.readelf
touch qnx-name-floppy.img
dinit -q -F -S 1440k -f qnx-name.ifs qnx-name-floppy.img
