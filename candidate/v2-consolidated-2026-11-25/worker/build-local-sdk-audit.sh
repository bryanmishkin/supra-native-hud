#!/bin/sh
# Existing authorized local Docker SDK image only. No download or activation.
# No network access, no device mounts, no execution of generated target files.
set -eu
[ "$#" -eq 1 ] || { echo 'usage: build-local-sdk-audit.sh NEW_OUTPUT_DIRECTORY' >&2; exit 64; }
ROOT=$(cd "$(dirname "$0")" && pwd)
IMAGE=${QNX_BUILD_IMAGE:-supra-qnx650-build:local}
command -v docker >/dev/null || { echo 'Local Docker CLI unavailable' >&2; exit 2; }
docker image inspect "$IMAGE" >/dev/null 2>&1 || { echo 'Existing authorized SDK image unavailable; do not pull or recreate it automatically' >&2; exit 2; }
mkdir "$1"; OUT=$(cd "$1" && pwd)
CONTAINER=$(docker create --platform linux/amd64 --network none --cap-drop ALL --security-opt no-new-privileges --mount "type=bind,src=$ROOT,dst=/source,readonly" --env QNX_CONFIGURATION=/etc/qnx "$IMAGE" sh -c 'set -eu; cp -R /source /tmp/current-build; cd /tmp/current-build; sh ./build-target-audit.sh /tmp/audit-results')
trap 'docker rm -f "$CONTAINER" >/dev/null' EXIT HUP INT TERM
# Capture the compiler log even on failure; never copy an SDK/license image.
if docker start -a "$CONTAINER" > "$OUT/build.log" 2>&1; then :; else cat "$OUT/build.log" >&2; exit 2; fi
STATUS=$(docker inspect --format '{{.State.ExitCode}}' "$CONTAINER")
[ "$STATUS" = 0 ] || { cat "$OUT/build.log" >&2; exit "$STATUS"; }
docker cp "$CONTAINER:/tmp/audit-results/." "$OUT/"
printf '%s\n' 'Compiled audit-only files, not authorized for vehicle operation.'
