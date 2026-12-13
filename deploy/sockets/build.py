"""Writes socketed versions of the loot's armor and of uniques and set items. The Artificer's Socket Shard turns a piece
into the next one, a slot at a time, and uniques and set items can also drop as one (F_RandomSlots in uniques.txt).

An item's slot count comes from its entry in the item database, so each extra slot needs an item of its own. For
every armor base in loot.txt's .Bases, this keeps the official one-slot version where there is one (Cotton Shirt [1]
is 2302) and otherwise writes a copy of the base with the slots changed, numbered from FIRST_ID:
- db/import/item_db.yml: the copies, between DB_START and DB_END;
- client-patch/SystemEN/itemInfo_C.lua: their client entries in tbl_custom, copied from the translation's;
- npc/custom/sockets.txt: each piece's next step, which crafting.txt reads through F_NextSocket.

A unique's or set item's copies are numbered from UNIQUE_COPY_FIRST by unique and slot count (61001 with 2 slots is
680012), so they keep their IDs as items are added; that constant's comment covers their earlier IDs. Each names the
item it was copied from as its Original, so the engine counts it as the original for sets and isequipped, and scripts
look the original up through originalitem. Their item database entries and client entries are copied from the
original's, between UNIQUE_DB_START and UNIQUE_DB_END and in tbl_custom.

deploy/uniques/build.py runs it, so a new or changed unique or set item gets its copies. Run it from anywhere after
changing the bases or MAX_SLOTS: python deploy/sockets/build.py
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from translation import translation_files  # noqa: E402

LOOT = ROOT / 'npc/custom/loot.txt'
EQUIP_DB = ROOT / 'db/pre-re/item_db_equip.yml'
ITEM_DB = ROOT / 'db/import/item_db.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
SOCKETS = ROOT / 'npc/custom/sockets.txt'
FIRST_ID = 65001
DB_START = '\n  # Socketed armor: '
DB_END = '\n  # End of socketed armor.\n'
INFO_START = '\t-- Socketed armor, written by deploy/sockets/build.py.\r\n'
INFO_END = '\t-- End of socketed armor.\r\n'
UNIQUES = range(61000, 63000)
# A socketed unique's ID is UNIQUE_COPY_FIRST + 10 * (unique - 61000) + slots, in a range the official client leaves
# free. Their first IDs, unique * 10 + slots, were official items' IDs and broke the client's EnchantList.lua; copies
# made under them stay in the item database as <AegisName>_S<slots>_Old, which the client sees as the new copy.
UNIQUE_COPY_FIRST = 680000
UNIQUE_DB_START = '\n  # Socketed uniques: '
UNIQUE_DB_END = '\n  # End of socketed uniques.\n'
UNIQUE_INFO_START = '\t-- Socketed uniques and set items, written by deploy/sockets/build.py.\r\n'
UNIQUE_INFO_END = '\t-- End of socketed uniques and set items.\r\n'
# The most slots a piece can reach, by where it's worn. Body armor and shields take the most cards, like Diablo 2's.
MAX_SLOTS = {'Armor': 3, 'Left_Hand': 3, 'Head_Top': 2, 'Head_Mid': 2, 'Head_Low': 2, 'Garment': 2, 'Shoes': 2,
             'Both_Accessory': 2, 'Left_Accessory': 2, 'Right_Accessory': 2}
MAX_WEAPON_SLOTS = 4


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
        most = max(MAX_SLOTS[location] for location in item['Locations'])
        steps = []
        for slots in range(item.get('Slots', 0) + 1, most + 1):
            official = equip.get(base + 1)
            if slots == 1 and official and official['Name'] == item['Name'] and official.get('Slots') == 1:
                steps.append((slots, base + 1, True))
            else:
                steps.append((slots, next_id, False))
                next_id += 1
        out.append((base, steps))
    return out


def unique_chains(custom):
    """[(unique, [(slots, id, False)...])] for each unique and set item, its steps from one more slot than it has."""
    out = []
    for item_id, item in custom.items():
        if item_id not in UNIQUES or item['Type'] not in ('Weapon', 'Armor'):
            continue
        most = MAX_WEAPON_SLOTS if item['Type'] == 'Weapon' else max(MAX_SLOTS[l] for l in item['Locations'])
        steps = [(slots, UNIQUE_COPY_FIRST + 10 * (item_id - UNIQUES.start) + slots, False)
                 for slots in range(item.get('Slots', 0) + 1, most + 1)]
        if steps:
            out.append((item_id, steps))
    return out


class Literal(str):
    pass


yaml.SafeDumper.add_representer(Literal, lambda dumper, s: dumper.represent_scalar('tag:yaml.org,2002:str', s,
                                                                                    style='|'))


def old_chains(chains):
    """<chains> with each copy's first ID, unique * 10 + slots, in place of its ID."""
    return [(base, [(slots, base * 10 + slots, official) for slots, _, official in steps]) for base, steps in chains]


