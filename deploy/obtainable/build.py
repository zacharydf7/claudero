"""Writes portal/src/obtainable.json for the portal's database (#120): the monsters and items players can't come across,
which search leaves out, and the ones only a calendar event brings, which show whether it's running.

A monster can be met when it spawns somewhere (database.json's maps, which include the instances' bosses), a Memory
Instance's script spawns it, or it's one of this server's own (IDs from CUSTOM_MONSTERS), which scripts spawn in
Ventures, side quests and events, except those still waiting for their dungeon (UNOPENED) and those that are only how an
NPC or a thing looks (looks). An item can be had when:
- a monster that can be met drops it, or drops it to players on a quest (database.json);
- items.json names a source for it: quests, shops, crafting, the Hatter, the extra loot every kill rolls and so on;
- a script npc/scripts_custom.conf loads gives it by number (getitem, makeitem and the like), or names one of this
  server's own items (IDs from CUSTOM_ITEMS) anywhere, which covers random rewards items.json leaves out; the tables in
  DATA_TABLES are left out of that, since they name items whatever gives them (sockets.txt names the old copies nothing
  gives any more, the uniques' rolls and power list every unique and mythic, area_power.txt's power table holds numbers that
  can match an item's ID, and lockers.txt lists the kinds of item Quick Stash sorts by);
- it's gear every kill can roll (loot.txt's .Bases, which the Gambler and side quests also give), or a charm (loot.txt
  numbers them from .CharmFirst, ten a tier for each of .CharmMinLevel's tiers, .CharmSlots of each);
- every new character starts with it (start_items in deploy/render-config.sh);
- the Socket Shard turns an item that can be had into it (sockets.txt's .From and .To), a box that can be had holds
  it (the item groups its script opens), or it's the foil of a card that can be had (a card naming that card as its
  Original, deploy/foils/build.py), which any card can drop as.

An entry belongs to an event when everything that brings it does: monsters whose every map is one of the event's
(its maps' prefix in deploy/acts/build.py's EVENTS), and items only those monsters, the event's script and the event's
place (EVENT_PLACES) give.

Rerun it after deploy/database/build.py, deploy/items/build.py or deploy/acts/build.py, or after changing a script that
gives items, from anywhere: python deploy/obtainable/build.py
"""
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'portal/src'
JSON_OUT = SRC / 'obtainable.json'
CUSTOM_MONSTERS = 30000
UNOPENED = range(31820, 31840)   # Gloamhaven Manor's (#269); nothing spawns them yet
CUSTOM_ITEMS = 60000
# The town each event's NPCs stand in, as items.json writes it in a row's `where`.
EVENT_PLACES = {'christmas': 'Lutie'}
EVERY_CAMP = 'Every camp'
RENDER_CONFIG = ROOT / 'deploy/render-config.sh'
GIVES = re.compile(r'\b(?:getitem[23]?|makeitem[234]?|rentitem2?|getnameditem)\s*\(?\s*(\d+)\s*,')
NUMBER = re.compile(r'\b(\d{5,6})\b')
SPAWNS = re.compile(r'\b(?:area)?monster\b[^;"]*"[^"]*",(\d+|"\w+"),')
OPENS = re.compile(r'\bget(?:rand)?groupitem\s*\(?\s*(IG_\w+)')
# Scripts that list items as data, not as rewards.
DATA_TABLES = {'sockets.txt', 'uniques.txt', 'power.txt', 'area_power.txt', 'hunt_data.txt', 'tombs.txt', 'loot_filter.txt',
               'lockers.txt'}
GROUP_DBS = ['db/re/item_group_db.yml', 'db/import/item_group_db.yml']
NORMAL = ''


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The hunt planner's builder, for its item table, YAML loader and loaded scripts
hunt = _module('hunt_build', 'deploy/hunt/build.py')
# The Acts and Events builder, for each event's maps
acts = _module('acts_build', 'deploy/acts/build.py')


def load(name):
    return json.loads((SRC / name).read_text(encoding='utf-8'))


def array(text, name):
    """The numbers of `setarray .<name>, ...;` in a script."""
    found = re.search(r'setarray \.%s,(.*?);' % re.escape(name), text, re.S)
    return [int(n) for n in re.findall(r'\d+', re.sub(r'//[^\n]*', '', found[1]))]


def groups(by_aegis):
    """{group name: the item IDs any of its subgroups can give}, the import file (which may have no Body) adding to the
    official one."""
    found = defaultdict(set)
    for db in GROUP_DBS:
        for group in yaml.safe_load((ROOT / db).read_text(encoding='utf-8')).get('Body') or []:
            for sub in group.get('SubGroups') or []:
                found['IG_' + group['Group']].update(by_aegis[e['Item']] for e in sub.get('List') or []
                                                     if e.get('Item') in by_aegis)
    return found


def memory_monsters():
    """The monsters the Memory Instances' official scripts spawn, by number or by AegisName, and the last bosses."""
    by_name = {f'"{monster["AegisName"]}"': monster['Id'] for monster in hunt.load('db/re/mob_db.yml')}
    text = (ROOT / 'npc/custom/memory_instances.txt').read_text(encoding='utf-8')
    names = re.findall(r'"([^"]+)"', re.search(r'setarray \$@MemName\$, ([^;]+);', text)[1])
    found = set(hunt.INSTANCE_MOBS)
    for path in hunt.bestiary.loaded_files('npc/re/scripts_main.conf', set()):
        if '/instances/' in path:
            script = (ROOT / path).read_text(encoding='utf-8', errors='replace')
            # The Water Garden's normal mode, which nothing opens, spawns other monsters than its hard one.
            script = re.sub(r"if \('mode == 0\) \{.*?\n\t\}", '', script, flags=re.S)
            if any(f'"{name}"' in script for name in names):
                found |= {by_name[n] if n in by_name else int(n) for n in SPAWNS.findall(script)}
    return found


