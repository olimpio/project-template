#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
image=$(docker build --quiet .)
exec docker run --rm --network=none --read-only --cap-drop=ALL \
    --tmpfs /tmp:rw,exec,nosuid,nodev,mode=1777 \
    --security-opt=no-new-privileges "$image"
