#!/usr/bin/env bash
# One-time setup on the server after the repo is cloned to /opt/claudero: deploy/setup.sh <public-ip>
# Safe to re-run; existing secrets in deploy/.env are kept.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo"
public_ip="${1:?Usage: deploy/setup.sh <public-ip>}"
random() { tr -dc 'A-Za-z0-9' </dev/urandom | head -c "$1"; }

if [ ! -f deploy/.env ]; then
    umask 077
    cat > deploy/.env <<ENV
# Server settings and secrets. After editing, run deploy/update.sh (or deploy/release.sh from your PC).
PUBLIC_IP=$public_ip
PORTAL_HOST=${public_ip//./-}.sslip.io
# Shown on the game's server list and the portal (at most 20 characters).
SERVER_NAME=EvermoreRO
DB_PASSWORD=$(random 32)
DB_ROOT_PASSWORD=$(random 32)
# The account the char and map servers use to log in to the login server.
INTER_SERVER_USER=srv_$(random 8)
INTER_SERVER_PASSWORD=$(random 20)
PORTAL_SECRET=$(random 48)
ENV
    umask 022
fi
set -a
. deploy/.env
set +a

deploy/render-config.sh
python3 -I deploy/build-patch.py
mkdir -p /srv/claudero/downloads
dc() { deploy/compose.sh "$@"; }

echo ">> Building images and compiling the servers (the first build takes a while)"
dc build
dc run --rm -T builder bash /rathena/deploy/build.sh

echo ">> Starting the database"
dc up -d db
# TCP only answers once first-run initialization (which loads sql-files/) has finished.
until dc exec -T db mariadb -h127.0.0.1 -uragnarok -p"$DB_PASSWORD" ragnarok -e 'SELECT 1 FROM login LIMIT 1' \
    >/dev/null 2>&1; do sleep 3; done

# rAthena ships the char/map-to-login link account as s1/p1; anyone who knows that could attach a rogue server.
dc exec -T db mariadb -uragnarok -p"$DB_PASSWORD" ragnarok -e \
    "UPDATE login SET userid='$INTER_SERVER_USER', user_pass=MD5('$INTER_SERVER_PASSWORD') WHERE account_id=1 AND sex='S';"

echo ">> Starting everything"
dc up -d --remove-orphans

printf '30 4 * * * root %s/deploy/backup.sh\n' "$repo" > /etc/cron.d/claudero-backup

echo ">> Done. Portal: https://$PORTAL_HOST  Game: $PUBLIC_IP:6900"
