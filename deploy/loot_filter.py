"""Writes npc/custom/loot_filter.txt, what @lootfilter knows of the loot that isn't gear (#249):
- $@LootGroup, by item: everything monsters drop that players can come across (obtainable.json) and it can filter, with
  its group. Materials and consumables can be filtered together or one by one. The rest, such as crafting shards,
  Health Potions, valuables, boxes, a boss's trophies and anything worth SPECIAL_PRICE or more, only by name, so nobody
  loses them to a setting about something else. $@LootItem lists the same items, and $@LootUnsold has the ones shops
  don't buy.
- $@QuestItem, by quest: what each quest asks for, which @lootfilter never hides or sells while the quest is open. A
  quest asks for an item that its quest log entry or its "?" marker names, or that its monsters drop for it.
Treasure keys aren't in the list, and neither are cards, so nothing filters them.

The items' IDs go to portal/src/lootFilter.json too, for the Loot filters pages.

Rerun it after deploy/obtainable/build.py, or after changing what monsters drop or what a quest asks for, from anywhere:
python deploy/loot_filter.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))
from mobs import update  # noqa: E402

OUT = ROOT / 'npc/custom/loot_filter.txt'
JSON_OUT = ROOT / 'portal/src/lootFilter.json'

_spec = importlib.util.spec_from_file_location('acts_build', ROOT / 'deploy/acts/build.py')
acts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(acts)

MATERIAL, CONSUMABLE, BY_NAME = 1, 2, 3
TYPES = {'Etc': MATERIAL, 'Healing': CONSUMABLE, 'DelayConsume': CONSUMABLE, 'Ammo': CONSUMABLE, 'Usable': BY_NAME}
# The shop price from which an item is only filtered by name.
SPECIAL_PRICE = 3000
# Oridecon and Elunium
ORES = {984, 985}
# Bronze, Silver and Gold Keys, and the zeny that kills pay
NEVER = {60000, 60022, 60023, 60024}
# Soul catalysts by race and by element, and the two that Glassfall added (loot.txt)
CATALYSTS = {*range(60186, 60206), 60406, 60407}
# How many items each quest has room for in $@QuestItem: QUEST_ITEM_MOST in src/map/pc.cpp.
QUEST_ITEM_MOST = 8


def load(name):
    """The entries of the server's <name> tables, Renewal's then our own, by id."""
    found = {}
    for path in (*sorted((ROOT / 'db/re').glob(f'{name}*.yml')), ROOT / 'db/import' / f'{name}.yml'):
        for entry in yaml.load(path.read_text(encoding='utf-8'), Loader=yaml.CSafeLoader).get('Body') or []:
            update(found.setdefault(entry['Id'], {}), entry)
    return found


def price(item):
    """An item's shop price: twice what it sells for, if it only has that."""
    return item.get('Buy', 2 * item.get('Sell', 0))


