"""Writes npc/custom/stars_maps.txt, the maps that Map Stars (npc/custom/stars.txt) covers: every act area but the
camps, and Lutie's event maps. For each map it lists the monsters the Bestiary star counts, the bosses the Conqueror
star needs, the Chronicler star's quests, the Hunter star's goal, the chests' tier and their hiding spots, and it places
the chests.

A chest's spots are picked from the map's open ground (the map cache) reachable from the waypoint, or for Lutie's maps
from where the warps from town land: spread apart, away from the entrance and from other NPCs and warps. A dungeon's
second chest hides in the farthest parts of the floor.
The picks are seeded by the map's name, so rerunning gives the same spots until the map or its NPCs change.

The maps and what their stars need go to portal/src/stars.json too, for the portal's Journal, with the stars' goals,
drop bonuses and hunting streaks' numbers from stars.txt. For the monster pages' chances (#125), it also writes the
most card luck gives (stars.txt), the Shrine of Plenty's drop blessing (shrine.txt) and the cap on a drop's chance
(the battle settings).

Rerun it after adding spawns or act areas, from anywhere:
python deploy/stars/build.py
"""
import importlib.util
import json
import random
import re
import sys
import zlib
from collections import deque
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import read_cache  # noqa: E402

# deploy/bestiary/build.py, which shares this file's name
_spec = importlib.util.spec_from_file_location('bestiary_build', ROOT / 'deploy/bestiary/build.py')
bestiary = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bestiary)
# deploy/hunt/build.py, for the battle settings
_spec = importlib.util.spec_from_file_location('hunt_build', ROOT / 'deploy/hunt/build.py')
hunt_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hunt_build)
# deploy/acts/build.py, for the acts' quests
_spec = importlib.util.spec_from_file_location('acts_build', ROOT / 'deploy/acts/build.py')
acts_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(acts_build)

OUT = ROOT / 'npc/custom/stars_maps.txt'
JSON_OUT = ROOT / 'portal/src/stars.json'
SCRIPT = ROOT / 'npc/custom/stars.txt'
PLACED = re.compile(r'^([\w@-]+),(\d+),(\d+)(?:,\d+)?\t(?:script|warp|warp2|duplicate\([^)]*\)|shop|cashshop)\t')
# Lutie's maps (npc/custom/christmas.txt), with where its warps from town land as each map's starting point.
EVENT_MAPS = [('xm_fild01', 'Lutie Snowfield', (80, 248)), ('xm_toy01', 'Toy Factory F1', (205, 16)),
              ('xm_toy02', 'Toy Factory F2', (131, 130))]
# The regions of the third-class act areas (from level THIRD_CLASS) that a quest unlocks ($@A<act>Unlock), by act:
# Emberfall's, the Glassfall's, the Tidefall's, Soulfall's and Skyfall's after Act 5, and the Unmade's, so that mastering an
# act doesn't wait on them. They're stars.txt's last region names. An earlier area behind a story quest, such as the Lady's court, stays in its act.
# From level FORGE on, Act 5's are the Forge's Heart's (region 12).
THIRD_CLASS = 100
UNLOCKED_REGIONS = {1: 7, 2: 8, 3: 9, 4: 10, 5: 11, 6: 13}
FORGE = 185
# Every other area is a dungeon floor, with two chests.
FIELDS = ('fild', 'shore', 'isle', 'ember', 'glass', 'tide', 'soul', 'coil')
SPOTS = (4, 3)            # hiding spots for a map's first and second chest
MIN_SPOTS = 3
GAP = 12                  # the fewest cells between two hiding spots, where the map has room
FAR = (0.3, 0.8)          # how far out from the waypoint each chest's spots start, as a share of the farthest cell
# The Chronicler star's quests are the acts' one-time ones (#248): not the dailies, the ones that open a feature or
# Reforged, which makes a fourth class. A quest counts on the map its area names, or on every floor of that dungeon.
# These span several areas, so each counts on one: where it ends, or for one that ends in a camp, one of its maps.
NOT_CHRONICLED = {95030}
SPANNING_QUESTS = {91003: 'Greenwood Road', 91021: 'Emberfall Hollow', 92007: 'Windswept Wastes',
                   92011: 'Glasstorm Wastes', 93011: 'Stormtide Coast', 93012: 'Rotmire Mangrove',
                   94007: 'Weeping Fields', 95007: "Wyrm's Roost", 99002: 'The Dusk Vale'}
FLOOR = re.compile(r' F\d+$')
TIER_LEVELS = (40, 70)    # the average monster level at which chests turn Silver, then Gold


