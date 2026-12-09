#!/usr/bin/env bash
#
# ClaudeRO — DigitalOcean (Ubuntu) one-shot deploy for a pre-renewal rAthena server.
# Run this ON the droplet as root (or with sudo). Idempotent-ish: safe to re-run.
#
#   curl -fsSL https://YOUR-URL/deploy.sh | bash -s -- <PUBLIC_IP>
# or
#   bash deploy.sh <PUBLIC_IP>
#
# If PUBLIC_IP is omitted, it is auto-detected from the DO metadata service.
#
set -euo pipefail

### ---- settings you may want to tweak ----
PACKETVER="20260107"          # must match the client exe your players use
SERVER_NAME="ClaudeRO"
INSTALL_DIR="/opt/claudero"
RATHENA_REPO="https://github.com/rathena/rathena.git"
### ----------------------------------------

PUBLIC_IP="${1:-}"
if [ -z "$PUBLIC_IP" ]; then
  PUBLIC_IP="$(curl -fsS http://169.254.169.254/metadata/v1/interfaces/public/0/ipv4/address || true)"
fi
if [ -z "$PUBLIC_IP" ]; then
  echo "ERROR: could not determine public IP. Pass it as the first argument: bash deploy.sh 203.0.113.10"
  exit 1
fi
echo ">> Using public IP / advertised address: $PUBLIC_IP"

# A strong DB password, generated once and saved.
DB_PASS_FILE="${INSTALL_DIR}/.db_password"

echo ">> [1/7] Installing Docker + Compose plugin..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y ca-certificates curl git ufw
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker

echo ">> [2/7] Cloning rAthena into ${INSTALL_DIR}..."
mkdir -p "$INSTALL_DIR"
if [ ! -d "${INSTALL_DIR}/.git" ]; then
  git clone --depth 1 "$RATHENA_REPO" "$INSTALL_DIR"
fi
cd "$INSTALL_DIR"

echo ">> [3/7] Generating / loading DB password..."
if [ ! -f "$DB_PASS_FILE" ]; then
  tr -dc 'A-Za-z0-9' </dev/urandom | head -c 24 > "$DB_PASS_FILE"
  chmod 600 "$DB_PASS_FILE"
fi
DB_PASS="$(cat "$DB_PASS_FILE")"

echo ">> [4/7] Applying ClaudeRO configuration..."

# --- Pre-renewal ---
sed -i 's|^//#define PRERE|#define PRERE|' src/config/renewal.hpp

# --- Packetver in compose ---
sed -i "s|--enable-packetver=[0-9]*|--enable-packetver=${PACKETVER}|" tools/docker/docker-compose.yml

# --- Do NOT expose MariaDB to the public internet: bind 3306 to localhost only ---
sed -i 's|^\(\s*\)- "3306:3306"|\1- "127.0.0.1:3306:3306"|' tools/docker/docker-compose.yml

# --- Strong DB password in compose env ---
sed -i "s|MYSQL_ROOT_PASSWORD: .*|MYSQL_ROOT_PASSWORD: ${DB_PASS}|" tools/docker/docker-compose.yml
sed -i "s|MYSQL_PASSWORD: .*|MYSQL_PASSWORD: ${DB_PASS}|"        tools/docker/docker-compose.yml

# --- Server advertises the PUBLIC IP for char + map, plus the strong DB password ---
cat > tools/docker/asset/char_conf.txt <<EOF
// ClaudeRO char-server overrides
server_name: ${SERVER_NAME}
login_ip: login
char_ip: ${PUBLIC_IP}
EOF

cat > tools/docker/asset/map_conf.txt <<EOF
// ClaudeRO map-server overrides
char_ip: char
map_ip: ${PUBLIC_IP}
EOF

cat > tools/docker/asset/inter_conf.txt <<EOF
// ClaudeRO inter-server overrides (DB host = docker service "db")
login_server_ip: db
ipban_db_ip: db
char_server_ip: db
map_server_ip: db
log_db_ip: db
// Strong DB credentials (match docker-compose env)
login_server_pw: ${DB_PASS}
ipban_db_pw: ${DB_PASS}
char_server_pw: ${DB_PASS}
map_server_pw: ${DB_PASS}
log_db_pw: ${DB_PASS}
EOF

# --- Account self-registration ---
mkdir -p conf/import
cat > conf/import/login_conf.txt <<'EOF'
// ClaudeRO login-server overrides
new_account: yes
use_MD5_passwords: no
EOF

# --- Rates (5x exp / 3x drop) ---
cat > conf/import/battle_conf.txt <<'EOF'
// ClaudeRO rates (100 = 1x)
base_exp_rate: 500
job_exp_rate: 500
mvp_exp_rate: 500
item_rate_common: 300
item_rate_heal: 300
item_rate_use: 300
item_rate_equip: 200
item_rate_card: 100
item_rate_common_boss: 200
item_rate_common_mvp: 100
EOF

echo ">> [5/7] Firewall (allow SSH + game ports only)..."
ufw allow OpenSSH || ufw allow 22/tcp
ufw allow 6900/tcp   # login
ufw allow 6121/tcp   # char
ufw allow 5121/tcp   # map
ufw --force enable

echo ">> [6/7] Building servers (this takes several minutes)..."
cd tools/docker
docker compose build
docker compose run --rm builder

echo ">> [7/7] Starting the stack..."
docker compose up -d

echo ">> Waiting for map-server to register with char-server..."
for i in $(seq 1 60); do
  if docker compose logs map 2>/dev/null | grep -aq "connected to char-server"; then break; fi
  sleep 3
done

echo ">> Promoting built-in account s1 to GM (group 99)..."
docker compose exec -T db mariadb -uragnarok -p"${DB_PASS}" ragnarok \
  -e "UPDATE login SET group_id=99 WHERE userid='s1';" || true

cat <<DONE

============================================================
 ClaudeRO is deployed.
   Public address : ${PUBLIC_IP}
   Ports          : login 6900 / char 6121 / map 5121
   Server name    : ${SERVER_NAME}  (pre-renewal, packetver ${PACKETVER})
   GM account     : s1 / p1   <-- CHANGE THIS PASSWORD (see below)
   DB password    : stored in ${DB_PASS_FILE}

 NEXT:
  1. Point every player's clientinfo.xml <address> to ${PUBLIC_IP}
  2. Change the s1 password ASAP:
       cd ${INSTALL_DIR}/tools/docker
       docker compose exec db mariadb -uragnarok -p"\$(cat ${DB_PASS_FILE})" ragnarok \\
         -e "UPDATE login SET user_pass='YOUR_NEW_PASS' WHERE userid='s1';"
  3. Manage: docker compose ps | logs -f map | down | up -d
============================================================
DONE
