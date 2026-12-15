# Connecting a Client to EvermoreRO

The server is running. To log in you need three things assembled into one folder:

1. **kRO game data** (the big download — sprites, maps, BGM)
2. **A patched Ragexe** (client .exe) matching server **packetver `20260219`** (the
   2026-02-19 Ragexe in `C:\Games\ClaudeRO` matches)
3. **`clientinfo.xml`** (already written for you in this folder → `127.0.0.1:6900`)

## Step-by-step (easiest path)

### 1. Get the full game data
Download a **kRO Full Client** (the standard community one is *"kRO Full Client –
includes BGM & RSU"*). Extract it to a folder, e.g. `C:\EvermoreRO-Client\`.
- Source: rAthena → **Client Releases** forum (free account needed to download).
- This is data only and works with any matching Ragexe.

### 2. Get a patched client executable
You need a **Ragexe/RagexeRE** that is "diffed" (patched) so it reads custom
server info, skips the official login/SSO, and allows custom data.
- Easiest: download a **pre-patched 2021-11 RagexeRE** from the same Client
  Releases section (look for one posted *with* a clientinfo example).
- Or patch a raw Ragexe yourself with **WARP** (the current patcher; successor to
  NEMO): https://github.com/Neo-Mind/WARP
  - Recommended patches: *Read Data Folder First*, *Disable 1rag1 Type Parameters*,
    *Skip Service Select*, *Always Load Korea ExternalSettings*,
    *Enable Multiple GRFs*, *Use Plain Text Description (RogueRE)*.

> **Important — packetver match:** whatever exe you use, tell me its date
> (e.g. "2021-11-17 RagexeRE"). If it isn't `20260219`, I'll set the server's
> packetver to match in `tools/docker/docker-compose.yml` and recompile. A
> mismatch causes "rejected from server" / instant disconnects.

### 3. Drop in the config + translation
Copy this folder's **`clientinfo.xml`** into the client's **`data\`** folder:
`C:\EvermoreRO-Client\data\clientinfo.xml`
(If your exe looks for `sclientinfo.xml`, copy it under that name too.)

For English text/sprites, also extract **zackdreaver/ROenglishRE**
(https://github.com/zackdreaver/ROenglishRE) into the client and add its GRF to
`DATA.INI`, or merge it into `data\`.

### 4. Run it
1. Make sure the server is up: in `tools/docker`, `docker compose ps` shows
   login/char/map all `Up`.
2. Run the patched `.exe` (not the original `ragexe.exe`/patcher).
3. Register an account: type a new username and a password ending in `_M`
   (male) or `_F` (female). See QUICKSTART.md to make it a GM. (`s1`/`p1` is the
   servers' internal link account, not a player login.) On the hosted server,
   accounts are created for you instead; see deploy/README.md.
4. Create a character — you'll spawn and can use GM commands like `@go 0`,
   `@item`, `@warp`, `@mobinfo`.

## Troubleshooting
- **"Failed to connect" at login** → server down, or firewall blocking 6900.
  Allow the ports or check `docker compose logs login`.
- **Connects then disconnects at char select** → packetver mismatch (see step 2)
  or wrong `<version>`/`<langtype>` in clientinfo.
- **Black screen / missing sprites** → translation/data not merged, or exe not
  patched with *Read Data Folder First*.
- **"rejected from server"** → packetver mismatch — report your exe date to me.