@cache
def map_cache(path):
    return read_cache(ROOT / path)


def map_cells(name):
    """The map's size and its cells' types, from the first map cache that has it."""
    for path in ('db/import/map_cache.dat', 'db/map_cache.dat', 'db/re/map_cache.dat'):
        if name in (maps := map_cache(path)):
            xs, ys, cells = maps[name]
            return xs, ys, zlib.decompress(cells)
    raise SystemExit('%s is in no map cache' % name)


def walk_steps(name, start, walls=()):
    """{cell: steps} for every cell of the map that can be walked to from start, with walls on some of its cells."""
    width, height, cells = map_cells(name)

    def walkable(x, y):
        return (0 <= x < width and 0 <= y < height and cells[y * width + x] in (0, 3, 6)
                and (x, y) not in walls)
    found, queue = {start: 0}, deque([start])
    while queue:
        x, y = queue.popleft()
        for i in (x - 1, x, x + 1):
            for j in (y - 1, y, y + 1):
                if (i, j) not in found and walkable(i, j) and walkable(i, y) and walkable(x, j):
                    found[i, j] = found[x, y] + 1
                    queue.append((i, j))
    return found


def act_areas():
    """[(map, name, region, waypoint)] for every act area but the camps, in the acts' order (the region is the act's),
    then Lutie's (region 6), then the third-class areas a quest unlocks (UNLOCKED_REGIONS). They come last so that
    adding one doesn't move the chests' saved spots ($StarSpot, by map index) on the maps after it."""
    areas, unlocked = [], []
    for act in range(1, acts_build.ACTS + 1):
        text = (ROOT / f'npc/custom/act{act}.txt').read_text(encoding='utf-8')

        def array(name):
            body = re.search(r'setarray \$@A%d%s,(.*?);' % (act, re.escape(name)), text, re.S)[1]
            return [v.strip().strip('"') for v in body.split(',')]
        waypoints = dict(zip(array('WaypointMaps$'), zip(map(int, array('WaypointX')), map(int, array('WaypointY')))))
        locked = set()
        for start, quests in re.findall(r'setarray \$@A%dUnlock(?:\[(\d+)\])?,(.*?);' % act, text, re.S):
            locked |= {int(start or 0) + i for i, q in enumerate(quests.split(',')) if int(q)}
        levels = list(map(int, array('MinLevel')))
        for i, (m, n) in enumerate(zip(array('Maps$'), array('Names$'))):
            if i:
                if i in locked and levels[i] >= THIRD_CLASS:
                    unlocked.append((m, n, 12 if act == 5 and levels[i] >= FORGE else UNLOCKED_REGIONS[act], waypoints[m]))
                else:
                    areas.append((m, n, act, waypoints[m]))
    return areas + [(m, n, 6, at) for m, n, at in EVENT_MAPS] + unlocked


def chronicle(maps):
    """({map: [quest]}, {quest: title}): the quests each of these (map, name) pairs' Chronicler star needs."""
    places = {}
    for name, title in maps:
        places.setdefault(FLOOR.sub('', title), []).append(name)
    quests, titles = {name: [] for name, _ in maps}, {}
    for act in json.loads(acts_build.render())['acts']:
        for quest in act['quests']:
            if quest['daily'] or 'feature' in quest or quest['id'] in NOT_CHRONICLED:
                continue
            area = FLOOR.sub('', SPANNING_QUESTS.get(quest['id'], quest['area']))
            if area not in places:
                raise SystemExit(f'Quest {quest["id"]} is in {area}, which has no stars: add it to SPANNING_QUESTS.')
            titles[quest['id']] = quest['title']
            for name in places[area]:
                quests[name].append(quest['id'])
    return quests, titles


def flights(name):
    """{cell: landing} for the cells around each of the map's flights and gates, which cross what nobody can walk over
    (npc/custom/windscar_adrift.txt, cloudbreak_coil.txt and unlit_forge.txt)."""
    found = {}
    around = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    for script, copied, xs, ys in (('windscar_adrift.txt', 'IsleFlight', r'\$@FlyX', r'\$@FlyY'),
                                   ('cloudbreak_coil.txt', 'CoilWind', r'\.ToX', r'\.ToY')):
        text = (ROOT / 'npc/custom' / script).read_text(encoding='utf-8')
        to = [[int(n) for n in re.search(r'setarray %s, ([\d, ]+);' % array, text)[1].split(', ')] for array in (xs, ys)]
        for x, y, k in re.findall(r'^%s,(\d+),(\d+),\d\tduplicate\(%s\)\t[^#]+#\D+(\d+)\t' % (name, copied), text, re.M):
            found |= {(int(x) + i, int(y) + j): (to[0][int(k)], to[1][int(k)]) for i, j in around}
    text = (ROOT / 'npc/custom/unlit_forge.txt').read_text(encoding='utf-8')
    for x, y, to_x, to_y in re.findall(r'^%s,(\d+),(\d+),0\twarp\t\w+\t1,1,%s,(\d+),(\d+)' % (name, name), text, re.M):
        found |= {(int(x) + i, int(y) + j): (int(to_x), int(to_y)) for i, j in around}
    return found


