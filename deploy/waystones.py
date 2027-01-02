"""Writes npc/custom/waystone_maps.txt: the Star Atlas's Waystone maps (deploy/maps.py's WAYSTONES, LIMBO and BOARD,
OBLIVION and BLANK, and RAGNAROK and FIELD), for the run framework in npc/custom/instances.txt. For each map it picks
the entrance and spreads the objectives over the ground players can walk to from it, and it takes the monsters: an Act
4, 5 or 6 area's own spawns, or a classic floor's official ones. BOARD, BLANK and FIELD are where the last three bands'
guardians are faced, and nothing else is there. It writes:
- F_WayMap <map>, which sets the map's run variables (its map, monsters, waves, boss and Hell boss, Frost Wells
  and roaming box), and $@WayMap$ and $@WayName$, the maps and their names, in the Atlas's order
- $@WayBoss and $@WayHellBoss, each map's boss and Hell boss, for the Atlas tree's Two Thrones (atlas.txt)
- $@WayMapOpt, each map's option, $@WayLimbo, $@WayOblivion and $@WayRagnarok, the first of those bands' maps, and
  $@WayBoard, $@WayBlank and $@WayPitch, their guardians'
- each map's duplicates of DeepGuide, DeepWard, DeepRelic, DeepBrazier and DeepChest, and of the Atlas tree's
  AtlasChest and AtlasVein, which it moves into place, named <name>#<100 + map> so the framework's number after # still
  ends in the relic's or brazier's digit
- db/import/instance_db.yml's Waystone entries, between their markers
- the client's text for the first twelve maps' options (127 to 138, in addrandomoptionnametable.lub), "Map: <name>"; the
  later bands' have options of their own, written by deploy/skill_affixes/build.py
- $@WayCatOpt, the catalysts' options in the catalyst items' order (60186 to 60205), and $@WayCatMob1 to
  $@WayCatMob20, the monsters each catalyst brings into a run: the strongest that spawn regularly in the world and
  the acts, of its race or element, that drop a card and aren't bosses; and the catalyst options' client text,
  "Catalyst: <race> race" or "Catalyst: <element> element"

Rerun it after changing WAYSTONES (deploy/maps.py first), the areas' maps or their spawns, from anywhere:
python deploy/waystones.py
"""
import importlib.util
import re
import sys
import zlib
from collections import deque
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import BLANK, BOARD, FIELD, LIMBO, OBLIVION, RAGNAROK, WAYSTONES, read_cache  # noqa: E402

_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)

OUT = ROOT / 'npc/custom/waystone_maps.txt'
INSTANCE_DB = ROOT / 'db/import/instance_db.yml'
FIRST_INSTANCE, FIRST_LIMBO, FIRST_OBLIVION, FIRST_RAGNAROK = 110, 147, 156, 162
# Objectives stay within this many steps of the entrance, so a run's walking stays short on big fields.
REACH = 70
# The ground is open for this many cells around the boss, so it doesn't stand in a doorway or on a bridge.
BOSS_ROOM = 5
# Where the boss stands on the six classic maps, which were drawn around it: before the mausoleum, the fox's shrine, on
# the clock's face, in the king's court, on the stern and before the great mirror. On the others it stands as far from
# the entrance as REACH allows.
THRONES = {'ws_church': (96, 91), 'ws_payon': (94, 150), 'ws_clock': (128, 72), 'ws_pyramid': (84, 82),
           'ws_ship': (64, 88), 'ws_geffen': (94, 149)}
# How far the four Frost Wells are from the boss's cell, in cells and in steps to walk: Pyrehowl is put out within 3
# cells of one (F_WayHeat), so none may be near where it stands.
WELL_NEAR, WELL_FAR = 7, 13
# A monster with at least this many on the map, in lines of two or more, is a regular one; fewer is a rare.
REGULAR = 5
OPTION_DB = ROOT / 'db/import/item_randomopt_db.yml'
NAME_TABLE = ROOT / 'client-patch/data/luafiles514/lua files/datainfo/addrandomoptionnametable.lub'
# The client entries the map options reuse (IDs 127 to 138), in the maps' order
MAP_OPTIONS = ['RACE_IGNORE_DEF_PERCENT_' + race for race in
               ('NOTHING', 'UNDEAD', 'ANIMAL', 'PLANT', 'INSECT', 'FISHS', 'DEVIL', 'HUMAN', 'ANGEL', 'DRAGON')]
