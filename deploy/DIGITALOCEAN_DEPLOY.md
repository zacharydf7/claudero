# Deploying ClaudeRO to DigitalOcean

This stands up the *same* Docker stack you run locally, on a public Droplet, with
the public IP advertised to clients and basic hardening. The whole thing is
automated by [`deploy.sh`](deploy.sh).

## 1. Create the Droplet

In the DigitalOcean control panel → **Create → Droplets**:

| Setting       | Choice                                                        |
|---------------|--------------------------------------------------------------|
| Image         | **Ubuntu 24.04 (LTS) x64**                                    |
| Plan          | Basic → Regular. **2 vCPU / 4 GB** is comfortable; 1 vCPU/2GB works for a tiny group |
| Region        | Closest to you and your players (latency)                    |
| Authentication| **SSH key** (recommended) or password                        |
| Hostname      | `claudero`                                                    |

Create it, then note the Droplet's **public IPv4 address**.

> Tip: the **build** step compiles the map-server (~heavy). On a 1 GB droplet the
> linker can run out of memory. If you pick 1 GB RAM, add a swap file first:
> ```bash
> fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
> echo '/swapfile none swap sw 0 0' >> /etc/fstab
> ```

## 2. Connect and run the deploy script

From your PC (PowerShell or terminal):

```bash
ssh root@YOUR_DROPLET_IP
```

On the droplet, fetch and run the script (replace the IP):

```bash
# copy deploy.sh up first, OR paste it, OR host it somewhere and curl it.
# Easiest if you have it locally: from your PC run
#   scp deploy/deploy.sh root@YOUR_DROPLET_IP:/root/
# then on the droplet:
bash /root/deploy.sh YOUR_DROPLET_IP
```

The script will:
1. Install Docker + Compose
2. Clone rAthena into `/opt/claudero`
3. Apply ClaudeRO config (pre-renewal, packetver `20260107`, server name, **your
   public IP** as char/map address)
4. Generate a **strong random DB password** (default `ragnarok` is unsafe on a
   public box) and keep MariaDB **bound to localhost only**
5. Configure the firewall (`ufw`) to allow only SSH + ports 6900/6121/5121
6. Build the servers and start the stack
7. Promote the built-in `s1` account to GM

It prints a summary at the end. Build takes several minutes.

## 3. After it finishes

- **Change the `s1` password immediately** (it's the public admin account) — the
  exact command is in the script's final output.
- **Send each player a client** whose `data\clientinfo.xml` `<address>` is your
  **Droplet IP** (port 6900). Easiest: zip your working local client folder, edit
  that one line, and share it.

## 4. (Optional) A nicer address with DNS

If you have a domain, add an **A record** (e.g. `play.yourdomain.com →
DROPLET_IP`) and use that hostname in clientinfo instead of the raw IP. If you
ever rebuild the droplet, you only update DNS, not every client.

## Managing the server

```bash
cd /opt/claudero/tools/docker
docker compose ps            # status
docker compose logs -f map   # watch
docker compose down          # stop (keeps DB)
docker compose up -d         # start
docker compose down --volumes  # wipe DB and start fresh
```

## Security notes (public server)
- MariaDB is **not** exposed publicly (bound to `127.0.0.1`); admin it via
  `docker compose exec db mariadb ...` on the droplet.
- Only SSH + the three game ports are open.
- Consider adding `fail2ban` and disabling SSH password login if you used a key.
- Keep the box updated: `apt update && apt upgrade -y`.
- Back up the DB: `docker compose exec -T db mariadb-dump -uragnarok -p"$(cat /opt/claudero/.db_password)" ragnarok > backup.sql`
