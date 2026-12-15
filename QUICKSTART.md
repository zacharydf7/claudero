# EvermoreRO — Pre-Renewal rAthena Server (Docker)

A pre-renewal Ragnarok Online private server built on [rAthena](https://github.com/rathena/rathena),
running fully in Docker (3 game servers + MariaDB).

## What's configured

| Setting            | Value                                              |
|--------------------|----------------------------------------------------|
| Emulator           | rAthena (latest)                                   |
| Mode               | **Pre-Renewal** (`#define PRERE` in `src/config/renewal.hpp`) |
| Server name        | `EvermoreRO` (`tools/docker/asset/char_conf.txt`)  |
| Self-registration  | Enabled (`conf/import/login_conf.txt`)             |
| Rates              | 5x EXP / 3x drop (`conf/import/battle_conf.txt`)   |
| DB                 | MariaDB, db/user/pass = `ragnarok`                 |
| Ports              | login `6900`, char `6121`, map `5121`, db `3306`   |

> All custom settings live in `conf/import/*` and `tools/docker/asset/*` so that
> pulling rAthena updates won't overwrite them.

## First-time setup

> Start **Docker Desktop** first and wait until it says "Engine running".

All commands run from the `tools/docker` directory:

```bash
cd tools/docker

# 1. Build the compiler/runtime image
docker compose build

# 2. Compile the three servers (writes login/char/map binaries to the repo root)
docker compose run --rm builder

# 3. Start everything (db is initialized from sql-files/ on first run)
docker compose up -d
```

Check status / logs:

```bash
docker compose ps
docker compose logs -f map      # Ctrl-C to stop following
```

Stop the server (keeps your database):

```bash
docker compose down
```

Wipe the database and start fresh:

```bash
docker compose down --volumes
```

## Accounts & becoming a GM

To register an account, type a brand-new username at the client login and a
password ending in `_M` or `_F` (e.g. `secret_M`); the suffix sets the character
sex and isn't part of the password. To make it a full admin (group 99):

```bash
docker compose exec db mariadb -uragnarok -pragnarok ragnarok \
  -e "UPDATE login SET group_id=99 WHERE userid='YOUR_NAME';"
```

rAthena's built-in **`s1` / `p1`** account isn't a player account: the char and
map servers use it to log in to the login server, so the game client can't use it.

## Connecting a client

The server is only half of the setup — you also need a **pre-renewal RO client**
configured to point at this server. In short:

1. Get a pre-packaged client kit compatible with packetver `20260219` (the value
   in `docker-compose.yml` → `BUILDER_CONFIGURE`). Changing your client means
   changing that packetver and recompiling (`docker compose run --rm builder`).
2. Edit the client's `data/clientinfo.xml` (or `sclientinfo.xml`) so the
   `<address>` points to your server:
   - Same PC: `127.0.0.1`
   - LAN / internet friends: your machine's LAN IP or public IP — and set the
     **same IP** in `tools/docker/asset/char_conf.txt` (`char_ip`) and
     `tools/docker/asset/map_conf.txt` (`map_ip`), then restart with
     `docker compose down && docker compose up -d`.
3. Port-forward `6900`, `6121`, and `5121` on your router if friends connect over
   the internet.

## Hosting online

See [deploy/README.md](deploy/README.md): a Hetzner VPS, provisioned with one
script, plus a portal for server status and bug/feature requests.

## Common tweaks

- **Rates:** edit `conf/import/battle_conf.txt`, then `docker compose restart map`.
- **Renewal vs pre-renewal:** toggle `#define PRERE` in `src/config/renewal.hpp`,
  then recompile (`docker compose run --rm builder`) and restart.
- **MySQL access from host:** host `localhost`, port `3306`, user/pass `ragnarok`.