def copies(items, chains, original, old=False):
    """The item database lines of each chain's copies, named <AegisName>_S<slots>, naming their base as their Original
    if <original>. If <old>, they're named <AegisName>_S<slots>_Old and show as <AegisName>_S<slots> in the client."""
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
                    item[key] = Literal(value) if key in ('Script', 'OnEquipScript', 'OnUnequipScript') else value
            name = '%s_S%d' % (items[base]['AegisName'], slots)
            head = {'Id': item_id, 'AegisName': name}
            if old:
                head.update(AegisName=name + '_Old', AliasName=name)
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
    out = ['', '  # Socketed uniques: uniques and set items with more slots, from the Socket Shard',
           '  # (npc/custom/sockets.txt) or a drop (F_RandomSlots in npc/custom/uniques.txt). Written by',
           '  # deploy/sockets/build.py; their client entries are in tbl_custom in itemInfo_C.lua.']
    out += copies(custom, chains, True)
    out += ['  # The same socketed uniques under their first IDs, kept for copies made under them (see',
            '  # UNIQUE_COPY_FIRST in deploy/sockets/build.py).']
    return '\n'.join(out + copies(custom, old_chains(chains), True, True)) + UNIQUE_DB_END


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


def item_info_block(official, built, equip):
    out = [INFO_START]
    for base, steps in built:
        entry = client_entry(official, base)
        if 'Gender' not in equip[base]:
            # The translation says "Female Only" or "Male Only" on some gear anyone can wear, such as the Wedding Veil.
            entry = re.sub(r'"Jobs:\^6666CC (?:Fe)?[Mm]ale Only",\s*"', '"Jobs:^6666CC ', entry)
        out += entry_copies(entry, base, steps)
    return ''.join(out) + INFO_END


def unique_info_block(info, chains):
    out = [UNIQUE_INFO_START]
    for base, steps in chains:
        out += entry_copies(client_entry(info, base), base, steps)
    return ''.join(out) + UNIQUE_INFO_END


def sockets_script(built, uniques):
    pairs = []
    for base, steps in built:
        previous = base
        for _, item_id, _ in steps:
            pairs.append((previous, item_id))
            previous = item_id
    # The Socket Shard turns a copy under its first ID (old_chains) into the new copy with one more slot.
    for (_, steps), (_, old_steps) in zip(uniques, old_chains(uniques)):
        pairs += [(old_id, item_id) for (_, old_id, _), (_, item_id, _) in zip(old_steps, steps[1:])]
    lines = ['//===== Sockets ==============================================',
             '//= Written by deploy/sockets/build.py; change that, not this file. The Socket Shard (crafting.txt) turns a',
             '//= piece of the loot\'s armor (loot.txt), or a unique or set item, into the version with one more slot:',
             '//= .From[i] into .To[i].',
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
              '// callfunc("F_NextSocket", <item>): the version of <item> with one more slot, or 0 if it has no room for',
              '// another or isn\'t the loot\'s armor or a unique or set item.',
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
    equip = {item['Id']: item for item in yaml.safe_load(EQUIP_DB.read_text(encoding='utf-8'))['Body']}
    built = chains(equip)
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']

    text = ITEM_DB.read_text(encoding='utf-8')
    custom = {item['Id']: item for item in yaml.safe_load(text)['Body']}
    uniques = unique_chains(custom)
    text = put_block(text, DB_START, DB_END, item_db_block(equip, built), len(text.rstrip('\n')))
    text = put_block(text, UNIQUE_DB_START, UNIQUE_DB_END, unique_db_block(custom, uniques), len(text.rstrip('\n')))
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    info = ITEM_INFO.read_bytes().decode('cp949')
    end = info.index('}\r\n\r\n-- Table for Official Overrides')
    info = put_block(info, INFO_START, INFO_END, item_info_block(official.decode('cp949'), built, equip), end)
    end = info.index('}\r\n\r\n-- Table for Official Overrides')
    info = put_block(info, UNIQUE_INFO_START, UNIQUE_INFO_END, unique_info_block(info, uniques), end)
    ITEM_INFO.write_bytes(info.encode('cp949'))

    SOCKETS.write_text(sockets_script(built + uniques, uniques), encoding='utf-8', newline='\n')
    new = sum(1 for _, steps in built for step in steps if not step[2])
    print('%d armor bases, %d socketed versions written (%d official ones used); %d uniques and set items, %d '
          'socketed versions' % (len(built), new, sum(len(steps) for _, steps in built) - new, len(uniques),
                                 sum(len(steps) for _, steps in uniques)))


if __name__ == '__main__':
    main()
