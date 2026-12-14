"""Writes npc/custom/bestiary_spawns.txt, the bestiary's list of monsters (npc/custom/bestiary.txt): every monster that
spawns in the NPC files the map server loads, plus our own (db/import/mob_db.yml), that gives experience, ordered by
level, with the maps each spawns on and whether it's a boss or a rare spawn (one that only spawns on a respawn
delay of RARE_DELAY or more, or is listed in RARE_ANYWAY). A script can't list spawns itself, since monsters on maps
nobody is on aren't spawned (dynamic_mobs).

Rerun it after adding spawns or monsters, from anywhere:
python deploy/bestiary/build.py
"""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'npc/custom/bestiary_spawns.txt'
# A spawn line's map, monster, amount and respawn delay, if it has one.
SPAWN = re.compile(r'^([\w@-]+),\d+,\d+(?:,\d+,\d+)?\t(?:boss_|miniboss_)?monster\t[^\t]*\t(\d+),(\d+)(?:,(\d+))?')
# A monster whose every spawn waits at least this long (in milliseconds) to respawn is a rare spawn.
RARE_DELAY = 600000
# Rare spawns that come back sooner: the Christmas event's Wicked Snowman and Patchwork Bear (christmas.txt).
RARE_ANYWAY = {31166, 31167}
# Copies the bestiary leaves out: the Spirit of the Abbey's first life in an Empowered run (ventures.txt, F_AbbRise),
# which gives no kill events, so it could never be discovered.
UNLISTED = {31486}


def loaded_files(conf, seen):
    """The NPC files a scripts .conf loads, following its imports."""
    for line in (ROOT / conf).read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'\s*(npc|import):\s*(\S+)', line)
        if not m or m[2] in seen:
            continue
        seen.add(m[2])
        if m[1] == 'import':
            yield from loaded_files(m[2], seen)
        elif (ROOT / m[2]).exists():
            yield m[2]


def monsters():
    mobs = {}
    for db in ('db/pre-re/mob_db.yml', 'db/import/mob_db.yml'):
        for mob in yaml.safe_load((ROOT / db).read_text(encoding='utf-8'))['Body']:
            mobs.setdefault(mob['Id'], {}).update(mob)   # an import entry may change only a few fields
    return mobs


def is_rare(spawn):
    """Whether a SPAWN match waits RARE_DELAY or more to respawn, or is one of RARE_ANYWAY."""
    return int(spawn[4] or 0) >= RARE_DELAY or int(spawn[2]) in RARE_ANYWAY


def is_boss(mob):
    return mob.get('Class') in ('Boss', 'Guardian') or mob.get('MvpExp', 0) > 0


def main():
    mobs = monsters()
    ours = {mob['Id'] for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
            if 'AegisName' in mob}   # new monsters, not changes to official ones
    maps, rare = {}, {}
    for path in loaded_files('npc/pre-re/scripts_main.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = SPAWN.match(line)
            if m and int(m[2]) in mobs:
                maps.setdefault(int(m[2]), []).append(m[1])
                rare.setdefault(int(m[2]), set()).add(is_rare(m))
    listed = [i for i in (set(maps) | ours) - UNLISTED if mobs[i].get('BaseExp', 0) > 0]
    listed.sort(key=lambda i: (mobs[i].get('Level', 1), i))
    lines = ['//===== Bestiary spawns ======================================',
             '//= Written by deploy/bestiary/build.py: the monsters the bestiary (bestiary.txt) lists, by level, with the',
             "//= maps each spawns on, the bosses and the rare spawns. Don't edit it; rerun the script after adding",
             '//= spawns or monsters.',
             '//============================================================', '',
             '-\tscript\tBestiary Spawns\t-1,{', '\tend;', '', 'OnInit:']
    ids = [str(i) for i in listed]
    rows = [', '.join(ids[i:i + 14]) for i in range(0, len(ids), 14)]
    lines.append('\tsetarray $@BestMobs, ' + ',\n\t\t'.join(rows) + ';')
    for i in listed:
        on = list(dict.fromkeys(maps.get(i, [])))
        if on:
            # Spaces around every name, so a script can look for " <map> ".
            lines.append('\t$@BestMaps$[%d] = " %s ";' % (i, ' '.join(on)))
        if is_boss(mobs[i]):
            lines.append('\t$@BestBoss[%d] = 1;' % i)
        elif rare.get(i) == {True}:
            lines.append('\t$@BestRare[%d] = 1;' % i)
    lines += ['\tend;', '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('%d monsters written' % len(listed))


if __name__ == '__main__':
    main()
