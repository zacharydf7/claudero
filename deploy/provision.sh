#!/usr/bin/env bash
# One-time setup of a fresh Ubuntu 24.04 server, run from your PC (Git Bash): deploy/provision.sh <server-ip>
# Needs SSH access as root and the GitHub CLI signed in to an account that can add deploy keys.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
ip="${1:?Usage: deploy/provision.sh <server-ip>}"
slug="$(git -C "$repo" remote get-url origin | sed -E 's#^(https://github\.com/|git@github\.com:)##; s#\.git$##')"

echo "$ip" > "$repo/deploy/.server"
ssh -o StrictHostKeyChecking=accept-new "root@$ip" 'bash -s' < "$repo/deploy/bootstrap.sh"

key_file="$(mktemp)"
ssh "root@$ip" cat /root/.ssh/claudero_deploy.pub > "$key_file"
if ! gh repo deploy-key list --repo "$slug" | grep -qF "$(cut -d' ' -f2 "$key_file")"; then
    gh repo deploy-key add "$key_file" --repo "$slug" --title "server $ip"
fi
rm -f "$key_file"

ssh "root@$ip" "set -e
    [ -d /opt/claudero/.git ] || git clone -q git@github.com:$slug.git /opt/claudero
    cd /opt/claudero && git pull -q --ff-only && deploy/setup.sh $ip"
