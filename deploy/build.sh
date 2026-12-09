#!/usr/bin/env bash
# Compiles the servers inside the builder container, reconfiguring only when BUILDER_CONFIGURE changes.
set -euo pipefail
cd /rathena
if [ ! -f Makefile ] || [ "$(cat .configure-args 2>/dev/null)" != "$BUILDER_CONFIGURE" ]; then
    ./configure $BUILDER_CONFIGURE
    echo "$BUILDER_CONFIGURE" > .configure-args
    make clean
fi
# Each compiler process can take over 1 GB on the largest files, so compile one at a time below 3 GB of RAM.
memory_kb="$(awk '/^MemTotal:/ { print $2 }' /proc/meminfo)"
default_jobs=$(( memory_kb < 3 * 1024 * 1024 ? 1 : 2 ))
make server -j"${BUILD_JOBS:-$default_jobs}"
