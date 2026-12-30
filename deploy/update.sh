#!/usr/bin/env bash
# Applies what changed since <old-commit> (deploy/release.sh pulls first, then runs this):
# installs newly compiled servers when server code changed and restarts the game servers only when they need it.
# Before a restart it warns anyone online in game and waits 30 seconds, unless --now is given.
#   deploy/update.sh <old-commit> [--restart] [--now]
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo"
old="${1:?Usage: deploy/update.sh <old-commit> [--restart] [--now]}"
shift
fetch=0
restart=0
now=0
for flag in "$@"; do
    case "$flag" in
        --restart) restart=1 ;;
        --now) now=1 ;;
        *) echo "Unknown flag: $flag" >&2; exit 1 ;;
    esac
done
dc() { deploy/compose.sh "$@"; }

# Two updates at once write the same patch files, and the manifest then gives the checksum of a half-written one, which
# keeps every player's launcher from updating (#332). The second one waits, because <old-commit> is only right for its
# own release.
exec 9>deploy/generated/update.lock
if ! flock -n 9; then
    echo ">> Waiting for the update that's already running"
    flock 9
fi

changed="$(git diff --name-only "$old" HEAD)"
if [ "$(cat deploy/generated/servers-url 2>/dev/null)" != "$(deploy/servers-url.sh)" ]; then fetch=1; restart=1; fi
if grep -qE '^(conf/|db/|npc/|deploy/conf/|deploy/docker-compose\.prod\.yml)' <<<"$changed"; then restart=1; fi

before="$(cat deploy/generated/*.txt 2>/dev/null | sha256sum)"
deploy/render-config.sh
[ "$before" = "$(cat deploy/generated/*.txt | sha256sum)" ] || restart=1
(set -a; . deploy/.env; set +a; python3 -I deploy/build-patch.py)
mkdir -p /srv/claudero/downloads /srv/claudero/images
# The portal mounts this folder, so it has to exist before `up` creates the portal container.
mkdir -p deploy/generated/updates

# Rebuilding an image gives it a new ID even when nothing changed, and `up` then recreates every container using
# it (disconnecting players), so only rebuild the images whose inputs changed.
if grep -qE '^portal/' <<<"$changed"; then dc build --quiet portal; fi
if grep -qE '^tools/docker/Dockerfile' <<<"$changed"; then dc build --quiet builder; fi
if [ "$fetch" = 1 ]; then
    echo ">> Installing the compiled servers"
    deploy/fetch-servers.sh
fi
# `up` can recreate the game servers too, so the warning comes before it.
if [ "$restart" = 1 ] && [ "$now" = 0 ]; then
    online="$(deploy/online.sh || echo 0)"
    if [ "$online" -gt 0 ]; then
        echo ">> Warning the $online player(s) online, then waiting 30 seconds"
        deploy/announce.sh "The server will restart in 30 seconds to apply an update." || true
        sleep 20
        deploy/announce.sh "The server will restart in 10 seconds." || true
        sleep 10
    fi
fi
dc up -d --remove-orphans
if [ "$restart" = 1 ]; then
    echo ">> Restarting the game servers"
    # The map server saves everyone online as it stops, which needs the char server up, so it stops first.
    dc stop map
    dc restart login char web
    dc start map
fi
# What the portal's Updates page shows, written once the deploy succeeded. Each file is replaced in one rename, so the
# portal never reads half of one.
updates=deploy/generated/updates
git log -20 --format='%cI%x09%s' HEAD >"$updates/released.tsv.tmp"
mv "$updates/released.tsv.tmp" "$updates/released.tsv"
cp ROADMAP.md "$updates/ROADMAP.md.tmp"
mv "$updates/ROADMAP.md.tmp" "$updates/ROADMAP.md"
echo ">> Deployed $(git log -1 --format='%h %s')"