def sells(item):
    """Whether shops buy an item."""
    return item.get('Sell', item.get('Buy', 0) // 2) > 0 and not item.get('Trade', {}).get('NoSell')


def extras():
    """The items loot.txt drops on top of the monsters' own."""
    text = (ROOT / 'npc/custom/loot.txt').read_text(encoding='utf-8')
    listed = [re.search(rf'setarray \.{name},([ \d,]+);', text)[1]
              for name in ('Supplies', 'RefineStones', 'BandStones', 'Treasures', 'GrandTreasures')]
    listed.append(re.search(r'\.SealItem = (\d+);', text)[1])
    album = (ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
    listed.append(re.search(r'setarray \$@AlbBook, (\d+)', album)[1])
    return {int(n) for numbers in listed for n in re.findall(r'\d+', numbers)} | CATALYSTS


def groups(items, mobs):
    """Each item @lootfilter can filter, with its group, by id."""
    ids = {item['AegisName']: item_id for item_id, item in items.items()}
    droppers = {}
    for mob in mobs.values():
        for drop in mob.get('Drops') or []:
            if drop['Item'] in ids:
                droppers.setdefault(ids[drop['Item']], []).append(mob)
    more = extras()
    unseen = json.loads((ROOT / 'portal/src/obtainable.json').read_text(encoding='utf-8'))['hidden']['items']
    found = {}
    for item_id in sorted((droppers.keys() | more) - NEVER - set(unseen)):
        item = items.get(item_id)
        group = TYPES.get(item.get('Type', 'Etc')) if item else None
        if not group:
            continue
        trophy = all(mob.get('Class') == 'Boss' for mob in droppers.get(item_id, []))
        special = item_id in more or item_id in ORES or not 0 < price(item) < SPECIAL_PRICE or trophy
        found[item_id] = BY_NAME if special else group
    return found


def quest_items(items, grouped):
    """What each quest asks for of the items @lootfilter can filter, by quest."""
    ids = {item['AegisName']: item_id for item_id, item in items.items()}
    names = {item_id: re.compile(rf'(?<!\w){re.escape(items[item_id]["Name"])}(?:s|es)?(?!\w)') for item_id in grouped}
    text = acts.lua_quests()
    quests = yaml.load((ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']
    scripts = acts.script_npcs(sorted(path.name for path in (ROOT / 'npc/custom').glob('*.txt')))
    found = {}
    for quest in quests:
        description = text.get(quest['Id'], ('', ''))[0]
        named = [(match.start(), match.end(), item_id) for item_id, name in names.items()
                 for match in name.finditer(description)]
        # "Large Health Potion" doesn't name a Health Potion too.
        wanted = [item_id for start, end, item_id in sorted(named)
                  if not any(s <= start and end <= e and e - s > end - start for s, e, _ in named)]
        wanted += [item_id for item_id, _ in acts.fetch_items(scripts, quest['Id'])]
        wanted += [ids[drop['Item']] for drop in quest.get('Drops') or []]
        wanted = [item_id for item_id in dict.fromkeys(wanted) if item_id in grouped]
        if len(wanted) > QUEST_ITEM_MOST:
            raise SystemExit(f'Quest {quest["Id"]} asks for more than {QUEST_ITEM_MOST} items: raise QUEST_ITEM_MOST.')
        if wanted:
            found[quest['Id']] = wanted
    return found


def render():
    """loot_filter.txt's and lootFilter.json's text, as the databases and scripts make them now."""
    items = load('item_db')
    grouped = groups(items, load('mob_db'))
    lines = ['//===== Loot filter data ======================================',
             '//= Written by deploy/loot_filter.py for @lootfilter (commands.txt, and pc_lootitem in src/map/pc.cpp): the',
             "//= loot it can filter that isn't gear, and what each quest asks for. Don't edit it; rerun the script.",
             '//============================================================', '',
             '-\tscript\tLoot Filter Data\t-1,{', '\tend;', '', 'OnInit:',
             '\t// $@LootGroup, by item: 1 for materials, 2 for consumables and 3 for what is only filtered by name.']
    # Runs of consecutive items, as far as the line length allows
    ordered = sorted(grouped)
    start = 0
    for i in range(1, len(ordered) + 1):
        if i == len(ordered) or ordered[i] != ordered[i - 1] + 1 or i - start == 30:
            lines.append(f'\tsetarray $@LootGroup[{ordered[start]}], '
                         + ', '.join(str(grouped[item_id]) for item_id in ordered[start:i]) + ';')
            start = i
    unsold = [item_id for item_id in ordered if not sells(items[item_id])]
    lines.append("\t// $@LootItem: the same items, one after the other. $@LootUnsold, by item: 1 when shops don't buy it.")
    lines += [f'\tsetarray $@LootItem[{i}], ' + ', '.join(map(str, ordered[i:i + 13])) + ';'
              for i in range(0, len(ordered), 13)]
    lines += [f'\t$@LootUnsold[{item_id}] = 1;' for item_id in unsold]
    lines.append(f"\t// $@QuestItem, by quest times {QUEST_ITEM_MOST}: what the quest asks for.")
    for quest, wanted in sorted(quest_items(items, grouped).items()):
        lines.append(f'\tsetarray $@QuestItem[{quest * QUEST_ITEM_MOST}], ' + ', '.join(map(str, wanted)) + ';')
    lines += ['\tend;', '}', '']
    return '\n'.join(lines), json.dumps({'items': ordered, 'unsold': unsold}, separators=(',', ':')) + '\n'


def main():
    script, data = render()
    OUT.write_text(script, encoding='utf-8', newline='\r\n')
    JSON_OUT.write_text(data, encoding='utf-8')


if __name__ == '__main__':
    main()