MAP_OPTIONS += ['RACE_IGNORE_MDEF_PERCENT_NOTHING', 'RACE_IGNORE_MDEF_PERCENT_UNDEAD']
# The options of the maps that have their own, those of the Limbo band and the ones after it
OWN_OPTIONS = {name: 'VAR_WAYMAP_' + name.removeprefix('ws_').upper() for name, *_ in [*LIMBO, *OBLIVION, *RAGNAROK]}
# The catalysts, in their items' order: the client entry each one's option reuses (its ID in
# db/import/item_randomopt_db.yml), the mob_db field and value it picks monsters by, and its name in the client's text.
CATALYSTS = [(option, 'Race', race, shown) for option, race, shown in (
    ('CLASS_DAMAGE_NORMAL_TARGET', 'Formless', 'Formless'), ('CLASS_MDAMAGE_NORMAL', 'Undead', 'Undead'),
    ('CLASS_IGNORE_DEF_PERCENT_NORMAL', 'Brute', 'Brute'), ('CLASS_IGNORE_DEF_PERCENT_BOSS', 'Plant', 'Plant'),
    ('CLASS_IGNORE_MDEF_PERCENT_NORMAL', 'Insect', 'Insect'), ('CLASS_IGNORE_MDEF_PERCENT_BOSS', 'Fish', 'Fish'),
    ('WEAPON_ATTR_NOTHING', 'Demon', 'Demon'), ('ADDEXPPERCENT_KILLRACE_HUMAN', 'Demihuman', 'Demi-Human'),
    ('ADDEXPPERCENT_KILLRACE_ANGEL', 'Angel', 'Angel'), ('ADDEXPPERCENT_KILLRACE_DRAGON', 'Dragon', 'Dragon'))]
CATALYSTS += [('BODY_ATTR_' + option, 'Element', element, shown) for option, element, shown in (
    ('NOTHING', 'Neutral', 'Neutral'), ('WATER', 'Water', 'Water'), ('GROUND', 'Earth', 'Earth'),
    ('FIRE', 'Fire', 'Fire'), ('WIND', 'Wind', 'Wind'), ('POISON', 'Poison', 'Poison'), ('SAINT', 'Holy', 'Holy'),
    ('DARKNESS', 'Dark', 'Shadow'), ('TELEKINESIS', 'Ghost', 'Ghost'), ('UNDEAD', 'Undead', 'Undead'))]
# The most monsters a catalyst can bring, and the fewest it may have
CATALYST_POOL = 10
# The highest level a catalyst brings. A run raises monsters to its level but never lowers them, so without this the
# third-class areas' monsters would turn up in Tier 1.
CATALYST_LEVEL = 139
CATALYST_LEAST = 4
# Where the ward's packs come from: the middles of the 5x5 cells on its four sides (S_Pack in npc/custom/instances.txt)
WARD_SIDES = ((0, 4), (4, 0), (0, -4), (-4, 0))
# The fewest of each side's 25 cells that must be within WARD_WALK steps of the ward. A pack sent into a wall never
# comes, and the run waits for it forever (#303).
WARD_ROOM = 17
WARD_WALK = 12
# The Hell band's boss for each map whose own boss isn't an MVP (ENDGAME.md, section 7): an official MVP of about the
# level and HP of the maps' own MVPs (68 to 98, up to about 1.3 million), which F_WayScale raises alike.
HELL_BOSSES = {'ws_heath': 1373, 'ws_abbey': 1039, 'ws_damned': 1630, 'ws_cloud': 1059, 'ws_rime': 1252,
               'ws_temple': 1251, 'ws_clock': 1046}
# The maps whose boss area_monsters can't tell from the spawns. Gallows Heath's script brings the Headless Rider. On top
# of the anvil there's The End, and it's what the hilltop is about.
OWN_BOSS = {'ws_heath': 31030, 'ws_anvil': 31996}
# The maps where a band's guardian is faced (npc/custom/waystones.txt, F_WayBoard, F_WayBlank and F_WayPitch): the
# guardian, where it starts, the cells its fight goes by, and the area whose monsters it calls
ARENAS = {BOARD[0]: (31911, (63, 65), (36, 38, 83, 85), 'a6_tarry'),
          BLANK[0]: (31975, (50, 50), (32, 32, 67, 67), 'a6_folio'),
          FIELD[0]: (30978, (66, 56), (36, 32, 95, 79), 'a6_small')}
