#!/usr/bin/env bash
# docker compose with the production overrides and deploy/.env, from any folder on the server.
repo="$(cd "$(dirname "$0")/.." && pwd)"
exec docker compose -p claudero --env-file "$repo/deploy/.env" \
    -f "$repo/tools/docker/docker-compose.yml" -f "$repo/deploy/docker-compose.prod.yml" "$@"