def looks():
    """The IDs of the monsters that are only how an NPC or a thing looks: their entries have no element and no HP."""
    return {mob['Id'] for mob in hunt.load('db/import/mob_db.yml') if 'Element' not in mob and 'Hp' not in mob}


def render():
    """obtainable.json's text."""
    db, sources = load('database.json'), load('items.json')['sources']
    items, by_aegis = hunt.item_table()
    known = {item['id'] for item in db['items']}
    prefixes = {key: event['maps'] for key, event in acts.EVENTS.items()}

    # {monster ID: the events it belongs to, or NORMAL} for every monster players can meet.
    met = {}
    memories, only_looks = memory_monsters(), looks()
    for monster in db['monsters']:
        maps = {name for name, _ in monster['maps']}
        if maps or monster['id'] in memories or (monster['id'] >= CUSTOM_MONSTERS
                and monster['id'] not in only_looks and monster['id'] not in UNOPENED):
            met[monster['id']] = {key for key, prefix in prefixes.items()
                                  if maps and all(name.startswith(prefix) for name in maps)} or {NORMAL}

    had = defaultdict(set)   # {item ID: the events that bring it, or NORMAL}
    for monster in db['monsters']:
        for drop in monster['drops'] if monster['id'] in met else []:
            had[drop[0]] |= met[monster['id']]
    for item in db['items']:
        for mob, _, _ in item.get('questDrops', []):
            if mob in met:
                had[item['id']] |= met[mob]
    for item_id, rows in sources.items():
        for row in rows:
            had[int(item_id)].add(next((key for key, place in EVENT_PLACES.items()
                                        if place in row['where'] and not row['where'].startswith(EVERY_CAMP)), NORMAL))
    for path in hunt.bestiary.loaded_files('npc/scripts_custom.conf', set()):
        if Path(path).name in DATA_TABLES:
            continue
        text = (ROOT / path).read_text(encoding='utf-8', errors='replace')
        text = re.sub(r'setarray \.Path, [^;]+;', '', text)  # the walking fire's cells, packed like item IDs
        tag = Path(path).stem if Path(path).stem in prefixes else NORMAL
        # Official IDs of six digits that end in four zeros are amounts of EXP or zeny here.
        own = {n for n in map(int, NUMBER.findall(text)) if n >= CUSTOM_ITEMS and (n < 100000 or n % 10000)}
        for found in {int(n) for n in GIVES.findall(text)} | own:
            if found in known:
                had[found].add(tag)
    loot = (ROOT / 'npc/custom/loot.txt').read_text(encoding='utf-8')
    first, slots = (int(re.search(r'\.%s = (\d+);' % name, loot)[1]) for name in ('CharmFirst', 'CharmSlots'))
    charms = [first + tier * 10 + slot for tier in range(len(array(loot, 'CharmMinLevel'))) for slot in range(slots)]
    starting = re.search(r'^start_items: (\S+)', RENDER_CONFIG.read_text(encoding='utf-8'), re.M)[1]
    for item_id in charms + array(loot, 'Bases') + [int(entry.split(',')[0]) for entry in starting.split(':')]:
        if item_id in known:
            had[item_id].add(NORMAL)

    # What else an item leads to: its next socket, what a box holds, and a card's foil.
    leads = defaultdict(set)
    sockets = (ROOT / 'npc/custom/sockets.txt').read_text(encoding='utf-8')
    for before, after in zip(array(sockets, 'From'), array(sockets, 'To')):
        leads[before].add(after)
    contents = groups(by_aegis)
    for item_id, item in items.items():
        for group in OPENS.findall(item.get('Script') or ''):
            leads[item_id] |= contents.get(group, set())
        if item.get('Type') == 'Card' and 'Original' in item:
            leads[by_aegis[item['Original']]].add(item_id)
    queue = list(had)
    while queue:
        item_id = queue.pop()
        for after in leads.get(item_id, ()):
            if after in known and not had[item_id] <= had[after]:
                had[after] |= had[item_id]
                queue.append(after)

    on_event = {key: {'monsters': sorted(m for m, tags in met.items() if tags == {key}),
                      'items': sorted(i for i, tags in had.items() if tags == {key} and i in known)}
                for key in prefixes}
    out = {'hidden': {'monsters': sorted(m['id'] for m in db['monsters'] if m['id'] not in met),
                      'items': sorted(known - {i for i, tags in had.items() if tags})},
           'events': on_event}
    return json.dumps(out, separators=(',', ':')) + '\n'


def main():
    text = render()
    JSON_OUT.write_text(text, encoding='utf-8', newline='\n')
    out, db = json.loads(text), load('database.json')
    print('hidden: %d of %d monsters, %d of %d items; %s' % (
        len(out['hidden']['monsters']), len(db['monsters']), len(out['hidden']['items']), len(db['items']),
        ', '.join('%s: %d monsters, %d items' % (k, len(v['monsters']), len(v['items']))
                  for k, v in out['events'].items())))


if __name__ == '__main__':
    main()
