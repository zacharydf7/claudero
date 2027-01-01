"""Writes the portal's database (its Items, Monsters and Maps pages):
- portal/src/database.json: every item and monster in the server's databases, and every map the server spawns
  monsters on, with drops, spawns and each item's description from the client, and the client's names for the random
  options gear rolls, for every map, each act's areas and waypoints, and its Memory Rift's maps in the order the weekly
  rotation opens them;
- deploy/generated/images/: the pictures those pages show, from the game client: item icons (item/<id>.png) and
  pictures (picture/<id>.webp), cards' full art (card/<id>.webp, for the album binder, #137), monsters
  (monster/<id>.png), minimaps (map/<name>.webp), the ground monsters can stand on in maps with spawn zones
  (walk/<map>.png, #270) and class icons (class/<class ID>.png). Items or monsters that look alike share the picture
  named after the first of them. deploy/database/publish.sh uploads them to the server.

Drop chances are scaled by the battle settings and places come from the hunt planner's tables (deploy/hunt/build.py).
Each monster's rolls keep its regular drops one roll each, with the rate out of 10000 and a 1 for the uniques loot.txt
rolls, which the monster pages work out each player's chances from (#125).
It needs the game client, with the server's patch, for the pictures and descriptions:
python deploy/database/build.py [client folder, default c:/Games/ClaudeRO]
"""
import importlib.util
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from translation import translation_files  # noqa: E402

from client import Client  # noqa: E402
from maps import BAND_RIFTS, CLASSIC, RIFTS, rift_name  # noqa: E402
from stars.build import map_cells  # noqa: E402


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


hunt = _module('hunt_build', 'deploy/hunt/build.py')
maps = hunt.maps
bestiary = hunt.bestiary

JSON_OUT = ROOT / 'portal/src/database.json'
IMAGES = ROOT / 'deploy/generated/images'
CUSTOM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
OPTION_DB = ROOT / 'db/import/item_randomopt_db.yml'
OPTION_NAMES = ROOT / 'client-patch/data/luafiles514/lua files/datainfo/addrandomoptionnametable.lub'
# Description lines the item's own table already shows, from the server's databases rather than the client's text.
TABLE_LINES = ('Class:', 'Attack:', 'Defense:', 'Weight:', 'Weapon Level:', 'Level Requirement:', 'Required Level:',
               'Equipped on:', 'Location:', 'Position:')


def item_info():
    """{item ID: (name, resource name, description lines)}: the official translation's itemInfo.lua, with the server's
    own entries (client-patch/SystemEN/itemInfo_C.lua) on top."""
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']
    info = {}
    for text in (official.decode('cp949', 'ignore'), CUSTOM_INFO.read_bytes().decode('cp949')):
        read_item_info(text, info)
    return info


def read_item_info(text, info):
    """Adds the entries of an itemInfo .lua file's text to info, replacing any already there for the same ID."""
    for m in re.finditer(r'\n\t\[(\d+)\] = \{(.*?)\r?\n\t\}', text, re.S):
        body = m[2]
        name = re.search(r'\bidentifiedDisplayName = "(.*?)"', body)
        resource = re.search(r'\bidentifiedResourceName = "(.*?)"', body)
        description = re.search(r'\bidentifiedDescriptionName = \{(.*?)\}', body, re.S)
        lines = [re.sub(r'\\(.)', r'\1', line) for line in re.findall(r'"((?:[^"\\]|\\.)*)"', description[1])
                 ] if description else []
        info[int(m[1])] = (name[1] if name else None, resource[1] if resource else None, lines)


def random_options(client):
    """{random option ID: the client's text for it, with %d for its value}, for the options gear can roll."""
    texts = dict(re.findall(r'\[EnumVAR\.(\w+)\[1\]\] = "([^"]*)"', OPTION_NAMES.read_text(encoding='utf-8')))
    names = client.random_option_names()
    return {option['Id']: texts[names[option['Id']]]
            for option in yaml.safe_load(OPTION_DB.read_text(encoding='utf-8'))['Body']}


def rift_pools():
    """Each Memory Rift's maps in the order the weekly rotation works through them, by its key in deploy/maps.py's RIFTS
    ($@RiftStart, $@RiftCount and $@RiftMaps$ in npc/custom/rift_maps.txt)."""
    rift_text = (ROOT / 'npc/custom/rift_maps.txt').read_text(encoding='utf-8')
    rift_maps = {int(i): m for i, m in re.findall(r'\$@RiftMaps\$\[(\d+)\] = "([^"]+)"', rift_text)}

    def rift_array(name):
        return [int(n) for n in re.search(r'setarray \$@%s\[1\],([\d,\s]+);' % name, rift_text)[1].split(',')]
    return {pool: [rift_maps[i] for i in range(start, start + count)]
            for pool, (start, count) in enumerate(zip(rift_array('RiftStart'), rift_array('RiftCount'), strict=True), 1)}


