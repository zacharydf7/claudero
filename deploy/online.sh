#!/usr/bin/env bash
# Prints how many characters are online in game. Runs on the server; from your PC, use deploy/board.sh online.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
(set -a; . "$repo/deploy/.env"; set +a
 docker exec -e MYSQL_PWD="$DB_ROOT_PASSWORD" rathena-db mariadb -uroot ragnarok -N \
     -e 'SELECT COUNT(*) FROM `char` WHERE online = 1')
