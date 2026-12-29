"""Writes socketed versions of the gear players can get. The Artisan's Socket Shard turns a piece into the next one, a
slot at a time, and uniques and set items can also drop as one (F_RandomSlots in uniques.txt).

An item's slot count comes from its entry in the item database, so each extra slot needs an item of its own. For
every armor base in loot.txt's .Bases, this keeps the official one-slot version where there is one (Cotton Shirt [1]
is 2302) and otherwise writes a copy of the base with the slots changed, numbered from FIRST_ID:
- db/import/item_db.yml: the copies, between DB_START and DB_END;
- client-patch/SystemEN/itemInfo_C.lua: their client entries in tbl_custom, copied from the translation's;
- npc/custom/sockets.txt: each piece's next step, which crafting.txt reads through F_NextSocket.

A unique's, set item's or Masterwork's copies are numbered from UNIQUE_COPY_FIRST by item and slot count (61001 with 2
slots is 680012, Masterwork 67000 with 1 is 740001), so they keep their IDs as items are added. Each names the item it
was copied from as its Original, so the engine counts it as the original for sets and isequipped, and scripts look the
original up through originalitem. Their item database entries and client entries are copied from the original's,
between UNIQUE_DB_START and UNIQUE_DB_END and in tbl_custom.

Every other weapon and piece of armor players can get (portal/src/obtainable.json) works the same way, between
GEAR_DB_START and GEAR_DB_END. gear.txt lists them, and a piece's place in it numbers its copies from GEAR_COPY_FIRST
(the first one's with 4 slots is 850004), so this only ever adds lines to it. Rerun this after deploy/obtainable/build.py
when new gear can be had, and then deploy/obtainable/build.py again for the copies.

deploy/uniques/build.py and deploy/masterwork/build.py run it, so a new or changed unique, set item or Masterwork gets
its copies. Run it from anywhere after
changing the bases or MAX_SLOTS: python deploy/sockets/build.py
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from translation import translation_files  # noqa: E402

LOOT = ROOT / 'npc/custom/loot.txt'
EQUIP_DB = ROOT / 'db/re/item_db_equip.yml'
ITEM_DB = ROOT / 'db/import/item_db.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
SOCKETS = ROOT / 'npc/custom/sockets.txt'
GEAR = ROOT / 'deploy/sockets/gear.txt'
OBTAINABLE = ROOT / 'portal/src/obtainable.json'
FIRST_ID = 65001
DB_START = '\n  # Socketed armor: '
DB_END = '\n  # End of socketed armor.\n'
INFO_START = '\t-- Socketed armor, written by deploy/sockets/build.py.\r\n'
INFO_END = '\t-- End of socketed armor.\r\n'
UNIQUES = range(61000, 63000)
MASTERWORKS = range(67000, 68000)  # the bases and their focused forms (deploy/masterwork/build.py checks them)
# A socketed copy's ID is UNIQUE_COPY_FIRST + 10 * (item - 61000) + slots, in a range the official client leaves free.
UNIQUE_COPY_FIRST = 680000
UNIQUE_DB_START = '\n  # Socketed uniques: '
UNIQUE_DB_END = '\n  # End of socketed uniques.\n'
UNIQUE_INFO_START = '\t-- Socketed uniques and set items, written by deploy/sockets/build.py.\r\n'
UNIQUE_INFO_END = '\t-- End of socketed uniques and set items.\r\n'
# A copy of gear.txt's nth piece, from 0, is GEAR_COPY_FIRST + 10 * n + slots, in another range the client leaves free.
GEAR_COPY_FIRST = 850000
GEAR_DB_START = '\n  # Socketed gear: '
GEAR_DB_END = '\n  # End of socketed gear.\n'
GEAR_INFO_START = '\t-- Socketed gear, written by deploy/sockets/build.py.\r\n'
GEAR_INFO_END = '\t-- End of socketed gear.\r\n'
# The most slots a piece can reach, by where it's worn. Body armor and shields take the most cards, like Diablo 2's.
MAX_SLOTS = {'Armor': 3, 'Left_Hand': 3, 'Head_Top': 2, 'Head_Mid': 2, 'Head_Low': 2, 'Garment': 2, 'Shoes': 2,
             'Both_Accessory': 2, 'Left_Accessory': 2, 'Right_Accessory': 2}
MAX_WEAPON_SLOTS = 4
# Gear the Socket Shard leaves alone: Temporal Boots have a ladder of their own, which opens their slot and knows them
# by their IDs (npc/custom/temporal_boots.txt), a Master's Quiver is bound to its character (npc/custom/armory.txt), and a
# gathering hat is known by its ID (npc/custom/gathering.txt).
UNSOCKETED = {2499, *range(22000, 22012), 60208, 60802}


def loot_bases():
    text = LOOT.read_text(encoding='utf-8')
    bases = re.search(r'setarray \.Bases,(.*?);', text, re.S).group(1)
    return [int(n) for n in re.findall(r'\b\d+\b', re.sub(r'//[^\n]*', '', bases))]


def chains(equip):
    """[(base, [(slots, id, official)...])] for each armor base, its steps from one more slot than it has."""
    out, next_id = [], FIRST_ID
    for base in loot_bases():
        item = equip[base]
        if item['Type'] != 'Armor':
            continue
        steps = []
        for slots in range(item.get('Slots', 0) + 1, most_slots(item) + 1):
            official = equip.get(base + 1)
            if slots == 1 and official and official['Name'] == item['Name'] and official.get('Slots') == 1:
                steps.append((slots, base + 1, True))
            else:
                steps.append((slots, next_id, False))
                next_id += 1
        out.append((base, steps))
    return out


def unique_chains(custom):
    """[(item, [(slots, id, False)...])] for each unique, set item and Masterwork, its steps from one more slot than it
    has."""
    out = []
    for item_id, item in custom.items():
        if (item_id not in UNIQUES and item_id not in MASTERWORKS) or item['Type'] not in ('Weapon', 'Armor'):
            continue
        steps = [(slots, UNIQUE_COPY_FIRST + 10 * (item_id - UNIQUES.start) + slots, False)
                 for slots in range(item.get('Slots', 0) + 1, most_slots(item) + 1)]
        if steps:
            out.append((item_id, steps))
    return out


def most_slots(item):
    """The most card slots an item can have, or 0 if it isn't a weapon or armor, like a costume."""
    kind = item.get('Type')   # db/import's changes to official items other than equipment have none
    if kind == 'Weapon':
        return MAX_WEAPON_SLOTS
    return max((MAX_SLOTS.get(place, 0) for place in item.get('Locations', {})), default=0) if kind == 'Armor' else 0


