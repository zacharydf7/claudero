"""Writes npc/custom/labyrinth_maps.txt: the Labyrinth's floors (deploy/maps.py's LABYRINTH), for
npc/custom/labyrinth.txt. For each floor it takes the act area's monsters and boss (on the last floor, the Labyrinth's
own boss instead), and spreads the floor's places over the ground players can walk to from its entrance: the start,
four rooms and the boss's room, each with spots for the three doors and the room's feature (an altar, a spring, a cache
or the chest). It writes:
- F_LabFloor <floor>, which sets the floor's run variables (its map, monsters, boss and places)
- each floor's NPCs: its guide at the start, its three doors and its feature, named <name>#<300 + floor>, the doors
  with a last digit of their own
- db/import/instance_db.yml's Labyrinth entry, between its markers

Rerun it after changing LABYRINTH or the areas' spawns, from anywhere:
python deploy/labyrinth.py
"""
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import LABYRINTH, read_cache  # noqa: E402
from waystones import (area_monsters, bestiary, entrance, open_ground, spawn_lines, spread,  # noqa: E402
                       steps_from, write_block)

OUT = ROOT / 'npc/custom/labyrinth_maps.txt'
INSTANCE_DB = ROOT / 'db/import/instance_db.yml'
INSTANCE_ID = 132
INSTANCE_BEGIN = '  # --- The Labyrinth, written by deploy/labyrinth.py ---'
INSTANCE_END = '  # --- End of the Labyrinth ---'
ROOMS = 6  # the start, four rooms and the boss's room
# The last floor's boss is the Labyrinth's own, the Memory Eater (db/import/mob_db.yml), so its uniques drop only here.
LAST_BOSS = 31440
# A floor's boss whose own map gives it more HP than a floor's fight should last: its HP here, and the percent of its EXP
# that so much less of a fight pays.
SHORTER = {31241: (46000, 17), 31270: (20000, 17)}
# Where a room's doors and feature go, as offsets from its middle: the nearest open cell to each is taken.
DOOR_AT = [(-4, 4), (0, 5), (4, 4)]
FEATURE_AT = (0, -3)


def nearest(cells, xs, ys, reach, target, taken):
    """The open cell reachable from the start that is nearest <target> and not in <taken>."""
    return min((c for c in reach if c not in taken and open_ground(cells, xs, ys, *c)),
               key=lambda c: (c[0] - target[0]) ** 2 + (c[1] - target[1]) ** 2)


def main():
    mobs = bestiary.monsters()
    cache = read_cache(ROOT / 'db/map_cache.dat') | read_cache(ROOT / 'db/re/map_cache.dat')
    found = {}
    for m in spawn_lines(mobs, 'act*.txt'):
        found.setdefault(m[1], []).append((int(m[2]), int(m[3])))
    setup, places = [], []
    for floor, (name, source, title, area) in enumerate(LABYRINTH, 1):
        pool, boss = area_monsters(mobs, found[area], True)
        if floor == len(LABYRINTH):
            boss = LAST_BOSS
        assert len(pool) >= 3, f'{name}: fewer than three regular monsters on {area}'

        xs, ys, packed = cache[source]
        cells = zlib.decompress(packed)
        start = entrance(cells, xs, ys)
        reach = steps_from(cells, xs, ys, start)
        for r in (5, 4, 3):
            spots = [c for c in reach if open_ground(cells, xs, ys, *c, r)]
            if len(spots) >= 50:
                break
        boss_at = max(spots, key=lambda c: reach[c])
        rooms = [start, *spread(spots, [start, boss_at], ROOMS - 2), boss_at]
        taken = set(rooms)
        doors, features = [], []
        for x, y in rooms:
            for dx, dy in DOOR_AT:
                doors.append(nearest(cells, xs, ys, reach, (x + dx, y + dy), taken))
                taken.add(doors[-1])
            features.append(nearest(cells, xs, ys, reach, (x + FEATURE_AT[0], y + FEATURE_AT[1]), taken))
            taken.add(features[-1])
        guide = nearest(cells, xs, ys, reach, (start[0] + 3, start[1]), taken)

        tag = 300 + floor
        setup += [f'\tcase {floor}:\t// {title} ({area})',
                  f'\t\t\'Map$ = "{name}";',
                  f'\t\tsetarray \'Mobs, {", ".join(map(str, pool))};',
                  f'\t\t\'BossId = {boss};\t// {mobs[boss]["Name"]}',
                  '\t\t\'BossHp = {};\n\t\t\'BossPays = {};'.format(*SHORTER.get(boss, (0, 0))),
                  f'\t\tsetarray \'RoomX, {", ".join(str(x) for x, _ in rooms)};',
                  f'\t\tsetarray \'RoomY, {", ".join(str(y) for _, y in rooms)};',
                  f'\t\tsetarray \'DoorX, {", ".join(str(x) for x, _ in doors)};',
                  f'\t\tsetarray \'DoorY, {", ".join(str(y) for _, y in doors)};',
                  f'\t\tsetarray \'FeatX, {", ".join(str(x) for x, _ in features)};',
                  f'\t\tsetarray \'FeatY, {", ".join(str(y) for _, y in features)};',
                  '\t\tbreak;']
        places += ['', f'// {title} ({source})',
                   f'{name},{guide[0]},{guide[1]},4\tduplicate(LabGuide)\tThread Keeper#{tag}\t4_M_SAGE_A']
        places += [f'{name},{x},{y},4\tduplicate(LabDoor)\tDoor#{tag}{k}\t4_ENERGY_WHITE'
                   for k, (x, y) in enumerate(doors[:3])]
        places.append(f'{name},{features[0][0]},{features[0][1]},4\tduplicate(LabFeature)\tAltar#{tag}\t'
                      '4_ENERGY_BLUE')
        if floor == 1:
            first = start
    OUT.write_text('\n'.join([
        '//===== The Labyrinth\'s floors ================================',
        '//= Written by deploy/labyrinth.py: the Labyrinth\'s floors (npc/custom/labyrinth.txt), with their monsters,',
        '//= bosses and places. Don\'t edit it; rerun the script.',
        '//============================================================',
        '',
        '// F_LabFloor <floor>: the floor\'s run variables. Its places are indexed 0 for the start, 1 to 4 for the',
        '// rooms and 5 for the boss\'s room, and its doors three to a place.',
        'function\tscript\tF_LabFloor\t{',
        '\tdeletearray \'Mobs;\t// floors have different numbers of monsters',
        '\tswitch (getarg(0)) {',
        *setup,
        '\t}',
        '\treturn;',
        '}',
        *places,
        '',
        *(f'{name}\tmapflag\t{flag}' for name, *_ in LABYRINTH for flag in ('noteleport', 'noreturn', 'nomemo',
                                                                          'nosave\tSavePoint', 'nobranch')),
        '']), encoding='utf-8', newline='\n')

    write_block(INSTANCE_DB, INSTANCE_BEGIN, INSTANCE_END, [
        f'  - Id: {INSTANCE_ID}',
        '    Name: The Labyrinth',
        '    TimeLimit: 0',
        '    IdleTimeOut: 300',
        '    Enter:',
        f'      Map: {LABYRINTH[0][0]}',
        f'      X: {first[0]}',
        f'      Y: {first[1]}',
        '    AdditionalMaps:',
        *(f'      {name}: true' for name, *_ in LABYRINTH[1:])])
    print(f'{len(LABYRINTH)} Labyrinth floors')


if __name__ == '__main__':
    main()