INSTANCE_BEGIN = '  # --- Waystone maps, written by deploy/waystones.py ---'
INSTANCE_END = '  # --- End of Waystone maps ---'


def walkable(cells, xs, ys, x, y):
    return 0 <= x < xs and 0 <= y < ys and cells[x + y * xs] == 0


def open_ground(cells, xs, ys, x, y, r=1):
    """Whether every cell within <r> of the cell can be walked on: with the default, the cell and the eight around
    it, so an NPC or a pack fits there."""
    return all(walkable(cells, xs, ys, x + i, y + j) for i in range(-r, r + 1) for j in range(-r, r + 1))


def ward_room(cells, xs, ys, ward):
    """How many of the 25 cells a pack comes on are a short walk from the ward, on its tightest side."""
    x, y = ward
    close = steps_from(cells, xs, ys, ward, WARD_WALK, corners=False)
    return min(sum((x + i + a, y + j + b) in close for a in range(-2, 3) for b in range(-2, 3))
               for i, j in WARD_SIDES)


def area_monsters(mobs, here, everything):
    """An area's pack monsters and its boss, from its spawns <here> ((monster, count) pairs). The pack monsters are
    its regular ones (not bosses, spawned in groups, at least REGULAR in all, no plants), most common first and at most
    six. Those that run from everybody (Bolts: Away) are left out: they'd never get to a ward. With <everything> (the
    Limbo band, those after it and the Labyrinth), plants and those that spawn one by one count too. The boss is an MVP,
    else the area's own boss (a monster that spawns alone), else the strongest monster there."""
    regular, total = {}, {}
    for mob, count in here:
        total[mob] = total.get(mob, 0) + count
        if not strength(mobs[mob])[0] and mobs[mob].get('Bolts') != 'Away' and (
                everything or count > 1 and mobs[mob].get('Race') != 'Plant'):
            regular[mob] = regular.get(mob, 0) + count
    pool = sorted((m for m in regular if regular[m] >= REGULAR), key=lambda m: -regular[m])[:6]
    boss = max(total, key=lambda m: (strength(mobs[m])[0], total[m] == 1, *strength(mobs[m])[1:]))
    return pool, boss


def write_block(path, begin, end, lines):
    """Puts <lines> between the marker lines <begin> and <end> in the file, in place of what was there, or adds them
    all at its end the first time."""
    text = path.read_text(encoding='utf-8')
    block = '\n'.join([begin, *lines, end])
    if begin in text:
        text = re.sub(re.escape(begin) + r'.*?' + re.escape(end), lambda _: block, text, flags=re.S)
    else:
        text = text.rstrip('\n') + '\n' + block + '\n'
    path.write_text(text, encoding='utf-8', newline='\n')


def steps_from(cells, xs, ys, start, most=float('inf'), corners=True):
    """Walking steps (eight directions) from <start> to every cell reachable from it in at most <most>. Without
    <corners>, never diagonally past a wall, as the server has everybody walk. With them it comes out a few steps short,
    which is fine for placing objectives."""
    steps = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        if steps[(x, y)] >= most:
            break
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                cell = (x + i, y + j)
                if (cell not in steps and walkable(cells, xs, ys, *cell) and (corners or (
                        walkable(cells, xs, ys, x + i, y) and walkable(cells, xs, ys, x, y + j)))):
                    steps[cell] = steps[(x, y)] + 1
                    queue.append(cell)
    return steps


