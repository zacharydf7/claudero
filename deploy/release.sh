#!/usr/bin/env bash
# Deploys the pushed master branch to the server, from your PC: deploy/release.sh [--rebuild] [--restart] [--now]
# (--now restarts without warning players first; see deploy/update.sh)
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
host="$(cat "$repo/deploy/.server")"

git -C "$repo" fetch -q origin master
if [ "$(git -C "$repo" rev-parse HEAD)" != "$(git -C "$repo" rev-parse origin/master)" ]; then
    echo "HEAD isn't origin/master; push (or check out master) first." >&2
    exit 1
fi
# Pull in one SSH command and run update.sh in the next, so bash never runs a script that git is rewriting.
old="$(ssh "root@$host" 'cd /opt/claudero && git rev-parse HEAD && git pull -q --ff-only' | head -1)"
ssh "root@$host" "/opt/claudero/deploy/update.sh $old $*"