def all_items(equip, custom):
    """{item ID: item}: the official equipment with db/import's changes, as the map server merges them, and our own."""
    items = {}
    for table in (equip, custom):
        for item_id, item in table.items():
            merged = items.setdefault(item_id, {})
            for key, value in item.items():
                merged[key] = {**merged.get(key, {}), **value} if isinstance(value, dict) else value
    return items


def read_items():
    """The official equipment and db/import's items, each as {item ID: item}."""
    loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
    return [{item['Id']: item for item in yaml.load(path.read_text(encoding='utf-8'), loader)['Body']}
            for path in (EQUIP_DB, ITEM_DB)]


def listed_gear():
    """gear.txt's items, in order."""
    return [int(line) for line in GEAR.read_text(encoding='utf-8').split()]


def new_gear(items, listed, others):
    """The gear players can get that has room for more slots and is neither in <listed> nor in the chains <others>."""
    hidden = set(json.loads(OBTAINABLE.read_text(encoding='utf-8'))['hidden']['items'])
    skipped = UNSOCKETED | set(listed)
    skipped |= {item_id for base, steps in others for item_id in [base] + [step[1] for step in steps]}

    def fits(item_id, item):
        return (item_id not in skipped and item_id not in hidden and 'Original' not in item
                and item.get('Slots', 0) < most_slots(item)
                # Waystones are accessories nobody can wear.
                and item.get('Jobs') != {'All': False})
    return sorted(item_id for item_id, item in items.items() if fits(item_id, item))


def gear_chains(items, listed):
    """[(item, [(slots, id, False)...])] for each piece in <listed>, its steps from one more slot than it has."""
    return [(item_id, [(slots, GEAR_COPY_FIRST + 10 * n + slots, False)
                       for slots in range(items[item_id].get('Slots', 0) + 1, most_slots(items[item_id]) + 1)])
            for n, item_id in enumerate(listed)]