def entrance(cells, xs, ys):
    """The open cell nearest the map's middle within its largest walkable area."""
    seen, best = set(), {}
    for y in range(ys):
        for x in range(xs):
            if (x, y) not in seen and walkable(cells, xs, ys, x, y):
                area = steps_from(cells, xs, ys, (x, y))
                seen |= area.keys()
                if len(area) > len(best):
                    best = area
    return min((cell for cell in best if open_ground(cells, xs, ys, *cell)),
               key=lambda c: (c[0] - xs // 2) ** 2 + (c[1] - ys // 2) ** 2)


def spread(candidates, chosen, count):
    """<count> more cells from <candidates>, each as far as possible from the cells chosen so far."""
    picked = []
    for _ in range(count):
        best = max(candidates, key=lambda c: min((c[0] - o[0]) ** 2 + (c[1] - o[1]) ** 2 for o in chosen + picked))
        picked.append(best)
    return picked


def spawn_lines(mobs, acts):
    """The SPAWN matches in the official spawn files and the act scripts in npc/custom/ that <acts> matches."""
    # The pre-renewal spawns, which the rifts keep too.
    files = [ROOT / path for path in bestiary.loaded_files('npc/pre-re/scripts_main.conf', set())
             if not path.startswith('npc/custom/')] + sorted((ROOT / 'npc/custom').glob(acts))
    for path in files:
        for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
            if (m := bestiary.SPAWN.match(line)) and int(m[2]) in mobs:
                yield m


def spawns(mobs):
    """{map: [(monster, count)]} from the official spawn files and the scripts of Acts 4, 5 and 6."""
    found = {}
    for m in spawn_lines(mobs, 'act[456]*.txt'):
        found.setdefault(m[1], []).append((int(m[2]), int(m[3])))
    return found


def catalyst_pools(mobs):
    """Each catalyst's monsters (CATALYSTS' order), strongest first: those of its race or element that spawn regularly
    in the world or an act, drop a card, aren't bosses and aren't above CATALYST_LEVEL."""
    cards = {item['AegisName'] for db in ('db/re/item_db_etc.yml', 'db/import/item_db.yml')
             for item in yaml.safe_load((ROOT / db).read_text(encoding='utf-8'))['Body'] if item.get('Type') == 'Card'}
    total = {}
    for m in spawn_lines(mobs, 'act*.txt'):
        if int(m[3]) > 1 and not bestiary.is_rare(m):
            total[int(m[2])] = total.get(int(m[2]), 0) + int(m[3])
    fit = [mob for mob, count in total.items() if count >= REGULAR and not bestiary.is_boss(mobs[mob])
           and mobs[mob].get('Level', 1) <= CATALYST_LEVEL and mobs[mob].get('BaseExp', 0) > 0
           and any(d['Item'] in cards for d in mobs[mob].get('Drops', []))]
    defaults = {'Race': 'Formless', 'Element': 'Neutral'}
    pools = []
    for _option, field, value, shown in CATALYSTS:
        pool = sorted((mob for mob in fit if mobs[mob].get(field, defaults[field]) == value),
                      key=lambda mob: (-mobs[mob].get('Level', 1), mob))[:CATALYST_POOL]
        assert len(pool) >= CATALYST_LEAST, f'too few monsters for the {shown} catalyst'
        pools.append(pool)
    return pools


def strength(mob):
    """Sorts a map's monsters: MVPs first, then boss monsters, then by level."""
    return mob.get('MvpExp', 0) > 0, mob.get('Class') == 'Boss', mob.get('Level', 1)


def case(index, name, title, pool, mobs, boss, hell, boss_at, wells, roam):
    """F_WayMap's lines for a map."""
    # Waves: two kinds each, from the four commonest monsters, and the strongest regular one in the last.
    a, b, c, d = pool[:4]
    last = max(pool, key=lambda m: mobs[m].get('Level', 1))
    return [f'\tcase {index}:\t// {title}',
            f'\t\t\'Map$ = "{name}";',
            f'\t\tsetarray \'Mobs, {", ".join(map(str, pool))};',
            f'\t\tsetarray \'WaveMob, {a}, {b}, {c}, {d}, {b}, {c}, {a}, {last};',
            f'\t\t\'BossId = {boss};\t// {mobs[boss]["Name"]}',
            f'\t\t\'HellBossId = {hell};\t// {mobs[hell]["Name"]}',
            f'\t\t\'BossX = {boss_at[0]};',
            f'\t\t\'BossY = {boss_at[1]};',
            f'\t\tsetarray \'WellX, {", ".join(str(x) for x, _ in wells)};',
            f'\t\tsetarray \'WellY, {", ".join(str(y) for _, y in wells)};',
            f'\t\tsetarray \'Roam, {roam[0]}, {roam[1]}, {roam[2]}, {roam[3]};',
            '\t\tbreak;']


def npcs(name, index, title, source, guide, ward, relics, braziers, door):
    """A map's copies of the run framework's NPCs."""
    tag = 100 + index
    places = ['', f'// {title} ({source})',
              f'{name},{guide[0]},{guide[1]},4\tduplicate(DeepGuide)\tWaykeeper#{tag}\t4_M_SAGE_A',
              f'{name},{ward[0]},{ward[1]},4\tduplicate(DeepWard)\tWaystone Ward#{tag}\t4_ENERGY_BLUE']
    places += [f'{name},{x},{y},4\tduplicate(DeepRelic)\tStar Shard#{tag}{i}\t4_ENERGY_YELLOW'
               for i, (x, y) in enumerate(relics)]
    places += [f'{name},{x},{y},4\tduplicate(DeepBrazier)\tBeacon#{tag}{i}\t4_ENERGY_WHITE'
               for i, (x, y) in enumerate(braziers)]
    places.append(f'{name},{door[0]},{door[1]},4\tduplicate(DeepChest)\tWaystone Chest#{tag}\t4_TREASURE_BOX')
    places += [f'{name},{door[0]},{door[1]},4\tduplicate(AtlasChest)\t{chest}#{tag}{i}\t4_TREASURE_BOX'
               for i, chest in enumerate(('Buried Chest', "Couriers' Chest"))]
    places += [f'{name},{door[0]},{door[1]},4\tduplicate(AtlasVein)\tStarmetal Vein#{tag}{i}\t4_RUNESTONE'
               for i in range(3)]
    return places


def instance_number(index):
    """The ID of a map's entry in instance_db.yml: each band with maps of its own has a run of them."""
    first, number = 1, FIRST_INSTANCE
    for maps, start in ((len(WAYSTONES), FIRST_LIMBO), (len(LIMBO) + 1, FIRST_OBLIVION),
                        (len(OBLIVION) + 1, FIRST_RAGNAROK)):
        if index < first + maps:
            break
        first, number = first + maps, start
    return number + index - first


def instance(number, name, title, door):
    """A map's entry in instance_db.yml."""
    return [f'  - Id: {number}',
            f'    Name: "{title}"',
            '    TimeLimit: 0',
            '    IdleTimeOut: 300',
            '    Enter:',
            f'      Map: {name}',
            f'      X: {door[0]}',
            f'      Y: {door[1]}']


def main():
    mobs = bestiary.monsters()
    cache = read_cache(ROOT / 'db/import/map_cache.dat')
    found = spawns(mobs)
    setup, places, instances = [], [], []
    names, shown, bosses, hells = [], [], [], []
    limbo = len(WAYSTONES) + 1
    maps = [*WAYSTONES, *LIMBO, BOARD, *OBLIVION, BLANK, *RAGNAROK, FIELD]
    for index, (name, source, title, start) in enumerate(maps, 1):
        names.append(name)
        shown.append(title.split(': ', 1)[1])
        if name in ARENAS:
            # One spot of each kind, out of the way: only the guide and the chest are ever shown there.
            guardian, boss_at, field, area = ARENAS[name]
            pool, _boss = area_monsters(mobs, found[area], True)
            away = (10, 10)
            setup += case(index, name, title, pool, mobs, guardian, guardian, boss_at, [boss_at] * 4, field)
            places += npcs(name, index, title, source, (start[0] + 4, start[1] + 2), away, [away] * 10, [away] * 4,
                           start)
            instances += instance(instance_number(index), name, title, start)
            bosses.append(0)
            hells.append(0)
            continue
        pool, boss = area_monsters(mobs, found[source], index >= limbo)
        boss = OWN_BOSS.get(name, boss)
        assert len(pool) >= 4, f'{name}: fewer than four regular monsters on {source}'

        xs, ys, packed = cache[name]
        cells = zlib.decompress(packed)
        door = start or entrance(cells, xs, ys)
        assert open_ground(cells, xs, ys, *door), f'{name}: the start {door} is not on open ground'
        reach = steps_from(cells, xs, ys, door)
        near = [c for c, s in reach.items() if 12 <= s <= REACH and open_ground(cells, xs, ys, *c)]
        roomy = [c for c in near if open_ground(cells, xs, ys, *c, BOSS_ROOM)]
        boss_at = THRONES.get(name) or max(roomy, key=lambda c: reach[c])
        [ward] = spread([c for c in near if ward_room(cells, xs, ys, c) >= WARD_ROOM], [door, boss_at], 1)
        braziers = spread(near, [door, boss_at, ward], 4)
        relics = spread(near, [door, boss_at, ward, *braziers], 10)
        spots = [ward, *braziers, *relics] + ([] if name in THRONES else [boss_at])    # a throne can be far from them all
        wells = spread([c for c, s in steps_from(cells, xs, ys, boss_at).items() if s <= WELL_FAR
                        and max(abs(c[0] - boss_at[0]), abs(c[1] - boss_at[1])) >= WELL_NEAR], [boss_at], 4)
        roam = (min(x for x, _ in spots), min(y for _, y in spots), max(x for x, _ in spots),
                max(y for _, y in spots))
        guide = next(c for c in sorted(reach, key=lambda c: (abs(c[0] - door[0] - 2) + abs(c[1] - door[1])))
                     if c != door)

        hell = boss if index >= limbo or mobs[boss].get('MvpExp', 0) else HELL_BOSSES[name]
        bosses.append(boss)
        hells.append(hell)
        setup += case(index, name, title, pool, mobs, boss, hell, boss_at, wells, roam)
        places += npcs(name, index, title, source, guide, ward, relics, braziers, door)
        instances += instance(instance_number(index), name, title, door)

    pools = catalyst_pools(mobs)
    options = {name: int(i) for i, name in re.findall(r'- Id: (\d+)\s+Option: (\w+)',
                                                       OPTION_DB.read_text(encoding='utf-8'))}
    catalyst_ids = {option: options[option] for option, *_ in CATALYSTS}
    first = dict(zip(names, MAP_OPTIONS))
    map_ids = [0 if name in ARENAS else options[OWN_OPTIONS.get(name) or first[name]] for name in names]
    OUT.write_text('\n'.join([
        '//===== Waystone maps =========================================',
        '//= Written by deploy/waystones.py: the Star Atlas\'s Waystone maps (npc/custom/waystones.txt), with their',
        '//= monsters and their objectives\' places. Don\'t edit it; rerun the script.',
        '//============================================================',
        '',
        '-\tscript\tWaystone Maps\t-1,{',
        '\tend;',
        '',
        'OnInit:',
        f'\tsetarray $@WayMap$[1], {", ".join(f"{chr(34)}{n}{chr(34)}" for n in names)};',
        f'\tsetarray $@WayName$[1], {", ".join(f"{chr(34)}{n}{chr(34)}" for n in shown)};',
        '\t// No Waystone leads to a guardian\'s map, so those have no option and no boss of their own.',
        f'\tsetarray $@WayMapOpt[1], {", ".join(map(str, map_ids))};',
        f'\t$@WayLimbo = {limbo};\t// the first of the maps for Tiers 31 to 35',
        f'\t$@WayBoard = {names.index(BOARD[0]) + 1};\t// the board their guardian is faced on',
        f'\t$@WayOblivion = {names.index(OBLIVION[0][0]) + 1};\t// the first of the maps for Tiers 36 to 40',
        f'\t$@WayBlank = {names.index(BLANK[0]) + 1};\t// the sheet of paper their guardian is faced on',
        f'\t$@WayRagnarok = {names.index(RAGNAROK[0][0]) + 1};\t// the first of the maps for Tiers 41 to 45',
        f'\t$@WayPitch = {names.index(FIELD[0]) + 1};\t// the pitch their guardian is faced on',
        f'\tsetarray $@WayBoss[1], {", ".join(map(str, bosses))};',
        f'\tsetarray $@WayHellBoss[1], {", ".join(map(str, hells))};',
        f'\tsetarray $@WayCatOpt[1], {", ".join(str(catalyst_ids[option]) for option, *_ in CATALYSTS)};',
        *(f'\tsetarray $@WayCatMob{k}, {", ".join(map(str, pool))};' for k, pool in enumerate(pools, 1)),
        '\tend;',
        '}',
        '',
        '// F_WayMap <map>: the map\'s run variables, for F_WaySetup.',
        'function\tscript\tF_WayMap\t{',
        '\tswitch (getarg(0)) {',
        *setup,
        '\t}',
        '\treturn;',
        '}',
        *places,
        '']), encoding='utf-8', newline='\n')

    write_block(INSTANCE_DB, INSTANCE_BEGIN, INSTANCE_END, instances)

    assert len(WAYSTONES) == len(MAP_OPTIONS), 'each of the first Waystone maps needs a map option'
    table = NAME_TABLE.read_bytes()
    for option, name in zip(MAP_OPTIONS, shown):
        table, count = re.subn(rb'(\[EnumVAR\.' + option.encode() + rb'\[1\]\] = ")[^"]*"',
                               lambda m: m[1] + f'Map: {name}"'.encode(), table)
        assert count == 1, option
    for option, field, _value, name in CATALYSTS:
        table, count = re.subn(rb'(\[EnumVAR\.' + option.encode() + rb'\[1\]\] = ")[^"]*"',
                               lambda m: m[1] + f'Catalyst: {name} {field.lower()}"'.encode(), table)
        assert count == 1, option
    NAME_TABLE.write_bytes(table)
    print(f'{len(names)} Waystone maps')


if __name__ == '__main__':
    main()