def band_rifts():
    """The third-class bands' Memory Rifts: each band's name and its rift's maps."""
    pools = rift_pools()
    return [{'name': name, 'rifts': pools[pool]} for pool, (_, name) in BAND_RIFTS.items()]


def acts():
    """Each act's areas ([map, name], in the order of their bits in #A<act>Reached) and waypoint maps (in the order of
    their bits in #A<act>Waypoints), from the $@A<act> arrays its script (npc/custom/act<act>.txt) sets, and its Memory
    Rift's maps, and which of those keep pre-renewal's monsters (deploy/maps.py's CLASSIC). Act 6 has none here: the pools
    from 6 on are the bands'."""
    rifts = rift_pools()
    classic = {rift_name(act, i) for act, sources in RIFTS.items() for i, source in enumerate(sources)
               if source in CLASSIC}
    entries = []
    for path in sorted((ROOT / 'npc/custom').glob('act[0-9].txt')):
        act = int(path.stem[3:])
        text = path.read_text(encoding='utf-8')

        def strings(name):
            return re.findall(r'"([^"]*)"', re.search(r'setarray \$@A%d%s\$,(.*?);' % (act, name), text, re.S)[1])
        areas = list(zip(strings('Maps'), strings('Names'), strict=True))
        own = [] if act in BAND_RIFTS else rifts[act]
        entries.append({'act': act, 'areas': [list(area) for area in areas], 'waypoints': strings('WaypointMaps'),
                        'rifts': own, 'classic': [rift for rift in own if rift in classic]})
    return entries


def rift_weekly():
    """How many of an act's rift maps open each week ($@RiftWeekly in npc/custom/rifts.txt)."""
    return int(re.search(r'\$@RiftWeekly = (\d+);', (ROOT / 'npc/custom/rifts.txt').read_text(encoding='utf-8'))[1])


def mob_looks(mobs):
    """{monster ID: the ID of the monster it looks like}: itself, or what db/import/mob_avail.yml shows instead."""
    by_aegis = {mob['AegisName']: mob_id for mob_id, mob in mobs.items()}
    avail = yaml.safe_load((ROOT / 'db/import/mob_avail.yml').read_text(encoding='utf-8'))['Body'] or []
    shown = {entry['Mob']: entry['Sprite'] for entry in avail if 'Sprite' in entry}
    return {mob_id: by_aegis.get(shown.get(mob['AegisName']), mob_id) for mob_id, mob in mobs.items()}


