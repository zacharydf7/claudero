#!/usr/bin/env bash
# docker compose for the local renewal test server, from any folder: renewal/compose.sh up -d
repo="$(cd "$(dirname "$0")/.." && pwd)"
exec docker compose -p evermore-renewal -f "$repo/tools/docker/docker-compose.yml" -f "$repo/renewal/docker-compose.yml" "$@"
