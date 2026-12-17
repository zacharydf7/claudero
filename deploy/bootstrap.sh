#!/usr/bin/env bash
# First step on a fresh Ubuntu 24.04 server (deploy/provision.sh pipes it over SSH): installs Docker,
# adds swap, opens only the needed ports and creates the read-only GitHub deploy key.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -q
apt-get install -yq ca-certificates curl git ufw fail2ban

if ! command -v docker >/dev/null; then
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc]" \
        "https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
        > /etc/apt/sources.list.d/docker.list
    apt-get update -q
    apt-get install -yq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
systemctl enable --now docker fail2ban

# Room for a small server to run short of memory without stopping a program.
if ! swapon --show | grep -q /swapfile; then
    fallocate -l 2G /swapfile
    chmod 600 /swapfile
    mkswap /swapfile
    swapon /swapfile
    grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# Docker publishes its own ports past ufw; this covers everything else (SSH, and the host itself).
ufw allow OpenSSH
for port in 80/tcp 443/tcp 443/udp 6900/tcp 6121/tcp 5121/tcp 8888/tcp; do ufw allow "$port"; done
ufw --force enable

key=/root/.ssh/claudero_deploy
if [ ! -f "$key" ]; then
    ssh-keygen -q -t ed25519 -N "" -C "claudero-deploy@$(hostname)" -f "$key"
fi
grep -q 'claudero_deploy' /root/.ssh/config 2>/dev/null ||
    printf 'Host github.com\n    IdentityFile %s\n    IdentitiesOnly yes\n' "$key" >> /root/.ssh/config
ssh-keyscan -t ed25519 github.com 2>/dev/null >> /root/.ssh/known_hosts
sort -u -o /root/.ssh/known_hosts /root/.ssh/known_hosts
