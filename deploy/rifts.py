"""Writes npc/custom/rift_maps.txt: the Memory Rifts' maps (deploy/maps.py's RIFTS), which the rift in each camp
opens onto (npc/custom/rifts.txt). Each copy gets its original's official renewal spawns, with its rare monsters and
MVPs back as soon as the act maps' (quicken), and a warp back to its act's camp; a map in maps.py's CLASSIC keeps
pre-renewal's spawns and warps.
Players arrive where an official warp from a neighboring map lands, and the exit stands where the official warp back
to that map stands. A map with no such pair gets its exit a few cells from where players arrive.
Official warps from one spot on a map to another, like the Labyrinth Forest's, are copied too, but not the script NPCs
that move players around a map when stepped on, except where nothing else joins its halves (GATES). Warp Portal can't
save a copy (nomemo), and a player who logs out in one comes back next to the camp's instance guide, who opens the
rift (nosave), so neither gets around the weekly rotation.

It also lists each act's maps for the rift, in the order the weekly rotation works through them: shuffled, seeded by
the act, so a week's maps come from all over the act's levels. The third-class bands' rifts (BAND_RIFTS) come after the
acts', each with its exits in the camp that opens it.

And it writes what the rifts' search (#299) goes through: what lives on each map (finds), for the game and, in
portal/src/rifts.json, for the site.

Rerun it after changing RIFTS, official spawns or a monster that lives there, then rerun deploy/bestiary/build.py and
deploy/stars/build.py, from anywhere:
python deploy/rifts.py
"""
import importlib.util
import json
import random
import re
import sys
import zlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import BAND_RIFTS, CLASSIC, RIFTS, read_cache, read_table, rift_name, rift_title  # noqa: E402

_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

OUT = ROOT / 'npc/custom/rift_maps.txt'
FINDS = ROOT / 'portal/src/rifts.json'
SEARCH = ROOT / 'npc/custom/rift_search.txt'
# Where each act's exits land: beside the camp's instance guide (instances.txt), who opens its Memory Rift. Theirs stand
# on the same cell in every act's camp, and Torhild has Selvage's.
CAMP = {6: (60, 80)}
CAMP_CELL = (62, 66)
# Maps an official NPC sends players into, or a warp this script can't use: where they land, and the exit beside it
# with its reach.
NPC_DOORS = {'dic_dun02': ((101, 142), (102, 148, 1, 1)), 'dic_dun03': ((101, 142), (101, 148, 1, 1)),
             'gl_cas01_': ((200, 26), (200, 20, 1, 1)), 'ein_dun03': ((268, 279), (268, 283, 1, 1)),
             'gw_fild02': ((119, 384), (122, 391, 1, 1)),    # the official warp lands in a stream
             'sp_rudus4': ((370, 156), (380, 156, 2, 2)), 'nif_dun01': ((145, 85), (145, 82, 1, 1)),
             'amicitia1': ((242, 244), (248, 244, 2, 2)), 'amicitia2': ((146, 274), (146, 281, 2, 2)),
             'nif_dun02': ((149, 23), (162, 15, 1, 1)), 'for_dun02': ((33, 55), (25, 50, 1, 1)),
             'for_dun01': ((159, 35), (154, 41, 1, 1)), 'ma_dun01': ((150, 9), (147, 10, 1, 1)),
             'iz_dun05': ((141, 187), (142, 190, 1, 1)), 'sp_os': ((260, 357), (260, 363, 1, 1)),
             'gl_chyard_': ((148, 144), (148, 149, 1, 1)), 'gl_cas02_': ((104, 31), (104, 36, 1, 1)),
             'gld_dun01_2': ((119, 19), (119, 14, 1, 1)), 'gld_dun02_2': ((25, 160), (20, 160, 1, 1)),
             'gld_dun03_2': ((42, 35), (42, 30, 1, 1)), 'gld_dun04_2': ((110, 25), (110, 20, 1, 1)),
             'gld2_pay': ((119, 27), (119, 21, 1, 1)), 'gld2_prt': ((10, 27), (10, 22, 1, 1)),
             'gld2_gef': ((28, 199), (28, 205, 1, 1)), 'ba_pw01': ((91, 288), (91, 291, 1, 1)),
             'ba_pw02': ((10, 149), (7, 149, 1, 1)), 'verus01': ((243, 62), (247, 58, 1, 1)),
             'lhz_dun04': ((245, 56), (244, 61, 1, 1)), 'prt_prison': ((160, 290), (155, 290, 2, 2)),
             'un_bunker': ((98, 91), (98, 85, 1, 1)), 'c_tower2_': ((268, 26), (274, 26, 1, 1))}
