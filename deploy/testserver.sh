#!/usr/bin/env bash
# The test server on this PC (PROGRESSION.md, phase 0). It runs the committed HEAD with the servers GitHub compiled
# from it, on a database loaded from a dump of the live game data, throttled so the PC stays responsive.
#   deploy/testserver.sh dump     saves the live game data (no logins, passwords, emails or IPs) to the data folder
#   deploy/testserver.sh up       starts it from HEAD and the newest dump, on a fresh database
#   deploy/testserver.sh down     stops it and drops its database
#   deploy/testserver.sh sql      runs SQL from stdin (or the arguments) on its database
# Everything it writes goes to $CLAUDERO_TEST_DATA (default ~/claudero-test), outside the repo, and is never
# published. The servers listen on this PC only: login 127.0.0.1:6901, database 127.0.0.1:3308. Each character's
# account logs in as test<account id> with the password "tester" (the client wants at least 6 characters).
# CLAUDERO_TEST_SLOT=2 (up to 9) works a second test server beside the first, so two sessions can each run one: its
# containers are claudero-test2-*, every port is 10 higher (login 6911), and its data goes to $CLAUDERO_TEST_DATA2
# (default ~/claudero-test2).
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
slot="${CLAUDERO_TEST_SLOT:-1}"
[[ "$slot" =~ ^[1-9]$ ]] || { echo "CLAUDERO_TEST_SLOT must be 1 to 9, not $slot." >&2; exit 1; }
suffix="${slot#1}"
data_variable="CLAUDERO_TEST_DATA$suffix"
data="${!data_variable:-$HOME/claudero-test$suffix}"
mkdir -p "$data"
export TEST_DATA="$(cd "$data" && pwd -W 2>/dev/null || pwd)"
export TEST_PROJECT="claudero-test$suffix"
offset=$(( (slot - 1) * 10 ))
export TEST_LOGIN_PORT=$((6901 + offset)) TEST_CHAR_PORT=$((6122 + offset)) TEST_MAP_PORT=$((5122 + offset))
export TEST_DB_PORT=$((3308 + offset))
dc() { docker compose -p "$TEST_PROJECT" -f "$repo/deploy/testserver/docker-compose.yml" "$@"; }
sql() { dc exec -T db mariadb -uragnarok -pragnarok ragnarok "$@"; }

# Game data only. Every other table comes over empty, so scripts that query it still load; login and its logs stay
# behind entirely (main.sql creates them).
data_tables=(char inventory cart_inventory storage skill acc_reg_num acc_reg_str char_reg_num char_reg_str
    global_acc_reg_num global_acc_reg_str quest achievement bestiary_log gear_locker locker1 locker2 locker3 locker4
    locker5 locker6 locker7 locker8 locker9 locker10 garden_plot garden_plant garden_giant garden_gate garden_half
    garden_slate friends homunculus skill_homunculus mercenary mercenary_owner pet mapreg market restock sc_data
    bonus_script picklog mvplog npclog)
private_tables=(login loginlog ipbanlist)

dump() {
    local host out
    host="$(cat "$repo/deploy/.server")"
    out="$data/dump-$(date -u +%Y%m%d-%H%M).sql.gz"
    local ignore=""
    for table in "${private_tables[@]}"; do ignore+=" --ignore-table=ragnarok.$table"; done
    # Schema first, as CREATE TABLE IF NOT EXISTS so main.sql's tables and rows survive; then the game data, which
    # replaces its tables whole. --single-transaction reads a consistent copy without locking the live game.
    # shellcheck disable=SC2029
    ssh "root@$host" "/opt/claudero/deploy/compose.sh exec -T db sh -c '
        mariadb-dump -uroot -p\"\$MYSQL_ROOT_PASSWORD\" --single-transaction --no-data --skip-add-drop-table \
            $ignore ragnarok | sed \"s/^CREATE TABLE /CREATE TABLE IF NOT EXISTS /\"
        mariadb-dump -uroot -p\"\$MYSQL_ROOT_PASSWORD\" --single-transaction ragnarok ${data_tables[*]}'" |
        gzip >"$out.tmp"
    mv "$out.tmp" "$out"
    echo "Saved $out ($(du -h "$out" | cut -f1))"
}