def quest_drops(mobs, by_aegis):
    """{item ID: [[monster ID, chance, quest title]]}: what monsters drop only for players on a quest (quest_db.yml)."""
    mob_ids = {mob['AegisName']: mob_id for mob_id, mob in mobs.items()}
    quests = yaml.safe_load((ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8'))['Body']
    drops = defaultdict(list)
    for quest in quests:
        for drop in quest.get('Drops', []):
            drops[by_aegis[drop['Item']]].append([mob_ids[drop['Mob']], percent(drop['Rate'] / 10000), quest['Title']])
    return drops


def minimap_names():
    """{map: the minimap the client shows for it}, following resnametable.txt for the server's copies of maps."""
    table = maps.read_table('resnametable.txt')
    prefix = '유저인터페이스\\map\\'
    return {key[len(prefix):-4]: value[len(prefix):-4] for key, value in table.items()
            if key.startswith(prefix) and value.startswith(prefix)}


# Cells nobody can stand on: walls and gaps.
BLOCKED = {1, 5}


def walkable_near(map_name, x, y, x_reach, y_reach):
    """Whether a monster can stand anywhere within reach of a cell."""
    width, height, cells = map_cells(map_name)
    return any(cells[cy * width + cx] not in BLOCKED for cy in range(max(y - y_reach, 0), min(y + y_reach + 1, height))
               for cx in range(max(x - x_reach, 0), min(x + x_reach + 1, width)))


def spawn_zones(mobs):
    """{monster ID: {map: [[x, y, x reach, y reach, how many], ...]}}: the parts of a map that spawn lines keep a
    monster to, as the cell in the middle and how many cells each way from it (npc_parse_mob). A line for the whole map
    has none, and neither does one with nowhere to stand, which the map server spreads over the whole map too."""
    zones = defaultdict(lambda: defaultdict(list))
    for path in bestiary.loaded_files('npc/scripts_custom.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = bestiary.SPAWN.match(line)
            if not m or int(m[2]) not in mobs:
                continue
            x, y, *spans = (int(n) for n in m[0].split('\t')[0].split(',')[1:])
            x_reach, y_reach = (max(span - 1, 0) for span in spans or (0, 0))
            if (x or y) and walkable_near(m[1], x, y, x_reach, y_reach):
                zones[int(m[2])][m[1]].append([x, y, x_reach, y_reach, int(m[3])])
    return zones


def walk_picture(width, height, cells):
    """A map's cells as its minimap shows them, centered in a square with a pixel for each cell: white where a monster
    can stand and black elsewhere."""
    ground = Image.new('1', (width, height))
    ground.putdata([0 if cells[y * width + x] in BLOCKED else 1 for y in reversed(range(height)) for x in range(width)])
    side = max(width, height)
    picture = Image.new('1', (side, side))
    picture.paste(ground, ((side - width) // 2, (side - height) // 2))
    return picture


# The larger pictures, without sharp edges or transparency to keep, go out as lossy WebP: minimaps are 84 MB as PNG.
LOSSY = {'picture', 'card', 'map'}


def save(image, kind, key, written):
    """Writes image as images/<kind>/<key>.png (.webp for LOSSY kinds) once; True if there is one."""
    if (kind, key) in written:
        return written[kind, key]
    written[kind, key] = image is not None
    if image is not None:
        folder = IMAGES / kind
        folder.mkdir(parents=True, exist_ok=True)
        if kind in LOSSY:
            image.save(folder / ('%s.webp' % key), quality=80)
        else:
            image.save(folder / ('%s.png' % key), optimize=True)
    return written[kind, key]


def percent(chance):
    return round(chance * 100, 2)


def main():
    client = Client(sys.argv[1] if len(sys.argv) > 1 else 'c:/Games/ClaudeRO')
    written = {}
    items, by_aegis = hunt.item_table()
    mobs = bestiary.monsters()
    spawns = hunt.spawn_table(mobs)
    zones = spawn_zones(mobs)
    place = hunt.place_finder()
    settings = hunt.battle_settings()
    info = item_info()
    # The uniques on monsters' drop lists, which loot.txt rolls instead of the map server.
    uniques = {item_id for item_id, _ in hunt.uniques.drop_pairs(hunt.LOOT.read_text(encoding='utf-8'), 'Uniques',
                                                                 'UniqueMinLevel')}

    mob_maps = defaultdict(lambda: defaultdict(int))   # monster ID: {map: amount}
    for map_name, lines in spawns.items():
        for mob_id, amount in lines:
            mob_maps[mob_id][map_name] += amount
    for mob_id, (map_name, _) in hunt.INSTANCE_MOBS.items():
        mob_maps[mob_id].setdefault(map_name, 0)

    drops = defaultdict(list)   # item ID: [(monster ID, chance)]
    monsters = []
    sprites = client.monster_sprites()
    looks = mob_looks(mobs)
    first_look = {}
    for mob_id, mob in sorted(mobs.items()):
        look = first_look.setdefault(looks[mob_id], mob_id)
        sprite = sprites.get(looks[mob_id])
        has_picture = save(client.monster_picture(sprite) if sprite else None, 'monster', look, written)
        mvp = (mob.get('Modes') or {}).get('Mvp') or mob.get('MvpExp', 0) > 0
        entry = {'id': mob_id, 'name': mob.get('Name', mob['AegisName']), 'level': mob.get('Level', 1),
                 'hp': mob.get('Hp', 1), 'sp': mob.get('Sp', 0),
                 # Scaled by the experience rates, as mob.cpp does when it loads the monsters.
                 'exp': mob.get('BaseExp', 0) * settings['base_exp_rate'] // 100,
                 'jobExp': mob.get('JobExp', 0) * settings['job_exp_rate'] // 100,
                 'attack': [mob.get('Attack', 0), mob.get('Attack2', 0)],
                 'defense': mob.get('Defense', 0), 'magicDefense': mob.get('MagicDefense', 0),
                 'stats': [mob.get(s, 1) for s in ('Str', 'Agi', 'Vit', 'Int', 'Dex', 'Luk')],
                 'range': mob.get('AttackRange', 0), 'element': mob.get('Element', 'Neutral'),
                 'elementLevel': mob.get('ElementLevel', 1), 'race': mob.get('Race', 'Formless'),
                 'size': mob.get('Size', 'Small'), 'kind': 'mvp' if mvp else 'boss' if bestiary.is_boss(mob) else
                 'normal', 'speed': mob.get('WalkSpeed', 150), 'drops': [], 'rolls': [],
                 'maps': sorted(([m, n] for m, n in mob_maps.get(mob_id, {}).items()), key=lambda p: (-p[1], p[0]))}
        if mob_id in zones:
            entry['zones'] = zones[mob_id]
        if has_picture:
            entry['picture'] = look
        if mob.get('Class', 'Normal') != 'Normal':
            entry['class'] = mob['Class']
        # A drop list can name an item more than once, each rolled apart: one row with the chance of getting at least
        # one, for each item and whether it's an MVP prize.
        rolls = defaultdict(float)   # (item ID, MVP prize): chance
        for prize, list_ in ((False, mob.get('Drops')), (True, mob.get('MvpDrops'))):
            for drop in list_ or []:
                item_id = by_aegis.get(drop['Item'])
                if item_id is not None:
                    rate = hunt.drop_rate(drop.get('Rate', 1), items[item_id], mob, prize, settings)
                    rolls[item_id, prize] = 1 - (1 - rolls[item_id, prize]) * (1 - rate / 10000)
                    if not prize:
                        entry['rolls'].append([item_id, rate] + ([1] if item_id in uniques else []))
        entry['drops'] = [[item_id, percent(p)] + ([1] if prize else []) for (item_id, prize), p in rolls.items()]
        if mob_id in mob_maps:
            for item_id in {item_id for item_id, _ in rolls}:
                miss = (1 - rolls.get((item_id, False), 0)) * (1 - rolls.get((item_id, True), 0))
                drops[item_id].append([mob_id, percent(1 - miss)])
        entry['drops'].sort(key=lambda drop: (len(drop) == 3, -drop[1]))   # likeliest first, the MVP prizes last
        monsters.append(entry)

    first_resource = {}
    art_names = client.card_art_names()
    first_art = {}
    on_quest = quest_drops(mobs, by_aegis)
    entries = []
    for item_id, item in sorted(items.items()):
        name, resource, lines = info.get(item_id, (None, None, []))
        entry = {'id': item_id, 'name': item.get('Name') or name or item['AegisName'], 'type': item.get('Type', 'Etc')}
        for key, field in (('sub', 'SubType'), ('slots', 'Slots'), ('buy', 'Buy'), ('attack', 'Attack'),
                           ('matk', 'MagicAttack'), ('defense', 'Defense'), ('range', 'Range'),
                           ('weaponLevel', 'WeaponLevel'), ('level', 'EquipLevelMin')):
            if item.get(field):
                entry[key] = item[field]
        if pays := hunt.shop_pays(item, settings):
            entry['sell'] = pays
        entry['weight'] = item.get('Weight', 0) / 10
        if item.get('Locations'):
            entry['locations'] = [where for where, on in item['Locations'].items() if on]
        if item.get('Refineable'):
            entry['refineable'] = True
        if (item.get('Trade') or {}).get('NoStorage'):
            entry['noStorage'] = True
        entry['description'] = [line for line in lines if not line.startswith(TABLE_LINES)]
        if resource:
            look = first_resource.setdefault(resource, item_id)
            if save(client.item_icon(resource), 'item', look, written):
                entry['icon'] = look
            if save(client.item_picture(resource), 'picture', look, written):
                entry['picture'] = look
        if item_id in art_names:
            look = first_art.setdefault(art_names[item_id], item_id)
            if save(client.card_art(art_names[item_id]), 'card', look, written):
                entry['art'] = look
        if item_id in drops:
            entry['drops'] = sorted(drops[item_id], key=lambda d: -d[1])
        if item_id in on_quest:
            entry['questDrops'] = on_quest[item_id]
        entries.append(entry)

    # The maps monsters spawn on, and the instances, whose bosses their scripts spawn (0 of them here).
    on_map = defaultdict(lambda: defaultdict(int))
    for mob_id, where in mob_maps.items():
        for map_name, amount in where.items():
            on_map[map_name][mob_id] += amount
    minimaps = minimap_names()
    map_names = {key.removesuffix('.rsw'): name for key, name in maps.read_table('mapnametable.txt').items()}
    zoned = {map_name for by_map in zones.values() for map_name in by_map}
    places = []
    for map_name, amounts in sorted(on_map.items()):
        entry = dict(place(map_name), monsters=sorted(([i, n] for i, n in amounts.items()), key=lambda p: -p[1]))
        minimap = minimaps.get(map_name, map_name)
        if save(client.minimap(minimap), 'map', minimap, written):
            entry['minimap'] = minimap
        if map_name in zoned:
            width, height, cells = map_cells(map_name)
            entry['size'] = [width, height]
            save(walk_picture(width, height, cells), 'walk', map_name, written)
        places.append(entry)

    for class_id, icon in client.class_icons().items():
        save(icon, 'class', class_id, written)

    database = {'items': entries, 'monsters': monsters, 'maps': places, 'options': random_options(client),
                'mapNames': map_names, 'acts': acts(), 'bandRifts': band_rifts(), 'riftWeekly': rift_weekly()}
    JSON_OUT.write_text(json.dumps(database, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8',
                        newline='\n')
    print('%d items, %d monsters, %d maps, %d pictures' % (len(entries), len(monsters), len(places),
                                                           sum(written.values())))


if __name__ == '__main__':
    main()