def pick_spots(grid, start, avoid, count, far, gap, rng, taken, over={}):
    """<count> open cells, at least <gap> apart, in the part of the map at least <far> of the way out from <start>.
    <over> has the map's flights()."""
    xs, ys, cells = grid
    inside = lambda x, y: 0 <= x < xs and 0 <= y < ys
    walk_at = lambda x, y: inside(x, y) and cells[x + y * xs] not in (1, 5)    # 1 is a wall, 5 a cliff's edge
    open_at = lambda x, y: inside(x, y) and cells[x + y * xs] == 0            # dry ground
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for n in [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)] + [over.get((x, y), (x, y))]:
            if n not in dist and walk_at(*n):
                dist[n] = dist[(x, y)] + 1
                queue.append(n)
    reach = max(dist.values())
    candidates = [p for p, d in dist.items() if d >= far * reach
                  and all(open_at(p[0] + dx, p[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                  and all(max(abs(p[0] - a[0]), abs(p[1] - a[1])) >= 6 for a in avoid)]
    spots = []
    for _ in range(count):
        pool = [p for p in candidates if all(max(abs(p[0] - s[0]), abs(p[1] - s[1])) >= gap for s in spots + taken)]
        if not pool:
            break
        # The farthest of a few random picks from the spots so far, so they spread across the map.
        picks = rng.sample(pool, min(len(pool), 40))
        spots.append(max(picks, key=lambda p: min([abs(p[0] - s[0]) + abs(p[1] - s[1]) for s in spots + taken]
                                                   or [dist[p]])))
    return spots


# The last row of the maps with places nobody can walk to: the Embalmer's Crypt's sealed chambers (embalmers_crypt.txt)
SEALED_ABOVE = {'a2_crypt': 219}


def main():
    mobs = bestiary.monsters()
    spawns, placed = {}, {}
    for path in bestiary.loaded_files('npc/re/scripts_main.conf', set()):
        if ROOT / path == OUT:
            continue
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            if m := bestiary.SPAWN.match(line):
                # The Bestiary star doesn't count rare spawns.
                spawns.setdefault(m[1], []).append((int(m[2]), int(m[3]), bestiary.is_rare(m)))
            elif m := PLACED.match(line):
                placed.setdefault(m[1], []).append((int(m[2]), int(m[3])))
    is_boss = lambda i: bestiary.is_boss(mobs[i])

    rows, chests = [], []
    for name, title, region, waypoint in act_areas():
        here = [(i, n) for i, n, _ in spawns.get(name, []) if i in mobs and mobs[i].get('BaseExp', 0) > 0]
        rare = {i for i, _, t in spawns.get(name, []) if t} - {i for i, _, t in spawns.get(name, []) if not t}
        normal = list(dict.fromkeys(i for i, _ in here if not is_boss(i) and i not in rare))
        bosses = list(dict.fromkeys([i for i, _ in here if is_boss(i)] + bestiary.SCRIPT_BOSSES.get(name, [])))
        hunt = min(500, 10 * sum(n for _, n in here))
        weights = [(mobs[i].get('Level', 1), n) for i, n in here if not is_boss(i)]
        level = sum(lv * n for lv, n in weights) / max(1, sum(n for _, n in weights))
        tier = 1 + sum(level >= t for t in TIER_LEVELS)
        rng = random.Random(name)
        xs, ys, cells = map_cells(name)
        top = SEALED_ABOVE.get(name, ys)
        grid = xs, ys, [1 if i // xs > top else cell for i, cell in enumerate(cells)]
        avoid = placed.get(name, []) + [waypoint]
        spot_sets = []
        for c in range(1 if name.split('_', 1)[1].startswith(FIELDS) else 2):
            # On a small or narrow floor, move in, then closer together, until enough spots fit.
            far, gap = FAR[c], GAP
            taken = sum(spot_sets, [])
            while len(spots := pick_spots(grid, waypoint, avoid, SPOTS[c], far, gap, rng, taken,
                                               flights(name))) < MIN_SPOTS:
                if far > 0:
                    far = round(far - 0.1, 1)
                elif gap > 4:
                    gap -= 2
                else:
                    raise SystemExit('%s: room for only %d hiding spots' % (name, len(spots)))
            spot_sets.append(spots)
        rows.append((name, title, region, hunt, tier, normal, bosses, spot_sets))
        for c, spots in enumerate(spot_sets):
            chests.append('%s,%d,%d,0\tduplicate(StarChest)\tTreasure Chest#%s_%d\t1324,8,8'
                          % (name, spots[0][0], spots[0][1], name, c))

    quests, titles = chronicle([row[:2] for row in rows])
    lines = ['//===== Map Stars: the maps ===================================',
             '//= Written by deploy/stars/build.py: the maps Map Stars (stars.txt) covers, with what each star',
             "//= needs, and their chests. Don't edit it; rerun the script after adding spawns or act areas.",
             '//============================================================', '']
    lines += ['// F_StarData: fills the $@Star arrays, one entry per map, with up to %d hiding spots per chest.'
              % max(SPOTS),
              'function\tscript\tF_StarData\t{',
              '\t$@StarSpotStride = %d;\t// a chest\'s spots start at $@StarSpotX[(<map index> * 2 + <chest>) * this]'
              % max(SPOTS)]
    for i, (name, title, region, hunt, tier, normal, bosses, spot_sets) in enumerate(rows):
        lines.append('\t$@StarMaps$[%d] = "%s"; $@StarNames$[%d] = "%s";' % (i, name, i, title.replace('"', '\\"')))
        lines.append('\t$@StarRegion[%d] = %d; $@StarHunt[%d] = %d; $@StarTier[%d] = %d;'
                     % (i, region, i, hunt, i, tier))
        # Spaces around every ID, so a script can look for " <id> ".
        lines.append('\t$@StarMobs$[%d] = " %s ";' % (i, ' '.join(map(str, normal))))
        if bosses:
            lines.append('\t$@StarBosses$[%d] = " %s ";' % (i, ' '.join(map(str, bosses))))
        if quests[name]:
            lines.append('\t$@StarQuests$[%d] = "%s"; $@StarQuestCount[%d] = %d;'
                         % (i, ' '.join(map(str, quests[name])), i, len(quests[name])))
        lines.append('\t$@StarChests[%d] = %d;' % (i, len(spot_sets)))
        for c, spots in enumerate(spot_sets):
            at = (i * 2 + c) * max(SPOTS)
            lines.append('\tsetarray $@StarSpotX[%d], %s; setarray $@StarSpotY[%d], %s; $@StarSpots[%d] = %d;'
                         % (at, ', '.join(str(s[0]) for s in spots), at, ', '.join(str(s[1]) for s in spots),
                            i * 2 + c, len(spots)))
    lines += ['\t$@StarQuestName$[%d] = "%s";' % (quest, title) for quest, title in sorted(titles.items())]
    lines += ['\treturn;', '}', ''] + chests + ['']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    script = SCRIPT.read_text(encoding='utf-8')
    data = {key: bestiary.number(script, name) for key, name in (
        ('elites', 'StarElites'), ('bestiary', 'StarBestiary'), ('drop', 'StarDrop'),
        ('conquerorDrop', 'StarConquerorDrop'), ('masteredDrop', 'StarMasteredDrop'), ('regionDrop', 'StarRegionDrop'),
        ('exp', 'StarExp'), ('streakStep', 'StreakStep'), ('streakMax', 'StreakMax'),
        ('streakMaxDevoted', 'StreakMaxDevoted'),
        ('streakHold', 'StreakHold'), ('cardLuckMax', 'CardLuckMax'))}
    shrine = (ROOT / 'npc/custom/shrine.txt').read_text(encoding='utf-8')
    data['shrineDrop'] = int(re.search(r'\t\.Bonus = (\d+);', shrine)[1])
    data['dropCap'] = hunt_build.battle_settings()['drop_rate_cap']
    data['quests'] = titles
    data['maps'] = [{'map': name, 'name': title, 'region': region, 'hunt': hunt, 'chests': len(spot_sets),
                     'monsters': normal, 'bosses': bosses, 'quests': quests[name]}
                    for name, title, region, hunt, tier, normal, bosses, spot_sets in rows]
    JSON_OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8',
                        newline='\n')
    print('%d maps, %d chests written' % (len(rows), len(chests)))


if __name__ == '__main__':
    main()