up() {
    local dumpfile url archive servers setup
    dumpfile="$(ls -t "$data"/dump-*.sql.gz 2>/dev/null | head -1 || true)"
    setup=""
    [ "$slot" = 1 ] || setup="CLAUDERO_TEST_SLOT=$slot "
    [ -n "$dumpfile" ] || { echo "No dump in $data yet; run ${setup}deploy/testserver.sh dump first." >&2; exit 1; }
    url="$("$repo/deploy/servers-url.sh")"
    archive="$(basename "$url" .tar.gz)"
    servers="$data/servers/$archive"
    if [ ! -d "$servers" ]; then
        echo ">> Downloading the servers GitHub compiled from HEAD"
        mkdir -p "$servers.tmp"
        curl -fsSL --retry 3 "$url" | tar -xz -C "$servers.tmp" ||
            { echo "GitHub has no compiled servers for HEAD yet: $url" >&2; rm -rf "$servers.tmp"; exit 1; }
        mv "$servers.tmp" "$servers"
    fi
    dc down -v --remove-orphans >/dev/null 2>&1 || true

    echo ">> Exporting HEAD ($(git -C "$repo" log -1 --format='%h %s'))"
    rm -rf "$data/tree" "$data/initdb"
    mkdir -p "$data/tree" "$data/initdb"
    git -C "$repo" archive HEAD conf db npc sql-files | tar -x -C "$data/tree"
    cp "$servers"/*-server "$data/tree/"
    for folder in conf/import conf/msg_conf/import db/import; do
        mkdir -p "$data/tree/$folder"
        [ -d "$data/tree/$folder-tmpl" ] && cp -n "$data/tree/$folder-tmpl"/* "$data/tree/$folder/"
    done
    # The servers tell the client which ports to reach them on, so each listens on its slot's port inside its container
    # too.
    for file in "$repo"/deploy/testserver/conf/*.txt; do
        sed -e "s/\b6901\b/$TEST_LOGIN_PORT/; s/\b6122\b/$TEST_CHAR_PORT/; s/\b5122\b/$TEST_MAP_PORT/" "$file" \
            >"$data/tree/conf/import/$(basename "$file")"
    done
    mkdir -p "$data/tree/npc/test"
    cp "$repo"/deploy/testserver/npc/*.txt "$data/tree/npc/test/"
    cp "$data/tree/sql-files"/{main,logs,web,roulette_default_data}.sql "$data/initdb/"

    echo ">> Loading $(basename "$dumpfile")"
    dc up -d db
    until sql -e "SELECT 1 FROM login LIMIT 1" >/dev/null 2>&1; do sleep 2; done
    gunzip -c "$dumpfile" | sql
    # The server-link account (s1/p1 from main.sql) needs its password hashed, like every other one here.
    sql <<'SQL'
UPDATE login SET user_pass = MD5(user_pass) WHERE account_id = 1;
INSERT INTO login (account_id, userid, user_pass, sex, group_id)
SELECT DISTINCT account_id, CONCAT('test', account_id), MD5('tester'), 'M', 99 FROM `char`;
CREATE TABLE bench_case (id INT AUTO_INCREMENT PRIMARY KEY, account_id INT NOT NULL, char_id INT NOT NULL,
    mob_id INT NOT NULL, skill_id INT NOT NULL DEFAULT 0, skill_lv INT NOT NULL DEFAULT 0,
    ground TINYINT NOT NULL DEFAULT 0, actions INT NOT NULL, wait_ms INT NOT NULL, rest_ms INT NOT NULL DEFAULT 0,
    spheres INT NOT NULL DEFAULT 0, buffs VARCHAR(255) NOT NULL DEFAULT '', incoming TINYINT NOT NULL DEFAULT 0,
    bonus VARCHAR(255) NOT NULL DEFAULT '', mount VARCHAR(20) NOT NULL DEFAULT '', pre VARCHAR(100) NOT NULL DEFAULT '',
    state TINYINT NOT NULL DEFAULT 0);
CREATE TABLE bench_result (case_id INT NOT NULL, n INT NOT NULL, damage INT NOT NULL, KEY (case_id));
CREATE TABLE bench_snapshot (case_id INT NOT NULL, name VARCHAR(20) NOT NULL, value INT NOT NULL, KEY (case_id));
SQL
    dc up -d login char map
    echo ">> Starting (about two minutes)"
    timeout 600 bash -c "until docker logs $TEST_PROJECT-map 2>&1 | grep -q \"Server is 'ready'\"; do sleep 5; done"
    docker logs "$TEST_PROJECT-map" 2>&1 | grep -E "NPCs:|Server is 'ready'"
}

case "${1:-}" in
    dump) dump ;;
    up) up ;;
    down) dc down -v --remove-orphans ;;
    sql) shift; sql "$@" ;;
    *) sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