# Maps in two halves that only an official NPC joins: the warps that do it here, as the cell, its reach and where it
# lands. Rudus' gate stands on closed ground, so they stand in front of it.
GATES = {'sp_rudus': [(197, 283, 1, 0, 197, 267), (197, 271, 1, 0, 197, 288)]}
WARP = re.compile(r'^([\w@-]+),(\d+),(\d+),\d+\twarp2?\t[^\t]+\t(\d+),(\d+),([\w@-]+),(\d+),(\d+)')
SPAWN_MAP = re.compile(r'^([\w@-]+)(,.*)$')
# A menu cuts off entries longer than this ("<name> (<level>), Crowded, MVP", F_RiftLine), so these long official names
# are shortened in it. A name can't contain a colon either, since select() splits its options on colons.
MENU_WIDTH = 46
SHORT = [("Thanatos Tower Upper Level - ", "Thanatos "), ("Thanatos Tower Lower Level - ", "Thanatos "),
         ("Thanatos Tower Upper Level", "Thanatos Upper"), ("Abandoned Place", "Ruins"),
         ("Mt.Mjolnir North Area", "Mjolnir N."), ("Mt.Mjolnir South Area", "Mjolnir S."),
         ("Glastheim Underground ", "Glastheim "), ("Sograt Desert - Dimensional Rift", "Sograt Rift"),
         ("Lighthalzen Field 2 (Grim Reaper's Valley)", "Grim Reaper's Valley"),
         ("Skellington, a Solitary Village in Niflheim", "Skellington"),
         ("Battle Field in the Underground Forest", "Underground Battlefield"),
         ("Rudus, Experiment Waste Disposal", "Rudus Disposal"),
         ("Scaraba Hole - Nightmare Mode", "Scaraba Nightmare"),
         ("Abyss Lakes Underground Cave", "Abyss Lakes Cave"), ("El Mes Gorge (Valley of Abyss)", "El Mes Gorge"),
         ("Outskirts of Kamidal Mountain", "Kamidal Outskirts"), ("Thanatos Room of Angel", "Thanatos Angels"),
         ("The Lowest Cave in Glastheim", "Lowest Cave in Glastheim"), ("Freya's Sacred Precinct", "Freya's Precinct"),
         ("Audumra Grass Land", "Audumra Grass"), ("The Peach Blossom Land", "Peach Blossom Land"),
         ("Somatology Laboratory", "Somatology Lab"), ("Cursed Abbey Dungeon", "Cursed Abbey"),
         ("Amatsu Underground Shrine", "Amatsu Shrine"), ("Corridor of the Abyss - ", "Abyss - "),
         ("Guild Dungeon F2", "Guild F2")]

MINUTE = 60000
NO_PLACE = re.compile(r'^([\w@-]+)(\t(?:boss_)?monster\t)')  # a spawn line that leaves out where, for the whole map
# A spawn line that gives its monster by AegisName.
MOB_NAME = re.compile(r'^([^\t]*\t(?:boss_)?monster\t[^\t]*\t)([A-Z]\w*)(,)')
RESPAWN = re.compile(r'^([^\t]*\t)(?:boss_)?monster(\t[^\t]*\t(\d+),\d+),(\d+)(?:,(\d+))?(.*)$')
PLANTS = range(1078, 1086)  # the plants and mushrooms that only stand there, which leave no gravestone


FEW = 3  # the most of one rare monster a map can have and still leave gravestones
SPARSE = 20  # a map with fewer monsters than this is never featured (featured.txt)


