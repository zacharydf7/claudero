"""Writes the hunt planner's data (ENDGAME.md section 10): where every unique, set piece and card drops, its tier, and
the recommended power of each place.
- portal/src/hunt.json: everything, for the "Where to find it" section of the portal's item pages (portal/src/hunt.ts);
- npc/custom/hunt_data.txt: a few short lines per item, for the @hunt command (npc/custom/hunt.txt).

An item drops in one or more of these ways:
- the tier rolls (npc/custom/loot.txt): every unique but the exclusive ones, and every set piece, drops from any
  monster (only elites, bosses and MVPs for shadow set pieces) from its minimum level up to its tier's .ChaseMax. The places
  listed are the hunting maps where most of the regular monsters fall in that range, easiest first. The Christmas
  event's maps (F_XmasMap in christmas.txt) don't roll them: they give the event's own loot instead, which is how the
  event's uniques drop;
- a monster's drop list (db/re and db/import mob_db.yml), scaled by the battle settings as the map server does: the
  exclusive uniques and the cards. The places listed are the maps each monster spawns on;
- a script: the few exclusive uniques in SCRIPT_DROPS and CRAFTED, and the drop lists of the monsters that only an
  instance's script spawns (INSTANCE_MOBS), listed on that instance's map.
Only the server's own maps count, the ones npc/scripts_custom.conf spawns monsters on; the official maps aren't reached
in play. A map's recommended power comes from npc/custom/area_power.txt and its name from the client's mapnametable.

Rerun it after deploy/power/areas.py, or after changing uniques, drops or spawns, from anywhere:
python deploy/hunt/build.py
"""
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bestiary = _module('bestiary_build', 'deploy/bestiary/build.py')
uniques = _module('uniques_build', 'deploy/uniques/build.py')
maps = _module('maps', 'deploy/maps.py')

JSON_OUT = ROOT / 'portal/src/hunt.json'
NPC_OUT = ROOT / 'npc/custom/hunt_data.txt'
LOOT = ROOT / 'npc/custom/loot.txt'
CHRISTMAS = ROOT / 'npc/custom/christmas.txt'
ITEM_DBS = ('db/re/item_db_equip.yml', 'db/re/item_db_etc.yml', 'db/re/item_db_usable.yml',
            'db/import/item_db.yml')
# The tier rolls list a map when at least this share of its regular monsters can drop the item.
MAP_SHARE = 0.5
# How many places the portal and @hunt show for a tier roll, and how many maps @hunt names for a monster.
PORTAL_MAPS = 8
GAME_MAPS = 3
GAME_MONSTERS = 3
# Exclusive uniques that a script gives instead of a drop list. A monster and map with the chance out of 10000 (the
# Hill Wolves' bow, F_A1BowKill in act1.txt), or what to do and where (the Woods Hermit, haunted_woods.txt).
SCRIPT_DROPS = {61177: (31153, 6, 'a1_fild03')}
# A monster, its instance's map and the instance's name (the Ventures' bosses, npc/custom/ventures.txt and
# labyrinth.txt).
INSTANCE_MOBS = {31430: ('a1_feast', "the Poring King's Feast"), 31438: ('a4_mines', 'the Forgotten Mines'),
                 31440: ('lab_f3', 'the Labyrinth'), 31444: ('dra_hoard', "the Dragon's Hoard"),
                 31468: ('a2_caravan', 'the Last Caravan'), 31477: ('a3_temple', 'the Sunken Temple'),
                 31485: ('a5_abbey', 'the Fallen Monastery')}
# The Memory Instances' last bosses, each with its instance's unique (npc/custom/memory_instances.txt).
INSTANCE_MOBS.update({1984: ('2@orcs', "Orc's Memory"), 1956: ('6@tower', 'the Endless Tower'),
                      1929: ('2@cata', 'the Sealed Shrine'), 2022: ('2@nyd', "Nidhogg's Nest"),
                      2327: ('1@ma_h', 'Bangungot Hospital'), 2476: ('2@gl_k', 'Old Glast Heim'),
                      2319: ('1@ma_c', 'Buwaya Cave'), 2189: ('2@pump', 'Malangdo Culvert'),
                      2190: ('2@pump', 'Malangdo Culvert'), 2996: ('1@xm_d', 'the Horror Toy Factory'),
                      3029: ('1@dth3', 'the Isle of Bios'), 3473: ('1@sthd', 'the Sky Fortress'),
                      3097: ('1@eom', 'the Temple of the Demon God'), 20668: ('1@ghg', 'the Water Garden'),
                      21317: ('1@advs', 'the Villa of Deception'), 31811: ('1@gl_prq', 'the Fall of Glast Heim'),
                      31854: ('1@spa2', 'the Tomb of Remorse'), 31907: ('a6_street', 'Everyone in Their Places'),
                      31908: ('a6_wind', 'Five of You'), 20785: ('8@thts', 'Thanatos Tower'),
                      31947: ('a6_house', 'House Rules'), 31955: ('1@tcamp', 'Thor Military Base'),
                      30955: ('a6_table', 'A Table for Twelve'), 30965: ('1@jorlab', 'Bagot Laboratory')})
