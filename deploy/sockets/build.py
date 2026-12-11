"""Writes socketed versions of the loot's armor, which the Artificer's Socket Shard turns a piece into one at a time.

An item's slot count comes from its entry in the item database, so each extra slot needs an item of its own. For
every armor base in loot.txt's .Bases, this keeps the official one-slot version where there is one (Cotton Shirt [1]
is 2302) and otherwise writes a copy of the base with the slots changed, numbered from FIRST_ID:
- db/import/item_db.yml: the copies, between DB_START and DB_END;
- client-patch/SystemEN/itemInfo_C.lua: their client entries in tbl_custom, copied from the translation's;
- npc/custom/sockets.txt: each piece's next step, which crafting.txt reads through F_NextSocket.

Run it from anywhere after changing the bases or MAX_SLOTS: python deploy/sockets/build.py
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
# The most slots a piece can reach, by where it's worn. Body armor and shields take the most cards, like Diablo 2's.
MAX_SLOTS = {'Armor': 3, 'Left_Hand': 3, 'Head_Top': 2, 'Head_Mid': 2, 'Head_Low': 2, 'Garment': 2, 'Shoes': 2,
             'Both_Accessory': 2, 'Left_Accessory': 2, 'Right_Accessory': 2}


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


class Literal(str):
    pass


yaml.SafeDumper.add_representer(Literal, lambda dumper, s: dumper.represent_scalar('tag:yaml.org,2002:str', s,
                                                                                    style='|'))


def item_db_block(equip, built):
    out = ['', '  # Socketed armor: the loot\'s armor bases with more slots, for the Socket Shard (npc/custom/sockets.txt).',
           '  # Written by deploy/sockets/build.py; their client entries are in tbl_custom in itemInfo_C.lua.']
    for base, steps in built:
        for slots, item_id, official in steps:
            if official:
                continue
            item = {}
            for key, value in equip[base].items():
                if key == 'Locations':
                    item['Slots'] = slots
                if key != 'Slots':
                    item[key] = Literal(value) if key == 'Script' else value
            item['Id'] = item_id
            item['AegisName'] = '%s_S%d' % (equip[base]['AegisName'], slots)
            item = {'Id': item.pop('Id'), 'AegisName': item.pop('AegisName'), **item}
            dumped = yaml.safe_dump([item], sort_keys=False, allow_unicode=True, width=1000)
            out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return '\n'.join(out) + DB_END


def item_info_block(official, built, equip):
    out = [INFO_START]
    for base, steps in built:
        entry = re.search(r'\n\t?\[%d\] = \{\r?\n.*?\r?\n\t\},' % base, official, re.S).group(0).strip('\r\n\t')
        entry = entry.replace('\r\n', '\n')
        if 'Gender' not in equip[base]:
            # The translation says "Female Only" or "Male Only" on some gear anyone can wear, such as the Wedding Veil.
            entry = re.sub(r'"Jobs:\^6666CC (?:Fe)?[Mm]ale Only",\s*"', '"Jobs:^6666CC ', entry)
        for slots, item_id, is_official in steps:
            if is_official:
                continue
            copy = re.sub(r'^\[%d\]' % base, '[%d]' % item_id, entry)
            copy, count = re.subn(r'slotCount = \d+', 'slotCount = %d' % slots, copy)
            assert count == 1
            out.append('\t' + copy.replace('\n', '\r\n') + '\r\n')
    return ''.join(out) + INFO_END


def sockets_script(built):
    pairs = []
    for base, steps in built:
        previous = base
        for _, item_id, _ in steps:
            pairs.append((previous, item_id))
            previous = item_id
    lines = ['//===== Sockets ==============================================',
             '//= Written by deploy/sockets/build.py; change that, not this file. The Socket Shard (crafting.txt) turns a',
             '//= piece of the loot\'s armor (loot.txt) into the version with one more slot: .From[i] into .To[i].',
             '//============================================================',
             '',
             '-\tscript\tSockets\t-1,{',
             'OnInit:']
    for name, column in (('.From', 0), ('.To', 1)):
        values = [str(pair[column]) for pair in pairs]
        rows = [', '.join(values[i:i + 16]) for i in range(0, len(values), 16)]
        lines.append('\tsetarray %s, %s;' % (name, (',\n\t\t').join(rows)))
    lines += ['\tfor (.@i = 0; .@i < getarraysize(.From); .@i++)', '\t\t.Next[.From[.@i]] = .To[.@i];', '\tend;', '}',
              '',
              '// callfunc("F_NextSocket", <item>): the version of <item> with one more slot, or 0 if it has no room for',
              '// another or isn\'t the loot\'s armor.',
              'function\tscript\tF_NextSocket\t{',
              '\treturn getelementofarray(getvariableofnpc(.Next, "Sockets"), getarg(0));',
              '}', '']
    return '\n'.join(lines)


def main():
    equip = {item['Id']: item for item in yaml.safe_load(EQUIP_DB.read_text(encoding='utf-8'))['Body']}
    built = chains(equip)
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']

    text = ITEM_DB.read_text(encoding='utf-8')
    if DB_START in text:
        text = text[:text.index(DB_START)] + text[text.index(DB_END) + len(DB_END):]
    text = text.rstrip('\n') + '\n' + item_db_block(equip, built)
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    info = ITEM_INFO.read_bytes().decode('cp949')
    if INFO_START in info:
        info = info[:info.index(INFO_START)] + info[info.index(INFO_END) + len(INFO_END):]
    end = info.index('}\r\n\r\n-- Table for Official Overrides')
    info = info[:end] + item_info_block(official.decode('cp949'), built, equip) + info[end:]
    ITEM_INFO.write_bytes(info.encode('cp949'))

    SOCKETS.write_text(sockets_script(built), encoding='utf-8', newline='\n')
    new = sum(1 for _, steps in built for step in steps if not step[2])
    print('%d armor bases, %d socketed versions written (%d official ones used)'
          % (len(built), new, sum(len(steps) for _, steps in built) - new))


if __name__ == '__main__':
    main()
