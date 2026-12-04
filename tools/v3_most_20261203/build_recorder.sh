#!/bin/sh
# Build only this passive recorder; never invokes an interface or changes V1/V2.
set -eu
[ "$#" = 2 ] || { echo 'Usage: build_recorder.sh host|qnx NEW_OUTPUT_DIRECTORY' >&2; exit 2; }
SOURCE=$(cd "$(dirname "$0")" && pwd)
test ! -e "$2" || { echo 'Output directory must be new' >&2; exit 2; }
case "$1" in
  host)
    mkdir -p "$2"
    "${CC:-cc}" -std=c99 -D_DEFAULT_SOURCE -Wall -Wextra -Werror -O2 \
      "$SOURCE/passive_socketipc.c" -lpcap -o "$2/passive_socketipc-host"
    "${CC:-cc}" -std=c99 -D_DEFAULT_SOURCE -Wall -Wextra -Werror -O2 \
      "$SOURCE/early_recorder.c" -o "$2/early_recorder-host"
    ;;
  qnx)
    # Run inside the retained licensed QNX 6.5 Linux SDK environment.
    test -n "${QNX_HOST:-}" && test -x "$QNX_HOST/usr/bin/qcc"
    mkdir -p "$2"
    # QNX qcc writes its intermediate object beside the C input. Keep that
    # beside the new output, never in the read-only source checkout.
    cp "$SOURCE/passive_socketipc.c" "$2/passive_socketipc.c"
    cp "$SOURCE/early_recorder.c" "$2/early_recorder.c"
    (
      cd "$2"
      "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le -v -Wc,-std=gnu99 \
        -Wall -Wextra -Werror -O2 passive_socketipc.c \
        -lpcap -lsocket -o passive_socketipc-qnx
      "$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le -v -Wc,-std=gnu99 \
        -Wall -Wextra -Werror -O2 early_recorder.c -o early_recorder-qnx
    )
    ;;
  *) echo 'Expected host or qnx' >&2; exit 2 ;;
esac
