#!/usr/bin/env bash
# Deploys the pushed master branch to the server, from your PC: deploy/release.sh [--restart] [--now]
# (--now restarts without warning players first; see deploy/update.sh)
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
host="$(cat "$repo/deploy/.server")"

git -C "$repo" fetch -q origin master
commit="$(git -C "$repo" rev-parse HEAD)"
if [ "$commit" != "$(git -C "$repo" rev-parse origin/master)" ]; then
    echo "HEAD isn't origin/master; push (or check out master) first." >&2
    exit 1
fi
# Wait before pulling, so a failed compile leaves the live server as it was.
servers="$("$repo/deploy/servers-url.sh")"
if ! curl -fsIL "$servers" >/dev/null 2>&1; then
    echo ">> Waiting up to 30 minutes for GitHub to compile the servers: https://github.com/zacharydf7/claudero/actions"
    if ! curl -fsIL --retry 120 --retry-delay 15 --retry-all-errors "$servers" >/dev/null 2>&1; then
        echo "GitHub has no compiled servers for this commit." >&2
        exit 1
    fi
fi
# Pull in one SSH command and run update.sh in the next, so bash never runs a script that git is rewriting. It takes
# this commit rather than the newest, whose servers may still be compiling.
old="$(ssh "root@$host" "cd /opt/claudero && git rev-parse HEAD && git fetch -q && git merge -q --ff-only $commit" |
    head -1)"
ssh "root@$host" "/opt/claudero/deploy/update.sh $old $*"