def quicken(line, mobs, few):
    """The spawn line with its wait cut to what the act maps' bosses take (#238): 30 to 40 minutes for an MVP, and 15 to
    20 for whatever else took over 15. A rare monster becomes a boss_monster, like the act maps' own, so that it leaves
    a gravestone, which can summon it (npc/custom/tombs.txt), but only when it's in `few`: the IDs of the monsters the
    map has no more than FEW of."""
    match = RESPAWN.match(line)
    if not match:
        return line
    head, tail, mob, delay, more, rest = match.groups()
    mvp = mobs.get(int(mob), {}).get('MvpExp', 0) > 0
    most, spread = (30, 10) if mvp else (15, 5)
    rare = mvp or int(delay) >= bestiary.RARE_DELAY and int(mob) in few and int(mob) not in PLANTS
    if int(delay) + int(more or 0) > (most + spread) * MINUTE:
        delay = min(int(delay), most * MINUTE)
        more = (most + spread) * MINUTE - delay
    return f"{head}{'boss_' if rare else ''}monster{tail},{delay}{f',{more}' if more else ''}{rest}"


# What a search can call a race or an element besides its name
ALSO = {'Demihuman': 'human', 'Dark': 'shadow'}
CARD = re.compile(r'^    AegisName: (\S+_Card)\n    Name: (.+)$', re.M)
OWN_NAME = 101    # a map's own name counts for more than anything that lives there, which has a percent


def plain(text):
    """The text as a search sees it (F_RiftWords in rift_search.txt, riftWords in portal/src/rifts.ts)."""
    return re.sub(r'[^a-z0-9 ]', '', text.lower())


def card_names():
    """{a card's AegisName: its name}"""
    return {aegis: name.strip('"\'') for path in (*sorted((ROOT / 'db/re').glob('item_db_*.yml')),
                                                 ROOT / 'db/import/item_db.yml')
            for aegis, name in CARD.findall(path.read_text(encoding='utf-8').replace('\r\n', '\n'))}


def finds(names, counts, mobs, cards):
    """What a search finds a map by, as (monster, share, words): its names, with 0 for the monster, and for each kind of
    monster its share of the map in percent and every word for it: its name, race, element and size, whether it's a boss
    or an MVP, and its card."""
    found = [(0, OWN_NAME, ' '.join(dict.fromkeys(plain(' '.join(names)).split())))]
    total = sum(counts.values())
    for mob_id, n in sorted(counts.items(), key=lambda c: (-c[1], c[0])):
        mob = mobs[mob_id]
        race, element = mob.get('Race', 'Formless'), mob.get('Element', 'Neutral')
        words = [mob['Name'], race, ALSO.get(race, ''), element, ALSO.get(element, ''), mob.get('Size', 'Small')]
        words += ['boss'] * (mob.get('Class') == 'Boss') + ['mvp'] * (mob.get('MvpExp', 0) > 0)
        words += [cards.get(drop['Item'], '') for drop in mob.get('Drops') or []]
        found.append((mob_id, round(100 * n / total), ' '.join(dict.fromkeys(plain(' '.join(words)).split()))))
    return found


def walkable(cells, xs, ys, x, y):
    return 0 <= x < xs and 0 <= y < ys and cells[x + y * xs] == 0


