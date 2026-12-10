#!/usr/bin/env bash
# Runs a portal maintenance command on the server, from your PC. Examples:
#   deploy/board.sh pull                          saves the board to ISSUES.local.md
#   deploy/board.sh show 3
#   deploy/board.sh image 12 > shot.png           saves an image attached to an item or comment
#   echo "Details..." | deploy/board.sh new feature "Short title"
#   echo "Fixed, please retest" | deploy/board.sh comment 3 --status awaiting_feedback
#   deploy/board.sh account create zach M --gm
#   deploy/board.sh announce "Double EXP this weekend!"   announces it to everyone in game
# Run deploy/board.sh help for every command.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
host="$(cat "$repo/deploy/.server")"
cli() { ssh "root@$host" "/opt/claudero/deploy/compose.sh exec -T portal node src/cli.ts $(printf '%q ' "$@")"; }

if [ "${1:-}" = "announce" ]; then
    message="${2:?Usage: deploy/board.sh announce \"<message>\"}"
    ssh "root@$host" "/opt/claudero/deploy/announce.sh $(printf '%q' "$message")"
elif [ "${1:-}" = "pull" ]; then
    cli board < /dev/null > "$repo/ISSUES.local.md"
    echo "Saved $(grep -c '^## #' "$repo/ISSUES.local.md" || true) active items to ISSUES.local.md"
else
    cli "$@"
fi
