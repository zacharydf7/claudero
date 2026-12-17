#!/usr/bin/env bash
# Compiles the renewal test servers on this PC: renewal/compose.sh run --rm --no-deps -T builder bash renewal/build.sh
set -euo pipefail
cd /rathena
[ -f Makefile ] || ./configure $BUILDER_CONFIGURE
make server -k -j"$(nproc)"