def near(cells, xs, ys, x, y, away):
    """The dry cell with dry ground around it closest to <away> cells from (x, y), and at least 2 from it when <away>
    isn't 0, so that a warp there doesn't catch players standing at (x, y)."""
    for d in sorted(range(2 if away else 0, max(xs, ys)), key=lambda d: abs(d - away)):
        for dx in range(-d, d + 1):
            for dy in range(-d, d + 1):
                if max(abs(dx), abs(dy)) == d and all(walkable(cells, xs, ys, x + dx + i, y + dy + j)
                                                      for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    return x + dx, y + dy
    raise SystemExit(f'no open ground near {x},{y}')


def main():
    mobs = bestiary.monsters()
    ids = {mob['AegisName']: mob_id for mob_id, mob in mobs.items()}
    cache = read_cache(ROOT / 'db/map_cache.dat') | read_cache(ROOT / 'db/re/map_cache.dat')
    # Renewal's official spawns and warps (#189), and pre-renewal's for the maps in CLASSIC.
    found = {}
    for version in ('re', 'pre-re'):
        spawns, warps = {}, []
        for path in bestiary.loaded_files(f'npc/{version}/scripts_main.conf', set()):
            if path.startswith('npc/custom/'):
                continue
            for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
                line = NO_PLACE.sub(r'\1,0,0\2', line)
                line = MOB_NAME.sub(lambda m: f'{m[1]}{ids[m[2]]}{m[3]}', line)
                if m := bestiary.SPAWN.match(line):
                    spawns.setdefault(m[1], []).append((line.split('//')[0].rstrip(), int(m[2]), int(m[3])))
                elif m := WARP.match(line):
                    warps.append((m[1], int(m[2]), int(m[3]), int(m[4]), int(m[5]), m[6], int(m[7]), int(m[8])))
        found[version] = spawns, warps
    empty = [source for sources in RIFTS.values() for source in sources
             if source not in found['re'][0] and source not in CLASSIC]
    if empty:
        raise SystemExit(f'Renewal has no spawns on these rift maps, so add them to CLASSIC: {empty}')

    rifts, lines, spawn_lines, living = [], [], 0, {}
    for act, sources in RIFTS.items():
        for i, source in enumerate(sources):
            name = rift_name(act, i)
            spawns, warps = found['pre-re' if source in CLASSIC else 're']
            xs, ys, packed = cache[source]
            cells = zlib.decompress(packed)
            if 0 not in cells:  # all of its ground is under shallow water (ba_maison)
                cells = cells.replace(b'\3', b'\0')
            # An official warp onto the map, and the one beside where it lands that leads back.
            arrive, leave = NPC_DOORS.get(source, (None, None))
            for other, *_, to, tx, ty in warps:
                if to != source or other == source or not walkable(cells, xs, ys, tx, ty):
                    continue
                back = [(x, y, sx, sy) for at, x, y, sx, sy, dest, *_ in warps if at == source and dest == other
                        and max(abs(x - tx), abs(y - ty)) <= 15 and (abs(x - tx) > sx or abs(y - ty) > sy)]
                if back:
                    arrive, leave = (tx, ty), back[0]
                    break
                arrive = arrive or (tx, ty)
            if arrive is None:
                arrive = near(cells, xs, ys, xs // 2, ys // 2, 0)
            if leave is None:
                leave = (*near(cells, xs, ys, *arrive, 4), 1, 1)
            here = spawns[source]
            spawn_lines += len(here)
            level = round(sum(mobs[mob].get('Level', 1) * n for _, mob, n in here if mob in mobs)
                          / sum(n for _, mob, n in here if mob in mobs))
            boss = any(mob in mobs and mobs[mob].get('MvpExp', 0) > 0 for _, mob, _ in here)
            rifts.append((act, name, source, arrive, level, boss))
            lines += ['', f'// {name}: {source}']
            home = BAND_RIFTS[act][0] if act in BAND_RIFTS else act
            camp_x, camp_y = CAMP.get(home, CAMP_CELL)
            lines.append(f'{name}\tmapflag\tnomemo')
            lines.append(f'{name}\tmapflag\tloadevent')    # shows the map's stars (npc/custom/stars.txt)
            lines.append(f'{name}\tmapflag\tnosave\ta{home}_camp,{camp_x},{camp_y}')
            lines.append(f'{name},{leave[0]},{leave[1]},0\twarp\t{name}_camp\t{leave[2]},{leave[3]},'
                         f'a{home}_camp,{camp_x},{camp_y}')
            inside = [(x, y, sx, sy, dx, dy) for at, x, y, sx, sy, to, dx, dy in warps if at == to == source]
            lines += [f'{name},{x},{y},0\twarp\t{name}_w{n}\t{sx},{sy},{name},{dx},{dy}'
                      for n, (x, y, sx, sy, dx, dy) in enumerate(inside + GATES.get(source, []))]
            counts = Counter()
            for _, mob, n in here:
                counts[mob] += n
            living[name] = {mob: n for mob, n in counts.items() if mob in mobs}
            few = {mob for mob, n in counts.items() if n <= FEW}
            lines += [SPAWN_MAP.sub(lambda m: name + m[2], quicken(line, mobs, few)) for line, _, _ in here]

    # The arrays, one entry per map: each act's maps in rotation order, from $@RiftStart[<act>] on.
    # Each map's name in its rift's menu: the client's name, shortened, and the original's own name when two maps in
    # the act would otherwise look the same.
    shown = read_table('mapnametable.txt')
    names = {}
    for act, _, source, *_ in rifts:
        names[source] = rift_title(source, shown)
        for long, short in SHORT:
            names[source] = names[source].replace(long, short)
    shared = [source for act, _, source, *_ in rifts
              if sum(names[other] == names[source] for a, _, other, *_ in rifts if a == act) > 1]
    for source in shared:
        names[source] += f' ({source})'
    too_long = []
    for act, _, source, _, level, boss in rifts:
        entry = f'{names[source]} ({level}), Crowded' + (', MVP' if boss else '')
        if len(entry) > MENU_WIDTH or ':' in entry:
            too_long.append(entry)
    if too_long:
        raise SystemExit('Too long or containing a colon, so change them in SHORT:\n' + '\n'.join(too_long))
    order, start = [], {}
    for act in RIFTS:
        mine = [r for r in rifts if r[0] == act]
        random.Random(act).shuffle(mine)
        start[act] = len(order)
        order += mine
    head = ['//===== Memory Rift maps =====================================',
            '//= Written by deploy/rifts.py: the maps the Memory Rifts (rifts.txt) open onto, with their official',
            "//= spawns, rare ones sooner, and their exits. Don't edit it; rerun the script after changing RIFTS in",
            '//= deploy/maps.py.',
            '//============================================================', '',
            '-\tscript\tRift Maps\t-1,{', '\tend;', '', 'OnInit:',
            '\t// Each act\'s maps start at $@RiftStart[<act>], in the order the weekly rotation works through them, and',
            '\t// a third-class band\'s after the acts\'. $@RiftPool$: whose rift it is.',
            '\t// $@RiftNames$: its name in the menu. $@RiftLevel: its monsters\' average level. $@RiftBoss: 1 if an',
            '\t// MVP spawns there. $@RiftSparse: 1 if it has too few monsters to be featured (featured.txt).',
            '\t// $@RiftFind$: what the search finds it by, "|<monster>:<percent of the map> <words>" for each kind of',
            '\t// monster, and first the map\'s own names, with 0 for the monster (rift_search.txt).',
            '\tsetarray $@RiftPool$[1], %s;' % ', '.join(f'"{BAND_RIFTS[a][1] if a in BAND_RIFTS else f"Act {a}"}"'
                                                         for a in RIFTS),
            '\tsetarray $@RiftStart[1], %s;' % ', '.join(str(start[a]) for a in RIFTS),
            '\tsetarray $@RiftCount[1], %s;' % ', '.join(str(len(RIFTS[a])) for a in RIFTS)]
    cards, searched = card_names(), {}
    for i, (act, name, source, (x, y), level, boss) in enumerate(order):
        title = names[source].replace('"', '\\"')
        searched[name] = finds([names[source], rift_title(source, shown), source], living[name], mobs, cards)
        head.append('\t$@RiftMaps$[%d] = "%s"; $@RiftNames$[%d] = "%s"; $@RiftX[%d] = %d; $@RiftY[%d] = %d; '
                    '$@RiftLevel[%d] = %d;%s%s' % (i, name, i, title, i, x, i, y, i, level,
                                                  ' $@RiftBoss[%d] = 1;' % i if boss else '',
                                                  ' $@RiftSparse[%d] = 1;' % i
                                                  if sum(living[name].values()) < SPARSE else ''))
        entries = '|'.join(f'{mob}:{share} {words}' for mob, share, words in searched[name])
        head.append(f'\t$@RiftFind$[{i}] = "{entries}";')
    head += ['\tend;', '}']
    OUT.write_text('\n'.join(head + lines) + '\n', encoding='utf-8', newline='\n')
    most = int(re.search(r'\$@RiftFavorites = (\d+);', SEARCH.read_text(encoding='utf-8'))[1])
    FINDS.write_text('{"favorites": %d, "maps": {\n' % most + ',\n'.join(
        f' {json.dumps(name)}: {json.dumps({"name": names[source], "rift": act, "level": level, "finds": searched[name]})}'
        for act, name, source, _, level, _ in order) + '\n}}\n', encoding='utf-8', newline='\n')
    print('%d maps, %d spawn lines' % (len(rifts), spawn_lines))


if __name__ == '__main__':
    main()
