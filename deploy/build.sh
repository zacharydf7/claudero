#!/usr/bin/env bash
# Compiles the servers inside the builder container, reconfiguring only when BUILDER_CONFIGURE changes.
set -euo pipefail
cd /rathena
if [ ! -f Makefile ] || [ "$(cat .configure-args 2>/dev/null)" != "$BUILDER_CONFIGURE" ]; then
    ./configure $BUILDER_CONFIGURE
    echo "$BUILDER_CONFIGURE" > .configure-args
    make clean
fi
make server -j"${BUILD_JOBS:-2}"
