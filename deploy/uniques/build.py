"""Writes the skill uniques in deploy/uniques/spec.py into the game:
- db/import/item_db.yml: their entries, between DB_START and DB_END, after the hand-written uniques;
- client-patch/SystemEN/itemInfo_C.lua: their client entries, between INFO_START and INFO_END, with the base's lines
  from "Class:" on copied from the translation's;
- npc/custom/uniques.txt: their rolled bonuses (.Rolls$), on-kill code, F_UniqueEvent cases and timer labels, each
  between "<what> written by deploy/uniques/build.py" and "End of <what>" comments;
- npc/custom/loot.txt: their IDs and minimum monster levels at the end of .Uniques and .UniqueMinLevel;
- db/import/item_cash.yml: each in the Cash Shop's weapon, armor or accessory tab, among the items of its price;
- UNIQUES.md: the skills each class can build around and the uniques that support them.

Rerunning it replaces what it wrote before. Run it from anywhere after changing the spec:
python deploy/uniques/build.py
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
sys.path.insert(0, str(ROOT / 'deploy/uniques'))
from translation import translation_files  # noqa: E402
from spec import HAND_WRITTEN, TARGETS, UNIQUES  # noqa: E402

EQUIP_DB = ROOT / 'db/pre-re/item_db_equip.yml'
SKILL_DB = ROOT / 'db/pre-re/skill_db.yml'
ITEM_DB = ROOT / 'db/import/item_db.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
UNIQUES_NPC = ROOT / 'npc/custom/uniques.txt'
LOOT = ROOT / 'npc/custom/loot.txt'
CASH = ROOT / 'db/import/item_cash.yml'
DOC = ROOT / 'UNIQUES.md'

DB_START = '\n  # Skill uniques, written by deploy/uniques/build.py from deploy/uniques/spec.py.\n'
DB_END = '  # End of skill uniques.\n'
DB_BEFORE = '\n  # Sets: pieces with small bonuses of their own'
INFO_START = '\t-- Skill uniques, written by deploy/uniques/build.py.\r\n'
INFO_END = '\t-- End of skill uniques.\r\n'
INFO_BEFORE = '\t[62001] = {\r\n'
U, E = '^C47A00', '^000000'

# Random options (db/import/item_randomopt_db.yml) as description lines.
OPTIONS = {1: 'Max HP +%s', 2: 'Max SP +%s', 3: 'STR +%s', 4: 'AGI +%s', 5: 'VIT +%s', 6: 'INT +%s', 7: 'DEX +%s',
           8: 'LUK +%s', 9: 'Max HP +%s%%', 10: 'Max SP +%s%%', 11: 'Natural HP recovery +%s%%',
           12: 'SP recovery +%s%%', 13: 'ATK +%s%%', 14: 'MATK +%s%%', 16: 'ASPD +%s%%', 17: 'ATK +%s', 18: 'HIT +%s',
           19: 'MATK +%s', 20: 'DEF +%s', 21: 'MDEF +%s', 22: 'FLEE +%s', 23: 'Perfect Dodge +%s', 24: 'Critical +%s',
           158: 'Damage against medium monsters +%s%%', 159: 'Damage against large monsters +%s%%',
           164: 'Critical damage +%s%%', 166: 'Ranged physical damage +%s%%', 168: 'Healing skills +%s%%',
           170: 'Cast time -%s%%', 220: 'Melee physical damage taken -%s%%', 222: 'Water magic damage +%s%%',
           242: 'Experience from monsters +%s%%', 243: 'Zeny Find +%s%%', 244: 'Item Find +%s%%'}

# A base item's own bonuses, which its unique keeps, as description lines.
BASE_TEXT = [
    (r'bonus b(Str|Agi|Vit|Int|Dex|Luk),(\d+);', lambda m: '%s +%s' % (m[1].upper(), m[2])),
    (r'bonus bMatkRate,(\d+);', lambda m: 'MATK +%s%%' % m[1]),
    (r'bonus bMaxHP,(\d+);', lambda m: 'Max HP +%s' % m[1]),
    (r'bonus bMaxSP,(\d+);', lambda m: 'Max SP +%s' % m[1]),
    (r'bonus bMdef,(\d+);', lambda m: 'MDEF +%s' % m[1]),
    (r'bonus bDef,(\d+);', lambda m: 'DEF +%s' % m[1]),
    (r'bonus bAtkEle,Ele_(\w+);', lambda m: 'Attacks are %s element' % m[1]),
    (r'bonus bLongAtkRate,(\d+);', lambda m: 'Ranged physical damage +%s%%' % m[1]),
    (r'bonus bSplashRange,(\d+);', lambda m: 'Normal attacks splash %s cell around the target' % m[1]),
    (r'bonus bHit,(\d+);', lambda m: 'HIT +%s' % m[1]),
    (r'bonus bCritical,(\d+);', lambda m: 'Critical +%s' % m[1]),
    (r'bonus bUnbreakableWeapon;', lambda m: 'Indestructible'),
    (r'bonus2 bAddEff,Eff_(\w+),(\d+);', lambda m: '%d%% chance to cause %s when attacking'
     % (int(m[2]) // 100, m[1].lower())),
]
# Description lines of the base worth keeping, by their label.
STAT_LINES = ('Class:', 'Attack:', 'Defense:', 'Position:', 'Weight:', 'Weapon Level:')


def aegis(name):
    return re.sub(r'\W', '', name.replace(' ', '_').replace('-', '_'))


def price(level):
    """Marks in the Cash Shop, like the hand-written uniques: 100, and 5 more for each level past 10."""
    return max(100, 100 + 5 * (level - 10))


def event_call(item_id, arg):
    return '"{ callfunc \\"F_UniqueEvent\\",%d%s; }"' % (item_id, ',' + arg if arg else '')


def script_lines(u, base):
    lines = [line for line in base.get('Script', '').splitlines() if line.strip()]
    for _, script in u.effects:
        if script:
            lines += re.sub(r'\bEVENT(?::(\d+))?', lambda m: event_call(u.id, m[1]), script).split('\n')
    assert ('F_UniqueEvent' in '\n'.join(lines)) == bool(u.event), '%s: EVENT and event go together' % u.name
    return lines


class Literal(str):
    pass


yaml.SafeDumper.add_representer(Literal, lambda dumper, s: dumper.represent_scalar('tag:yaml.org,2002:str', s,
                                                                                    style='|'))


def item_db_block(equip):
    out = []
    for u in UNIQUES:
        base = equip[u.base]
        item = {'Id': u.id, 'AegisName': aegis(u.name), 'Name': u.name}
        for key, value in base.items():
            if key not in ('Id', 'AegisName', 'Name', 'Script', 'Flags', 'EquipLevelMin'):
                item[key] = value
        item['EquipLevelMin'] = u.level
        item['Flags'] = {'DropEffect': 'RED_PILLAR'}
        item['Script'] = Literal('\n'.join(script_lines(u, base)) + '\n')
        item['OnEquipScript'] = Literal('deltimer "Uniques::OnRollEquipped";\naddtimer 1, "Uniques::OnRollEquipped";\n')
        dumped = yaml.safe_dump([item], sort_keys=False, allow_unicode=True, width=1000)
        out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return DB_START + '\n'.join(out) + '\n' + DB_END


def base_text(u, base):
    lines = []
    for statement in (s.strip() for s in base.get('Script', '').splitlines() if s.strip()):
        for pattern, text in BASE_TEXT:
            m = re.fullmatch(pattern, statement)
            if m:
                lines.append(text(m))
                break
        else:
            sys.exit("%s: can't describe its base's bonus %s" % (u.name, statement))
    return lines


def lua_string(text):
    assert '"' not in text and '\\' not in text, text
    return '"%s"' % text


def item_info_block(official):
    out = []
    for u in UNIQUES:
        entry = re.search(r'\n\t?\[%d\] = \{\r?\n(.*?)\r?\n\t\},' % u.base, official, re.S).group(1)
        get = lambda key: re.search(r'\t%s = ("[^"]*"|\d+)' % key, entry).group(1)
        description = re.search(r'identifiedDescriptionName = \{(.*?)\}', entry.split('\tidentifiedDisplayName')[1],
                                re.S).group(1)
        stats = [line.strip().rstrip(',').strip('"') for line in description.splitlines() if line.strip()]
        stats = [line for line in stats if line.startswith(STAT_LINES)]
        jobs = [line for line in description.splitlines() if line.strip().startswith('"Jobs:')]
        lines = [U + 'Unique' + E, u.flavor]
        lines += [U + text + E for text, _ in u.effects if text]
        lines += [U + OPTIONS[option] % ('%d~%d' % (low, high)) + E for option, low, high in u.rolls]
        lines += base_text(u, equip_db()[u.base]) + stats + ['Level Requirement:^009900 %d^000000' % u.level]
        lines += [line.strip().rstrip(',').strip('"') for line in jobs]
        kind = get('unidentifiedDisplayName').strip('"')
        out += ['\t[%d] = {' % u.id,
                '\t\tunidentifiedDisplayName = "Unique %s",' % kind,
                '\t\tunidentifiedResourceName = %s,' % get('unidentifiedResourceName'),
                '\t\tunidentifiedDescriptionName = { "An unidentified ^C47A00unique^000000 item.", '
                '"Use a ^6666CCMagnifier^000000 to reveal it." },',
                '\t\tidentifiedDisplayName = %s,' % lua_string(u.name),
                '\t\tidentifiedResourceName = %s,' % get('identifiedResourceName'),
                '\t\tidentifiedDescriptionName = { %s },' % ', '.join(lua_string(line) for line in lines),
                '\t\tslotCount = %s,' % get('slotCount'),
                '\t\tClassNum = %s,' % get('ClassNum'),
                '\t\tcostume = false',
                '\t},']
    return INFO_START + '\r\n'.join(out) + '\r\n' + INFO_END


_equip = None


def equip_db():
    global _equip
    if _equip is None:
        _equip = {item['Id']: item for item in yaml.safe_load(EQUIP_DB.read_text(encoding='utf-8'))['Body']}
    return _equip


def replace_between(text, start, end, body):
    """Puts body between the start and end lines, which must be there already."""
    i, j = text.index(start) + len(start), text.index(end)
    return text[:i] + body + text[j:]


def indent(code, tabs):
    return ''.join('\t' * tabs + line + '\n' if line else '\n' for line in code.split('\n'))


def write_npc():
    text = UNIQUES_NPC.read_text(encoding='utf-8')
    rolls = ''.join('\t.Rolls$[%d] = "%s";\n' % (u.id, ' '.join('%d %d %d' % r for r in u.rolls)) for u in UNIQUES)
    text = replace_between(text, '\t// Skill uniques\' rolls, written by deploy/uniques/build.py.\n',
                           '\t// End of skill uniques\' rolls.\n', rolls)
    kills = ''.join('\t// %s\n\tif (isequipped(%d)) {\n%s\t}\n' % (u.name, u.id, indent(u.kill, 2))
                    for u in UNIQUES if u.kill)
    text = replace_between(text, '\t// Skill uniques\' kills, written by deploy/uniques/build.py.\n',
                           '\t// End of skill uniques\' kills.\n', kills)
    events = ''.join('\tcase %d:\t// %s\n\t\tif (@uniquecast)\n\t\t\tbreak;\n%s\t\tbreak;\n'
                     % (u.id, u.name, indent(u.event, 2)) for u in UNIQUES if u.event)
    text = replace_between(text, '\t// Skill uniques\' events, written by deploy/uniques/build.py.\n',
                           '\t// End of skill uniques\' events.\n', events)
    labels = ''.join(u.labels + '\n\n' for u in UNIQUES if u.labels)
    text = replace_between(text, '// Skill uniques\' labels, written by deploy/uniques/build.py.\n',
                           '// End of skill uniques\' labels.\n', labels)
    UNIQUES_NPC.write_text(text, encoding='utf-8', newline='\n')


def rows(values, first, rest, width):
    """The values as setarray rows: <first> on the first line, then <rest> a line, each right-aligned to width."""
    cells = ['%*d' % (width, v) for v in values]
    lines = [', '.join(cells[:first])]
    lines += [', '.join(cells[i:i + rest]) for i in range(first, len(cells), rest)]
    return ',\n\t\t'.join(lines)


def write_loot():
    text = LOOT.read_text(encoding='utf-8')
    ids = re.search(r'setarray \.Uniques,\s*(.*?);', text, re.S)
    levels = re.search(r'setarray \.UniqueMinLevel,\s*(.*?);', text, re.S)
    pairs = list(zip([int(n) for n in re.findall(r'\d+', ids.group(1))],
                     [int(n) for n in re.findall(r'\d+', levels.group(1))]))
    ours = {u.id for u in UNIQUES}
    pairs = [p for p in pairs if p[0] not in ours] + [(u.id, u.level) for u in UNIQUES]
    text = text.replace(ids.group(0), 'setarray .Uniques,        ' + rows([p[0] for p in pairs], 13, 15, 5) + ';')
    levels = re.search(r'setarray \.UniqueMinLevel,\s*(.*?);', text, re.S)
    text = text.replace(levels.group(0), 'setarray .UniqueMinLevel, ' + rows([p[1] for p in pairs], 13, 15, 5) + ';')
    LOOT.write_text(text, encoding='utf-8', newline='\n')


def write_cash():
    text = CASH.read_text(encoding='utf-8')
    tabs = {'weapon': '  # Weapons (uniques)\n', 'armor': '  # Armor (uniques)\n',
            'accessory': '  # Accessories (uniques)\n'}
    names = {aegis(u.name) for u in UNIQUES}
    text = re.sub(r'      - Item: (\w+)\n        Price: \d+\n',
                  lambda m: '' if m[1] in names else m[0], text)
    for u in UNIQUES:
        base = equip_db()[u.base]
        tab = 'weapon' if base['Type'] == 'Weapon' else (
            'accessory' if 'Accessory' in ''.join(base['Locations']) else 'armor')
        start = text.index(tabs[tab])
        end = text.index('\n  # ', start + 1) + 1
        section = text[start:end]
        entries = list(re.finditer(r'      - Item: \w+\n        Price: (\d+)\n', section))
        at = max((m.end() for m in entries if int(m[1]) <= price(u.level)), default=entries[0].start())
        entry = '      - Item: %s\n        Price: %d\n' % (aegis(u.name), price(u.level))
        text = text[:start + at] + entry + text[start + at:]
    CASH.write_text(text, encoding='utf-8', newline='\n')


def write_doc():
    skills = {s['Name']: s.get('Description', s['Name'])
              for s in yaml.safe_load(SKILL_DB.read_text(encoding='utf-8'))['Body']}
    db = ITEM_DB.read_text(encoding='utf-8')
    support = {}
    # Hand-written uniques count for the skills their scripts name.
    for block in re.split(r'\n  - Id: ', db):
        m = re.match(r'(61\d{3})\n.*?\n    Name: (.*?)\n', block, re.S)
        if not m or int(m[1]) >= UNIQUES[0].id:
            continue
        for skill in set(re.findall(r'"([A-Z]{2,3}_[A-Z0-9_]+)"', block)):
            support.setdefault(skill, []).append(m[2])
    for skill, names in HAND_WRITTEN.items():
        support.setdefault(skill, []).extend(names)
    for u in UNIQUES:
        for skill in u.skills:
            support.setdefault(skill, []).append(u.name)
    lines = ['# Uniques by skill', '',
             'Every skill a build can grow around should have a unique that changes how it plays. This lists those '
             'skills', 'by class and the uniques that support each. The skill uniques come from deploy/uniques/spec.py '
             '(see', 'deploy/uniques/build.py); the rest are hand-written in db/import/item_db.yml and '
             'npc/custom/uniques.txt.', '']
    missing = 0
    for job, targets in TARGETS.items():
        lines += ['## %s' % job.replace('_', ' '), '', '| Skill | Uniques |', '| --- | --- |']
        for skill in targets:
            names = support.get(skill, [])
            missing += not names
            lines.append('| %s | %s |' % (skills.get(skill, skill), ', '.join(sorted(set(names))) or '-'))
        lines.append('')
    DOC.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    return missing


def main():
    ids = [u.id for u in UNIQUES]
    assert len(set(ids)) == len(ids) and len({u.name for u in UNIQUES}) == len(ids)
    equip = equip_db()

    text = ITEM_DB.read_text(encoding='utf-8')
    if DB_START in text:
        text = text[:text.index(DB_START)] + text[text.index(DB_END) + len(DB_END):]
    at = text.index(DB_BEFORE)
    text = text[:at] + item_db_block(equip) + text[at:]
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']
    info = ITEM_INFO.read_bytes().decode('cp949')
    if INFO_START in info:
        info = info[:info.index(INFO_START)] + info[info.index(INFO_END) + len(INFO_END):]
    at = info.index(INFO_BEFORE)
    info = info[:at] + item_info_block(official.decode('cp949')) + info[at:]
    ITEM_INFO.write_bytes(info.encode('cp949'))

    write_npc()
    write_loot()
    write_cash()
    missing = write_doc()
    print('%d skill uniques written; %d tracked skills have none yet' % (len(UNIQUES), missing))


if __name__ == '__main__':
    main()
