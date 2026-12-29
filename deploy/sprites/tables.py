"""Writes the client's monster tables with the server's own monster sprites added, so the client draws them:
client-patch/data/luafiles514/lua files/datainfo/npcidentity.lub (each sprite's name and ID) and jobname.lub (the
sprite file each ID draws).

python deploy/sprites/tables.py [client folder, default c:/Games/ClaudeRO]

Each deploy/sprites/<monster>.json with an "id" adds JT_<sprite> = <id>, drawn from data/sprite/몬스터/<sprite>.spr,
which deploy/sprites/build.py writes. The client draws arrows and other projectiles only for certain official
monsters, so a monster that shoots also has "shoots_as": the name of one that never appears in the game. That one gets
our sprite here, and db/import/mob_avail.yml shows our monster as it. The client's own entries are copied from its
archives, never from client-patch, so running this again replaces the added entries instead of keeping old ones. The
files are Lua source, which the client reads as it reads its compiled tables.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
sys.path.insert(0, str(ROOT / 'deploy/database'))
from client import JOB_NAMES, NPC_IDENTITY, Client, table_entries  # noqa: E402

OUT = ROOT / 'client-patch'


def lua_string(value):
    return b'"' + value.replace(b'\\', b'\\\\').replace(b'"', b'\\"') + b'"'


def npc_identity(entries):
    """npcidentity.lub's source: jobtbl, {name: ID}, from its (name, ID) entries."""
    lines = [b'\t%s = %d,' % (key, value) for key, value in entries]
    return b'jobtbl = {\n' + b'\n'.join(lines) + b'\n}\n'


def job_names(entries):
    """jobname.lub's source: JobNameTable, {jobtbl.name: sprite}, from its (name, sprite) entries."""
    lines = [b'\t[jobtbl.%s] = %s,' % (key, lua_string(value)) for key, value in entries]
    return b'JobNameTable = {\n' + b'\n'.join(lines) + b'\n}\n'


def archived(client, name):
    """A file as the client's own archives have it, ignoring client-patch and the patch.grf a launcher-patched client
    loads first, which carry this script's earlier output."""
    return next(data for archive_name, archive in zip(client.names, client.archives, strict=True)
                if archive_name.lower() != 'patch.grf' and (data := archive.read(name)) is not None)


def taken(added, official):
    """The added sprites, each (name, ID, sprite), whose name or ID the client's own (name, ID) entries already have."""
    return [sprite.decode() for key, mob_id, sprite in added
            if any(key == other_key or mob_id == other_id for other_key, other_id in official)]


def reskinned(names, shooters):
    """The client's own (name, sprite) entries, with our sprite for each official monster that one of ours shoots as."""
    keys = {key for key, _sprite in names}
    if missing := sorted(shooters.keys() - keys):
        sys.exit(f"The client has no {', '.join(key.decode() for key in missing)} to shoot as.")
    return [(key, shooters.get(key, sprite)) for key, sprite in names]


def main(folder='c:/Games/ClaudeRO'):
    client = Client(folder)
    monsters = [json.loads(path.read_text(encoding='utf-8')) for path in sorted(Path(__file__).parent.glob('*.json'))]
    added = [(b'JT_' + monster['sprite'].encode(), monster['id'], monster['sprite'].encode())
             for monster in monsters if 'id' in monster]
    official = table_entries(archived(client, NPC_IDENTITY))
    if clashes := taken(added, official):
        # The client would draw the official monster with the new sprite, or the new one with the official sprite.
        sys.exit(f"The client already has the name or ID of {', '.join(clashes)}; give it another.")
    identity = official + [(key, mob_id) for key, mob_id, _sprite in added]
    shooters = {b'JT_' + monster['shoots_as'].encode(): monster['sprite'].encode()
                for monster in monsters if 'shoots_as' in monster}
    names = reskinned(table_entries(archived(client, JOB_NAMES)), shooters)
    names += [(key, sprite) for key, _mob_id, sprite in added]
    for name, source in ((NPC_IDENTITY, npc_identity(identity)), (JOB_NAMES, job_names(names))):
        path = OUT / name.replace('\\', '/')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(source)
    print(f"Added {', '.join(sprite.decode() for _key, _id, sprite in added)}")


if __name__ == '__main__':
    main(*sys.argv[1:])