class Literal(str):
    pass


yaml.SafeDumper.add_representer(Literal, lambda dumper, s: dumper.represent_scalar('tag:yaml.org,2002:str', s,
                                                                                    style='|'))


def copies(items, chains, original):
    """The item database lines of each chain's copies, named <AegisName>_S<slots>, naming their base as their Original
    if <original>."""
    out = []
    for base, steps in chains:
        for slots, item_id, official in steps:
            if official:
                continue
            item = {}
            for key, value in items[base].items():
                if key == 'Locations':
                    item['Slots'] = slots
                if key != 'Slots':
                    item[key] = Literal(value) if key in ('Script', 'EquipScript', 'UnEquipScript') else value
            head = {'Id': item_id, 'AegisName': '%s_S%d' % (items[base]['AegisName'], slots)}
            if original:
                head['Original'] = items[base]['AegisName']
            item = {**head, **{key: value for key, value in item.items() if key not in ('Id', 'AegisName')}}
            dumped = yaml.safe_dump([item], sort_keys=False, allow_unicode=True, width=1000)
            out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return out


def item_db_block(equip, built):
    out = ['', '  # Socketed armor: the loot\'s armor bases with more slots, for the Socket Shard (npc/custom/sockets.txt).',
           '  # Written by deploy/sockets/build.py; their client entries are in tbl_custom in itemInfo_C.lua.']
    return '\n'.join(out + copies(equip, built, False)) + DB_END


def unique_db_block(custom, chains):
    out = ['', '  # Socketed uniques: uniques, set items and Masterworks with more slots, from the Socket Shard',
           '  # (npc/custom/sockets.txt) or, for uniques and set items, a drop (F_RandomSlots in npc/custom/uniques.txt).',
           '  # Written by deploy/sockets/build.py; their client entries are in tbl_custom in itemInfo_C.lua.']
    return '\n'.join(out + copies(custom, chains, True)) + UNIQUE_DB_END


def gear_db_block(items, chains):
    out = ['', '  # Socketed gear: the other gear players can get with more slots, from the Socket Shard',
           '  # (npc/custom/sockets.txt).',
           '  # Written by deploy/sockets/build.py; their client entries are in tbl_custom in itemInfo_C.lua.']
    return '\n'.join(out + copies(items, chains, True)) + GEAR_DB_END


def client_entry(source, item_id):
    """Item <item_id>'s entry in the client item info <source>, from its ID to its closing brace, with \\n line ends."""
    entry = re.search(r'\n\t?\[%d\] = \{\r?\n.*?\r?\n\t\},' % item_id, source, re.S).group(0)
    return entry.strip('\r\n\t').replace('\r\n', '\n')


def entry_copies(entry, base, steps):
    """Client entries for the copies in <steps>, copied from their base's <entry> with the slot count changed."""
    out = []
    for slots, item_id, is_official in steps:
        if is_official:
            continue
        copy = re.sub(r'^\[%d\]' % base, '[%d]' % item_id, entry)
        copy, count = re.subn(r'slotCount = \d+', 'slotCount = %d' % slots, copy)
        assert count == 1
        out.append('\t' + copy.replace('\n', '\r\n') + '\r\n')
    return out


def for_anyone(entry, item):
    """The client entry <entry> without "Female Only" or "Male Only" if anyone can wear <item>. The translation says it
    on some such gear, like the Wedding Veil."""
    return entry if 'Gender' in item else re.sub(r'"Jobs:\^6666CC (?:Fe)?[Mm]ale Only",\s*"', '"Jobs:^6666CC ', entry)


def item_info_block(official, built, equip):
    out = [INFO_START]
    for base, steps in built:
        out += entry_copies(for_anyone(client_entry(official, base), equip[base]), base, steps)
    return ''.join(out) + INFO_END


def unique_info_block(info, chains):
    out = [UNIQUE_INFO_START]
    for base, steps in chains:
        out += entry_copies(client_entry(info, base), base, steps)
    return ''.join(out) + UNIQUE_INFO_END


def gear_info_block(info, official, chains, items):
    """The copies' client entries, from ours in <info> or else the translation's."""
    out = [GEAR_INFO_START]
    for base, steps in chains:
        source = info if '\t[%d] = {' % base in info else official
        out += entry_copies(for_anyone(client_entry(source, base), items[base]), base, steps)
    return ''.join(out) + GEAR_INFO_END


