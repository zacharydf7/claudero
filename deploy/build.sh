#!/usr/bin/env bash
# Compiles the servers in a fresh checkout, inside the builder container (.github/workflows/release_servers.yml).
set -euo pipefail
cd /rathena
./configure $BUILDER_CONFIGURE
make server -j"$(nproc)"
