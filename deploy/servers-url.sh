#!/usr/bin/env bash
# Prints where GitHub publishes the servers compiled from the checked-out commit's source.
# The name is a hash of everything the compile reads, so commits that don't change the servers share one archive.
set -euo pipefail
cd "$(dirname "$0")/.."
inputs=(src 3rdparty configure Makefile.in tools/docker/Dockerfile tools/docker/docker-compose.yml deploy/build.sh)
key="$(git ls-tree HEAD -- "${inputs[@]}" | sha256sum | cut -c1-16)"
echo "https://github.com/zacharydf7/claudero/releases/download/servers/servers-$key.tar.gz"
