# Hosting the server

The production server is one small Linux VPS running the same Docker stack as local play, plus:

- **portal**: a small website where players sign in with their game account to see server status, who's online,
  and a board of bug reports and feature requests, with attached images and documents
  ([portal/](../portal/)).
- **caddy**: HTTPS in front of the portal, with a free certificate for `<ip-with-dashes>.sslip.io`.

Secrets, the public IP and the server name live in `/opt/claudero/deploy/.env` on the server, which is created by
[setup.sh](setup.sh) and never committed.

## 1. Create the server (Hetzner Cloud)

1. Sign up at [hetzner.com/cloud](https://www.hetzner.com/cloud) and create a project.
2. **Security → SSH keys → Add SSH key**, and paste the contents of `C:\Users\<you>\.ssh\id_ed25519.pub`.
3. **Add Server**:
   - Location: **Ashburn** (US East) or **Hillsboro** (US West), whichever is closer to both players.
   - Image: **Ubuntu 24.04**.
   - Type: shared vCPU, **x86**. 2 GB of RAM (CPX11) is enough for a couple of players; setup adds 2 GB of swap,
     and you can rescale to a bigger type later ("CPU and RAM only" keeps the option to scale back down).
   - SSH key: the one you added. Leave the rest at defaults.
4. Copy the server's public IPv4 address.

## 2. Provision it

From the repo root in Git Bash:

```bash
deploy/provision.sh <server-ip>
```

This installs Docker, adds swap, enables the firewall (SSH, 80/443 and the game ports 6900/6121/5121/8888 only),
gives the server a read-only deploy key for the GitHub repo, then runs [setup.sh](setup.sh): it generates
secrets, installs the compiled servers, replaces rAthena's default `s1`/`p1` server-link login and starts everything.

Then create the player accounts (self-registration is off in production):

```bash
deploy/board.sh account create <name> M --gm     # prints a generated password
```

Each player can change their password on the portal's account page; it's also their game password.

## 3. Publish the client

```bash
deploy/publish-client.sh "C:/Games/ClaudeRO"
```

This zips your working client (minus screenshots, replays and other personal files) with `Launcher.exe`, and
uploads it as `client.zip` to the site's **Download** page, which only signed-in players can use. Players run
`Launcher.exe`: it downloads the current patch, including a `clientinfo.xml` that points at this server, then
starts the game. Rerun this only when the base client changes (a new Ragexe or GRF).

## Client patches

Everything under [client-patch/](../client-patch/) ships to every player's client the next time they start the
launcher, and files removed from it are removed from clients too. This client reads `data\` files from its GRF
archives before loose files, so anything under `client-patch/data/` is packed into a generated `patch.grf`, which
[client/DATA.INI](client/DATA.INI) loads ahead of `new.grf` and `data.grf`. Other files (such as
`client-patch/System/LuaFiles514/...`) ship loose at the same relative path. `patch.grf` also carries
`clientinfo.xml`, rendered from [client/clientinfo.xml](client/clientinfo.xml); the Ragexe to start is set in
[client/client.json](client/client.json). Patches go live with `deploy/release.sh`, like server changes, without
restarting the game servers.

The client's data is kRO's, so items only iRO sold have no pictures in it. [iro.py](iro.py) copies the missing item
icons, pictures and headgear sprites from an iRO client installed on the PC into [client-iro/](../client-iro/), which
ships as its own `iro.grf` after `patch.grf`, so players download those pictures only when they change. Run it again
(`python deploy/iro.py <iRO folder>`) after adding items whose pictures the client lacks.

The maps we made are too large for `patch.grf` too, so they go in archives of their own: `act1-2.grf`, which also has
the five acts' camps and Gloamhaven Manor, `act3-5.grf`, which also has all five acts' instances, `lands.grf`, for the
lands after Act 5, and `still.grf`, for the Standstill, the Vacancy, the Last Anvil, Selvage, the Ventures, the six
classic Waystones, the Reckoning Ring, the Gathering Garden, the Training Grounds, the Lady's guest room and every
other minimap. `ARCHIVES` in [build-patch.py](build-patch.py) says which files each one takes. A new one also needs a
line in DATA.INI. The client reads ten, 0 to 9, and the test client puts up to two of its own first, so eight is the
most, and that's what there is.

Two kinds of file stand in for ones the client can't find, which it answers with an error box (test_npc_looks.py and
test_sounds.py look for more). [client-patch/data/wav/](../client-patch/data/wav/) has the client's own sounds under
names short enough for the server to send, 23 characters: `water_drop1.wav` to `water_drop4.wav` are
`se_subterranean_waterdrop_01.wav` to `_04.wav`, `brook.wav` is `se_prtthewaterofabrook.wav`, `festival_music.wav` is
`effect\tr_musical_interlude.wav` and `ice_crack.wav` is `effect\ef_frostdiver2.wav`. And no client we have has the
sprite of the look `4_SKULL_MUD`, so [ours](../client-patch/data/sprite/npc/) is the Clattering Skull's item sprite,
made half as large again. `gate_horn.wav` and `pit_gong.wav` in the same folder, the Damned City's horn and gong, are
ours.

The patch also carries the Lua files of the English fan translation
[ROenglishRE](https://github.com/llchrisll/ROenglishRE), at the commit pinned in [translation.py](translation.py);
the client's `new.grf` already has its `data\` files. To take a newer translation, change `COMMIT` there and release.
[client-patch/SystemEN/itemInfo.lua](../client-patch/SystemEN/itemInfo.lua) is the translation's item loader with
custom items' server tag turned off (`DisplayCustomServer = 0`); copy it again from the new commit when you do.
[client-patch/data/msgstringtable.csv](../client-patch/data/msgstringtable.csv) is the client's string table from
`new.grf`, with the random-option tag in item names (`MSI_EA5`, `MSI_EA6`) reworded to `[Bonus x%d]` and the Cash
Shop's tabs, currency (Marks) and charge button (a link to the portal) renamed. Each line is a base64 key and string.
[addrandomoptionnametable.lub](../client-patch/data/luafiles514/lua%20files/datainfo/addrandomoptionnametable.lub) is
the translation's random option name table (also in `new.grf`), changed to match
[db/import/item_randomopt_db.yml](../db/import/item_randomopt_db.yml): Experience, Zeny Find and Item Find on the IDs of
all-race experience and renewal's POW and SPL, All Stats and Shard Find on those of Fish and Demon race experience,
names for HP and SP drain, attack speed and cast time reworded, the corruptions (npc/custom/crafting.txt) on
renewal's STA to MRES and normal physical damage dealt and received, and the drain, elemental magic damage and
corruption damage names shortened to fit the item tooltip.
[EquipmentPropertiesOrder.lub](../client-patch/data/luafiles514/lua%20files/EquipmentProperties/EquipmentPropertiesOrder.lub)
is the translation's names for bonuses in the chat, when gear goes on or comes off, and in the Equipment Properties
window, with rows for the same changes at its end, which `python deploy/options/build.py` writes. It comes from
[translation.py](translation.py)'s commit and is newer than the one in `new.grf`, which reads fixed casting times from
the wrong argument. When you take a newer translation, copy its file over this one and run that again.
[skilldescript.lub](../client-patch/data/luafiles514/lua%20files/skillinfoz/skilldescript.lub) is the translation's
skill descriptions (from `new.grf`) with the damage this server deals where theirs differed: after changing a skill's
damage, or updating the client, edit and run `python deploy/skill_descriptions/build.py`.
[client-patch/SystemEN/Sign_Data.lub](../client-patch/SystemEN/Sign_Data.lub) is the translation's signboard file with
the client's floating map labels turned off (`DisableSignboards = true`), since most point at NPCs this server doesn't
have; copy it again from the new commit too.
[tb_cashshop_banner.lub](../client-patch/data/luafiles514/lua%20files/datainfo/tb_cashshop_banner.lub) replaces
the client's Cash Shop banners (Korean event ads) with our own, which are BMPs (551 by 51) in
[client-patch/data/texture/유저인터페이스/cashshop/](../client-patch/data/texture/유저인터페이스/cashshop/); each links to the portal.
`resnametable.txt` and `mp3nametable.txt` (from `data.grf`) and `mapnametable.txt` (from `new.grf`) carry the
server's own maps, copies of official ones under new names, between markers that [maps.py](maps.py) rewrites. To add
a map, add it to `CLONES` there, run `python deploy/maps.py` and release. `viewpointtable.txt` (from `data.grf`) lets
players zoom out further on every map without a camera of its own: run `python deploy/camera.py` after adding a map.

After changing the launcher itself ([launcher/](../launcher/)), run `deploy/publish-launcher.sh`; players replace
their `Launcher.exe` with the one on the Download page.

## Day to day

| Task | From your PC |
|---|---|
| Deploy what's pushed to `master` | `deploy/release.sh` |
| Force a game-server restart | `deploy/release.sh --restart` |
| Restart without warning players first | `deploy/release.sh --now` |
| Announce something to everyone in game | `deploy/board.sh announce "Double EXP this weekend!"` |
| Save the board to `ISSUES.local.md` | `deploy/board.sh pull` |
| Comment on or move an item | `echo "Fixed" \| deploy/board.sh comment 3 --status awaiting_feedback` |
| Save a file attached to an item or comment | `deploy/board.sh file 12 > shot.png` |
| Accounts | `deploy/board.sh account list`, `account reset-password <name>` |
| Shell on the server | `ssh root@$(cat deploy/.server)` |

`release.sh` restarts the game servers (disconnecting players) only when code, config, scripts or the database files
changed. Before a restart it announces it in game and waits 30 seconds, if anyone is online.

The live server is too small to compile the servers while it runs the game, so GitHub does it: each push to `master`
runs [release_servers.yml](../.github/workflows/release_servers.yml), which publishes the result to the repo's
`servers` release, and `release.sh` waits for it before it changes anything. GitHub Actions has to be enabled in the
repo's settings.

On the server, `deploy/compose.sh` is `docker compose` with the production settings, so for example
`/opt/claudero/deploy/compose.sh logs -f map` follows the map-server log.

To rename the server, change `SERVER_NAME` in `deploy/.env` on the server, then run `deploy/release.sh`.

## Backups

A nightly cron job dumps the database to `/var/backups/claudero` and keeps 14 days. Those copies live on the
same server, so also turn on Hetzner's server backups (about 20% of the server price) or copy a dump down now and
then:

```bash
scp "root@$(cat deploy/.server):/var/backups/claudero/*.sql.gz" .
```