def sockets_script(built):
    pairs = []
    for base, steps in built:
        previous = base
        for _, item_id, _ in steps:
            pairs.append((previous, item_id))
            previous = item_id
    lines = ['//===== Sockets ==============================================',
             '//= Written by deploy/sockets/build.py; change that, not this file. The Socket Shard (crafting.txt) turns a',
             '//= piece of gear into the version with one more slot: .From[i] into .To[i].',
             '//============================================================',
             '',
             '-\tscript\tSockets\t-1,{',
             'OnInit:']
    for name, column in (('.From', 0), ('.To', 1)):
        values = [str(pair[column]) for pair in pairs]
        rows = [', '.join(values[i:i + 16]) for i in range(0, len(values), 16)]
        lines.append('\tsetarray %s, %s;' % (name, (',\n\t\t').join(rows)))
    # Over a thousand steps is more loop jumps than one script run allows.
    lines += ['\tfreeloop(1);', '\tfor (.@i = 0; .@i < getarraysize(.From); .@i++)', '\t\t.Next[.From[.@i]] = .To[.@i];',
              '\tend;', '}',
              '',
              '// callfunc("F_NextSocket", <item>): the version of <item> with one more slot, or 0 if it can\'t take',
              '// another.',
              'function\tscript\tF_NextSocket\t{',
              '\treturn getelementofarray(getvariableofnpc(.Next, "Sockets"), getarg(0));',
              '}', '']
    return '\n'.join(lines)


def put_block(text, start, end, block, at):
    """<text> with its block from <start> to <end> replaced by <block>, or <block> put at index <at> if it has none.
    A Lua entry ending just before the block gets the comma it needs."""
    if start in text:
        at, after = text.index(start), text.index(end) + len(end)
    else:
        after = at
    if text[:at].endswith('\t}\r\n'):
        # The entry before the block was the Lua table's last, so it has no comma for the block to follow.
        text, at, after = text[:at - 2] + ',' + text[at - 2:], at + 1, after + 1
    return text[:at] + block + text[after:]


def main():
    equip, custom = read_items()
    built = chains(equip)
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']

    text = ITEM_DB.read_text(encoding='utf-8')
    uniques = unique_chains(custom)
    items = all_items(equip, custom)
    listed = listed_gear()
    listed += new_gear(items, listed, built + uniques)
    GEAR.write_text(''.join('%d\n' % item_id for item_id in listed), encoding='utf-8', newline='\n')
    gear = gear_chains(items, listed)
    text = put_block(text, DB_START, DB_END, item_db_block(equip, built), len(text.rstrip('\n')))
    text = put_block(text, UNIQUE_DB_START, UNIQUE_DB_END, unique_db_block(custom, uniques), len(text.rstrip('\n')))
    text = put_block(text, GEAR_DB_START, GEAR_DB_END, gear_db_block(items, gear), len(text.rstrip('\n')))
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    info = ITEM_INFO.read_bytes().decode('cp949')
    end = info.index('}\r\n\r\n-- Table for Official Overrides')
    official = official.decode('cp949', 'replace')
    info = put_block(info, INFO_START, INFO_END, item_info_block(official, built, equip), end)
    end = info.index('}\r\n\r\n-- Table for Official Overrides')
    info = put_block(info, UNIQUE_INFO_START, UNIQUE_INFO_END, unique_info_block(info, uniques), end)
    end = info.index('}\r\n\r\n-- Table for Official Overrides')
    info = put_block(info, GEAR_INFO_START, GEAR_INFO_END, gear_info_block(info, official, gear, items), end)
    ITEM_INFO.write_bytes(info.encode('cp949'))

    SOCKETS.write_text(sockets_script(built + uniques + gear), encoding='utf-8', newline='\n')
    new = sum(1 for _, steps in built for step in steps if not step[2])
    print('%d armor bases, %d socketed versions written (%d official ones used); %d uniques, set items and '
          'Masterworks, %d socketed versions; %d other pieces, %d socketed versions'
          % (len(built), new, sum(len(steps) for _, steps in built) - new, len(uniques),
             sum(len(steps) for _, steps in uniques), len(gear), sum(len(steps) for _, steps in gear)))


if __name__ == '__main__':
    main()
