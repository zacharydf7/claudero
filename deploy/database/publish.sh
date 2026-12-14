#!/usr/bin/env bash
# Uploads the Database pages' pictures that deploy/database/build.py wrote to deploy/generated/images, from your PC:
#   deploy/database/publish.sh
# Caddy serves them under /img/. Files are added or replaced in place, since Caddy mounts the folder itself.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
host="$(cat "$repo/deploy/.server")"
images="$repo/deploy/generated/images"
[ -d "$images/item" ] || { echo "No pictures in $images: run deploy/database/build.py first." >&2; exit 1; }

staging="$(mktemp -d)"
trap 'rm -rf "$staging"' EXIT
tar czf "$staging/images.tgz" -C "$images" .
echo ">> Uploading $(du -h "$staging/images.tgz" | cut -f1)"
scp -q "$staging/images.tgz" "root@$host:/tmp/images.tgz"
ssh "root@$host" 'mkdir -p /srv/claudero/images && tar xzf /tmp/images.tgz -C /srv/claudero/images \
    && rm /tmp/images.tgz'
echo "Published the pictures"