# The villains in Harbard's drawings (npc/custom/as_meant.txt)
INSTANCE_MOBS.update({30982: ('a6_lady', 'As Meant'), 30983: ('a6_sunk', 'As Meant'), 30984: ('a6_tide', 'As Meant'),
                      30985: ('a6_list', 'As Meant'), 30986: ('a6_knock', 'As Meant')})
# The Tournament of Champions' final champions, each of which drops its own unique.
INSTANCE_MOBS.update({mob_id: ('tou_ring', 'the Tournament of Champions') for mob_id in range(31454, 31462)})
CRAFTED = {item_id: ("Made by the Woods Hermit in the Haunted Woods from the Hollow King's shards and the woods'"
                     " materials", 'a1_fild04')
           for item_id in (61216, 61217, 61218, 61219)}
# The Ventures' chase uniques, which only an Empowered run's boss leaves (F_VenChase in npc/custom/ventures.txt).
CRAFTED.update({
    61470: ("The Poring King leaves it only in an Empowered run of his Feast: 1% of the time at Tier 1, up to 3% at"
            " Tier 5", 'a1_feast'),
    61471: ("The Mine Tyrant leaves it only in an Empowered run of the Mines: 1% of the time at Tier 1, up to 3% at"
            " Tier 5", 'a4_mines'),
    61475: ("The Memory Eater leaves it at the end of the Labyrinth: 1% of the time at Tier 1, up to 3% at Tier 5",
            'lab_f3'),
    61479: ("Nidhoggur's Shadow leaves it in the Dragon's Hoard: 1% of the time at Tier 1, up to 3% at Tier 5",
            'dra_hoard'),
    61488: ("Any champion beaten in the Tournament of Champions' final leaves it: 1% of the time at Tier 1, up to 3%"
            " at Tier 5", 'tou_ring'),
    61492: ("Ashur the Sunbrand leaves it only in an Empowered run of the Last Caravan: 1% of the time at Tier 1,"
            " up to 3% at Tier 5", 'a2_caravan'),
    61496: ("Bakonawa leaves it only in an Empowered run of the Sunken Temple: 1% of the time at Tier 1, up to 3% at"
            " Tier 5", 'a3_temple'),
    61500: ("The Spirit of the Abbey leaves it only in an Empowered run of the Fallen Monastery: 1% of the time at"
            " Tier 1, up to 3% at Tier 5", 'a5_abbey')})
# The villains' own, for everybody who's there when one of Harbard's drawings is beaten (F_MeantPays, as_meant.txt)
CRAFTED.update({item_id: (f"{name} leaves it when you beat the drawing from Harbard's wall in Morrow: 2% of the time, and"
                          " for sure after 40 wins, or fewer at a higher heat", at)
                for item_id, name, at in ((61803, 'The Lady', 'a6_lady'), (61804, 'The Sun King', 'a6_sunk'),
                                          (61805, 'The Tyrant', 'a6_tide'), (61806, 'The Pale King', 'a6_list'),
                                          (61807, 'The Queen', 'a6_knock'))})
# Morrigane's set (tale.txt): the two that Whoppers have, and the one that doesn't
TALE = "Winkle, at the edge of the whirlpool in the Standing Sea, has it for 120 Illusion Stones or 675 Marks"
CRAFTED.update({62075: (TALE + '. 2% of Whoppers have the Helm or the Manteau in them', 'a6_tale'),
                62076: (TALE + '. 2% of Whoppers have the Helm or the Manteau in them', 'a6_tale'),
                62077: (TALE, 'a6_tale')})
