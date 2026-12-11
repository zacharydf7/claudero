#!/usr/bin/env bash
# Runs a portal maintenance command on the server, from your PC. Examples:
#   deploy/board.sh pull                          saves the board to ISSUES.local.md
#   deploy/board.sh show 3
#   deploy/board.sh file 12 > shot.png            saves a file attached to an item or comment
#   echo "Details..." | deploy/board.sh new feature "Short title"
#   echo "Fixed, please retest" | deploy/board.sh comment 3 --status awaiting_feedback
#   deploy/board.sh account create zach M --gm
#   deploy/board.sh announce "Double EXP this weekend!"   announces it to everyone in game
#   deploy/board.sh online                        prints how many characters are online in game
# Run deploy/board.sh help for every command.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
host="$(cat "$repo/deploy/.server")"
cli() { ssh "root@$host" "/opt/claudero/deploy/compose.sh exec -T portal node src/cli.ts $(printf '%q ' "$@")"; }

if [ "${1:-}" = "announce" ]; then
    message="${2:?Usage: deploy/board.sh announce \"<message>\"}"
    ssh "root@$host" "/opt/claudero/deploy/announce.sh $(printf '%q' "$message")"
elif [ "${1:-}" = "online" ]; then
    ssh "root@$host" /opt/claudero/deploy/online.sh
elif [ "${1:-}" = "pull" ]; then
    cli board < /dev/null > "$repo/ISSUES.local.md"
    echo "Saved $(grep -c '^## #' "$repo/ISSUES.local.md" || true) active items to ISSUES.local.md"
else
    cli "$@"
fi
