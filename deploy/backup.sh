#!/usr/bin/env bash
# Nightly database dump (cron, set up by deploy/setup.sh); keeps 14 days in /var/backups/claudero.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
dir=/var/backups/claudero
mkdir -p "$dir"
"$repo/deploy/compose.sh" exec -T db sh -c \
    'mariadb-dump -uragnarok -p"$MYSQL_PASSWORD" --single-transaction ragnarok' | gzip > "$dir/ragnarok-$(date -u +%F).sql.gz"
find "$dir" -name 'ragnarok-*.sql.gz' -mtime +14 -delete
