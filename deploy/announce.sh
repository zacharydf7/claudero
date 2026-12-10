#!/usr/bin/env bash
# Announces a message to everyone in game within a few seconds (npc/custom/announcements.txt). Runs on the server;
# from your PC, use deploy/board.sh announce "<message>".
#   deploy/announce.sh "<message>"
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
message="${1:?Usage: deploy/announce.sh \"<message>\"}"
message="${message//\\/\\\\}"
message="${message//\'/\'\'}"
(set -a; . "$repo/deploy/.env"; set +a
 docker exec -e MYSQL_PWD="$DB_ROOT_PASSWORD" rathena-db mariadb -uroot ragnarok \
     -e "INSERT INTO server_announce (message) VALUES ('$message')")
