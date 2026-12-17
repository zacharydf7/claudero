#!/usr/bin/env bash
# Compiles the servers inside the builder container, reconfiguring only when BUILDER_CONFIGURE changes.
set -euo pipefail
cd /rathena
if [ ! -f Makefile ] || [ "$(cat .configure-args 2>/dev/null)" != "$BUILDER_CONFIGURE" ]; then
    ./configure $BUILDER_CONFIGURE
    echo "$BUILDER_CONFIGURE" > .configure-args
    make clean
fi
# skill.cpp alone takes about 3.5 GB, close to the builder's 4 GB (docker-compose.prod.yml), so compile one at a time.
make server -j"${BUILD_JOBS:-1}"
