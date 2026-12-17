#!/usr/bin/env bash
# Installs the servers GitHub compiled from the checked-out source (.github/workflows/release_servers.yml).
set -euo pipefail
cd "$(dirname "$0")/.."
work="$(mktemp -d deploy/generated/servers.XXXXXX)"
trap 'rm -rf "$work"' EXIT
url="$(deploy/servers-url.sh)"
curl -fsSL --retry 3 -o "$work/servers.tar.gz" "$url"
tar -xzf "$work/servers.tar.gz" -C "$work"
# The running servers keep their old files open until they restart.
mv "$work"/*-server .
# What `make import` does: adds the import files that are new, and leaves the rest alone.
for folder in conf/import conf/msg_conf/import db/import; do
    mkdir -p "$folder"
    cp --update=none "$folder-tmpl"/* "$folder"
done
# Written last, so deploy/update.sh tries again after an install that failed.
echo "$url" >deploy/generated/servers-url