# How F_XmasLoot (christmas.txt) drops the event's uniques on its maps.
EVENT_TEXT = ("Any monster on the Christmas event's maps drops one of the event's uniques 0.01% of the time, 0.5% from an"
              " elite, 1.5% from a boss and 4% from an MVP")
# The middle word of the battle settings that scale a drop list's rates, by item type (conf/battle/drops.conf).
RATE_KINDS = {'Healing': 'heal', 'Usable': 'use', 'Cash': 'use', 'Weapon': 'equip', 'Armor': 'equip',
              'PetArmor': 'equip', 'Card': 'card'}


def load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body'] or []


def battle_settings():
    """The battle settings in conf/battle/drops.conf, with conf/import/battle_conf.txt's on top, as ints."""
    settings = {}
    for path in ('conf/battle/drops.conf', 'conf/import/battle_conf.txt'):
        for m in re.finditer(r'^(\w+):\s*(-?\d+)\s*$', (ROOT / path).read_text(encoding='utf-8'), re.M):
            settings[m[1]] = int(m[2])
    return settings


def drop_rate(rate, item, mob, mvp_prize, settings):
    """A drop's rate out of 10000 once the battle settings scale it, as mob.cpp does when it loads the drop lists."""
    if mvp_prize:
        kind, suffix = 'mvp', ''
    else:
        kind = RATE_KINDS.get(item.get('Type'), 'common')
        modes = mob.get('Modes') or {}
        suffix = '_mvp' if modes.get('Mvp') else '_boss' if mob.get('Class') == 'Boss' and not modes.get('Crowd') else ''
    adjust = settings['item_rate_%s%s' % (kind, suffix)]
    low, high = settings['item_drop_%s_min' % kind], settings['item_drop_%s_max' % kind]
    return min(max(rate * adjust // 100, low), high)


def event_maps():
    """The Christmas event's hunting maps, from F_XmasMap in christmas.txt."""
    body = re.search(r'function\tscript\tF_XmasMap\t\{(.*?)\n\}', CHRISTMAS.read_text(encoding='utf-8'), re.S)[1]
    return re.findall(r'== "([\w-]+)"', body)


def item_table():
    """{item ID: item} from the item databases, an import entry on top of the official one, and {AegisName: ID}."""
    items = {}
    for db in ITEM_DBS:
        for item in load(db):
            items.setdefault(item['Id'], {}).update(item)
    return items, {item['AegisName']: item_id for item_id, item in items.items() if 'AegisName' in item}


def shop_pays(item, settings):
    """What shops pay for an item, as itemdb.cpp and pc_itemsellvalue work it out."""
    if (item.get('Trade') or {}).get('NoSell'):
        return 0
    pays = item.get('Sell', item.get('Buy', 0) // 2)
    gear = item.get('Type', 'Etc').lower() in ('weapon', 'armor', 'shadowgear')
    return -(-pays * settings['gear_sell_rate'] // 100) if gear else pays


def spawn_table(mobs):
    """{map: [(monster ID, amount)]}: the monsters npc/scripts_custom.conf's files spawn on each map."""
    spawns = defaultdict(list)
    for path in bestiary.loaded_files('npc/scripts_custom.conf', set()):
        for line in (ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
            m = bestiary.SPAWN.match(line)
            if m and int(m[2]) in mobs:
                spawns[m[1]].append((int(m[2]), int(m[3])))
    for map_name, bosses in bestiary.SCRIPT_BOSSES.items():
        spawns[map_name] += [(mob_id, 1) for mob_id in bosses]
    return spawns


def place_finder():
    """A function that gives a map's place: its name, act and recommended power."""
    area = (ROOT / 'npc/custom/area_power.txt').read_text(encoding='utf-8')
    power = {m[1]: int(m[2]) for m in re.finditer(r'\$@MapPower_([\w-]+) = (\d+);', area)}
    names = {key.removesuffix('.rsw'): name for key, name in maps.read_table('mapnametable.txt').items()}
    names.update(INSTANCE_MOBS.values())

    def place(map_name):
        # The act tells apart the Memory Rifts that copy the same official map.
        act = re.match(r'a(\d)_', map_name)
        return {'map': map_name, 'name': names.get(map_name, map_name), 'act': int(act[1]) if act else None,
                'power': power.get(map_name)}
    return place


def ring_bosses():
    """The bosses the Reckoning Ring calls back, from npc/custom/reckoning.txt."""
    script = (ROOT / 'npc/custom/reckoning.txt').read_text(encoding='utf-8')
    return [int(n) for n in re.findall(r'\b31\d{3}\b', re.search(r'setarray \.Mob, (.*?);', script, re.S)[1])]


def roll_maps(regulars, low, high):
    """The maps in regulars ({map: [(monster level, amount)]}) where at least MAP_SHARE of the monsters are of a level
    from low to high."""
    return [map_name for map_name, levels in regulars.items()
            if sum(n for level, n in levels if low <= level <= high) >= MAP_SHARE * sum(n for _, n in levels)]


def main():
    loot = LOOT.read_text(encoding='utf-8')
    _, tier_names = uniques.tiers()
    tier_max = [int(n) for n in re.findall(r'\d+', re.search(r'setarray \.ChaseMax, ([\d, ]+);', loot)[1])]
    exclusive = {int(n) for n in re.findall(r'\.Exclusive\[(\d+)\] = [12];', loot)}
    rolled = {}   # item ID: (minimum monster level, kind)
    for ids, levels, kind in (('Uniques', 'UniqueMinLevel', 'unique'), ('SetItems', 'SetItemMinLevel', 'set')):
        for item_id, level in uniques.drop_pairs(loot, ids, levels):
            rolled[item_id] = (level, kind)
    event = re.search(r'setarray \.Uniques, ([\d, ]+);', CHRISTMAS.read_text(encoding='utf-8'))[1]
    event_uniques = {int(n) for n in re.findall(r'\d+', event)}
    xmas = event_maps()

    items, by_aegis = item_table()
    marks = {by_aegis[i['Item']]: i['Price'] for tab in load('db/import/item_cash.yml') for i in tab['Items']
             if i['Item'] in by_aegis}

    mobs = bestiary.monsters()
    spawns = spawn_table(mobs)
    mob_maps = defaultdict(list)
    for map_name, lines in spawns.items():
        for mob_id, _ in lines:
            if map_name not in mob_maps[mob_id]:
                mob_maps[mob_id].append(map_name)
    for mob_id, (map_name, _) in INSTANCE_MOBS.items():
        mob_maps[mob_id].append(map_name)
    for mob_id in ring_bosses():
        mob_maps[mob_id].append('a4_ring')
    place = place_finder()

    def easiest(map_names):
        return sorted((place(m) for m in map_names), key=lambda p: (p['power'] is None, p['power'] or 0, p['name']))

    # Each hunting map's regular monsters by level, for the tier rolls, which the event's maps don't have.
    regulars = {}
    for map_name, lines in spawns.items():
        levels = [(mobs[i].get('Level', 1), n) for i, n in lines if not mobs[i].get('MvpExp') and n > 0
                  and mobs[i].get('BaseExp', 0) > 0]
        if levels and map_name not in xmas:
            regulars[map_name] = levels

    settings = battle_settings()
    droppers = defaultdict(list)   # item ID: [(monster ID, rate out of 10000, maps)]
    for mob_id in sorted(mob_maps):
        mob = mobs[mob_id]
        for prize, drops in ((False, mob.get('Drops')), (True, mob.get('MvpDrops'))):
            for drop in drops or []:
                item_id = by_aegis.get(drop['Item'])
                if item_id is not None:
                    rate = drop_rate(drop.get('Rate', 1), items[item_id], mob, prize, settings)
                    droppers[item_id].append((mob_id, rate, mob_maps[mob_id]))
    for item_id, (mob_id, rate, map_name) in SCRIPT_DROPS.items():
        droppers[item_id].append((mob_id, rate, [map_name]))

    entries = []
    for item_id, item in sorted(items.items()):
        is_card = item.get('Type') == 'Card'
        if item_id not in rolled and not (is_card and droppers.get(item_id)):
            continue
        entry = {'id': item_id, 'name': item.get('Name', item.get('AegisName')),
                 'kind': 'card' if is_card else rolled[item_id][1]}
        if item_id in rolled:
            level = rolled[item_id][0]
            entry['tier'] = uniques.tier(level)
            if item_id not in exclusive:
                high = tier_max[entry['tier']]
                places = easiest(roll_maps(regulars, level, high))
                entry['roll'] = {'low': level, 'high': high, 'places': places[:PORTAL_MAPS], 'total': len(places)}
                if rolled[item_id][1] == 'set' and item.get('Type') == 'ShadowGear':
                    entry['roll']['elite'] = True
            if item_id in marks and item_id not in exclusive:
                entry['marks'] = marks[item_id]
        monsters_out = []
        for mob_id, rate, on in sorted(droppers.get(item_id, []), key=lambda d: -d[1]):
            mob = mobs[mob_id]
            places = easiest(on)
            monsters_out.append({'name': mob.get('Name', mob.get('AegisName')), 'level': mob.get('Level', 1),
                                 'chance': rate / 100, 'boss': bestiary.is_boss(mob),
                                 'places': places[:PORTAL_MAPS], 'total': len(places)})
        if monsters_out:
            entry['monsters'] = monsters_out
        if item_id in event_uniques:
            entry['event'] = {'text': EVENT_TEXT, 'places': easiest(xmas)}
        if item_id in CRAFTED:
            text, map_name = CRAFTED[item_id]
            entry['crafted'] = {'text': text, 'place': place(map_name)}
        entries.append(entry)

    JSON_OUT.write_text(json.dumps({'tiers': tier_names, 'items': entries}, ensure_ascii=False, indent=1) + '\n',
                        encoding='utf-8', newline='\n')
    write_npc(entries, tier_names)
    print('%d items written' % len(entries))


def where(p):
    details = [] if p['act'] is None else ['the Unmade' if p['act'] == 6 else 'Act %d' % p['act']]
    details += [] if p['power'] is None else ['power %d' % p['power']]
    return p['name'] + (' (%s)' % ', '.join(details) if details else '')


def game_lines(entry, tier_names):
    """The @hunt command's lines for one item."""
    if entry['kind'] == 'card':
        lines = ['Card']
    else:
        lines = ['Tier %d %s %s' % (entry['tier'], tier_names[entry['tier']],
                                     'unique' if entry['kind'] == 'unique' else 'set piece')]
    roll = entry.get('roll')
    if roll:
        high = 'and up' if roll['high'] >= 999 else 'to %d' % roll['high']
        who = 'Elites and bosses' if roll.get('elite') else 'Any monster'
        lines.append('%s of level %d %s.' % (who, roll['low'], high))
        if roll['places']:
            lines.append('Easiest: ' + ', '.join(where(p) for p in roll['places'][:GAME_MAPS]) + '.')
    for mob in entry.get('monsters', [])[:GAME_MONSTERS]:
        chance = ('%.2f' % mob['chance']).rstrip('0').rstrip('.')
        on = ('in ' + ', '.join(where(p) for p in mob['places'][:GAME_MAPS]) if mob['places']
              else 'not on any hunting map')
        lines.append('%s, %s%%, %s.' % (mob['name'], chance, on))
    if entry.get('event'):
        lines.append(entry['event']['text'] + '.')
    if entry.get('crafted'):
        lines.append(entry['crafted']['text'] + '.')
    if entry.get('marks'):
        lines.append('Also in the Cash Shop for %d Marks.' % entry['marks'])
    return lines


def quoted(text):
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


def write_npc(entries, tier_names):
    lines = ['//===== Hunt data ============================================',
             '//= Written by deploy/hunt/build.py: for the @hunt command (hunt.txt), every unique, set piece and card',
             "//= the planner knows, with a few lines on where it drops. Don't edit it; rerun the script.",
             '//============================================================', '',
             '-\tscript\tHunt Data\t-1,{', '\tend;', '', 'OnInit:',
             '\t// $@HuntItem holds the item IDs, $@HuntName$ their names, and $@Hunt_<item ID>$ the lines to show.']
    ids = [str(e['id']) for e in entries]
    lines.append('\tsetarray $@HuntItem, ' + ',\n\t\t'.join(', '.join(ids[i:i + 14]) for i in range(0, len(ids), 14))
                 + ';')
    lines.append('\tsetarray $@HuntName$,\n\t\t' + ',\n\t\t'.join(quoted(e['name']) for e in entries) + ';')
    for entry in entries:
        lines.append('\tsetarray $@Hunt_%d$,\n\t\t%s;'
                     % (entry['id'], ',\n\t\t'.join(quoted(t) for t in game_lines(entry, tier_names))))
    lines += ['\tend;', '}', '']
    NPC_OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
