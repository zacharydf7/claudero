"""Writes the fused armor in ARMOR into the server and client.

A fused armor piece is its own item (IDs from 63101), made by the Card Fuser (npc/custom/fusion.txt) from a plain
piece of the recipe's family with the recipe's cards in order from its first slot. It has the fusion cards' bonuses
(their scripts in deploy/cards/spec.py's FUSION) and a bigger one of its own, and takes its icon and look from an
official item. This writes:
- db/import/item_db.yml: the items, between DB_START and DB_END;
- client-patch/SystemEN/itemInfo_C.lua: their client entries in tbl_custom, with the cards' bonuses and the piece's own
  added up into one line each;
- npc/custom/fusion.txt: the Card Fuser's recipes for them, between NPC_START and NPC_END.

Run it from anywhere after changing ARMOR or a fusion card: python deploy/fusion/build.py
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
sys.path.insert(0, str(ROOT / 'deploy/cards'))
from spec import FUSION  # noqa: E402
from translation import translation_files  # noqa: E402

EQUIP_DB = ROOT / 'db/pre-re/item_db_equip.yml'
ITEM_DB = ROOT / 'db/import/item_db.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
FUSION_NPC = ROOT / 'npc/custom/fusion.txt'
DB_START = '\n  # Fused armor: '
DB_END = '\n  # End of fused armor.\n'
INFO_START = '\t-- Fused armor, written by deploy/fusion/build.py.\r\n'
INFO_END = '\t-- End of fused armor.\r\n'
NPC_START = '\t// Fused armor, written by deploy/fusion/build.py.\n'
NPC_END = '\t// End of fused armor.\n'

# Family: (name in the Card Fuser's list, EQP_* bits a base may have, the fused item's Locations, client Class,
# client Position line or None).
FAMILIES = {
    'armor': ('piece of body armor', 'EQP_ARMOR', 'Armor', 'Armor', None),
    'shield': ('shield', 'EQP_HAND_L', 'Left_Hand', 'Shield', None),
    'head': ('piece of headgear', 'EQP_HEAD_TOP|EQP_HEAD_MID|EQP_HEAD_LOW', 'Head_Top', 'Headgear', 'Upper'),
    'garment': ('garment', 'EQP_GARMENT', 'Garment', 'Garment', None),
    'shoes': ('pair of shoes', 'EQP_SHOES', 'Shoes', 'Footgear', None),
    'accessory': ('accessory', 'EQP_ACC_L|EQP_ACC_R', 'Both_Accessory', 'Accessory', None),
}

# The fusion cards' bonuses as client lines, in the order of their scripts in FUSION.
CARD_LINES = {
    4001: ['LUK +6', 'Perfect Dodge +6'],
    4002: ['VIT +4', 'Max HP +400'],
    4004: ['DEX +4', 'HIT +12'],
    4006: ['LUK +4', 'Critical +6', 'Perfect Dodge +3'],
    4009: ['AGI +5', 'FLEE +12'],
    4008: ['STR +4', 'ATK +30'],
    4010: ['Max SP +200', 'Natural SP recovery +30%'],
    4016: ['AGI +6', 'FLEE +12'],
    4021: ['DEX +4', 'ATK +20'],
    4019: ['STR +4', 'ATK +15', '10% chance to Poison the target on attack'],
    4023: ['INT +5', 'MATK +8%'],
    4014: ['Max HP +1000', 'Max SP +150'],
}

# id, AegisName, name, family, cards, look (official item for the icon and sprite), DEF, weight, level, flavor,
# own script, own client lines.
ARMOR = [
    (63101, 'FA_Bulwark', 'Bulwark', 'armor', [4002, 4014, 4002], 2316, 10, 4500, 30,
     'The wall that walks.',
     ['bonus bMaxHPrate,10;', 'bonus2 bSubRace,RC_All,10;', 'bonus3 bAutoSpellWhenHit,"AL_HEAL",5,100;'],
     ['Max HP +10%', 'Damage taken from all monsters -10%', 'When hit, 10% chance to cast Heal Lv 5 on yourself']),
    (63102, 'FA_Mageweave', 'Mageweave', 'armor', [4023, 4010, 4023], 2332, 6, 600, 27,
     'Every thread was spun from a spell.',
     ['bonus bCastrate,-10;', 'bonus bUseSPrate,-15;', 'bonus bMagicSPGainValue,15;'],
     ['Cast time -10%', 'SP cost of skills -15%', 'Magic kills restore 15 SP']),
    (63103, 'FA_Shadowhide', 'Shadowhide', 'armor', [4009, 4016, 4006], 2335, 6, 400, 27,
     'Hard to hit, harder to find.',
     ['bonus bAspdRate,5;',
      'autobonus2 "{ bonus bFlee,30; bonus bFlee2,10; }",100,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; }";'],
     ['ASPD +5%', 'When hit, 10% chance to gain FLEE +30 and Perfect Dodge +10 for 5 seconds']),
    (63104, 'FA_Thornwall', 'Thornwall', 'shield', [4002, 4008, 4002], 2105, 6, 1300, 30,
     'Every blow against it comes back.',
     ['bonus bShortWeaponDamageReturn,15;', 'bonus2 bSubRace,RC_All,5;'],
     ['Reflects 15% of melee damage taken', 'Damage taken from all monsters -5%']),
    (63105, 'FA_Spellward', 'Spellward', 'shield', [4010, 4014, 4010], 2107, 4, 1000, 30,
     'Spells look back at whoever cast them.',
     ['bonus bMagicDamageReturn,20;', 'bonus bMdef,10;'],
     ['20% chance to reflect targeted spells back at the caster', 'MDEF +10']),
    (63106, 'FA_Keen_Eye', 'Keen Eye', 'head', [4004, 4021], 2224, 4, 200, 20,
     'It sees the gap before the arrow does.',
     ['bonus bLongAtkRate,10;', 'bonus bCritical,5;'],
     ['Ranged physical damage +10%', 'Critical +5']),
    (63107, 'FA_Scholars_Circlet', 'Scholar\'s Circlet', 'head', [4023, 4010], 2232, 3, 300, 20,
     'It hums when its wearer is close to an answer.',
     ['bonus bCastrate,-8;', 'bonus bMatkRate,5;'],
     ['Cast time -8%', 'MATK +5%']),
    (63108, 'FA_Warcrest', 'Warcrest', 'head', [4008, 4019], 2228, 6, 600, 25,
     'Worn by whoever is in front.',
     ['bonus2 bAddSize,Size_All,8;'],
     ['Damage against monsters of all sizes +8%']),
    (63109, 'FA_Windcloak', 'Windcloak', 'garment', [4009, 4016], 2503, 2, 300, 20,
     'Arrows lose interest in it.',
     ['bonus bLongAtkDef,15;', 'bonus bFlee2,5;'],
     ['Damage taken from ranged attacks -15%', 'Perfect Dodge +5']),
    (63110, 'FA_Fortunes_Shawl', 'Fortune\'s Shawl', 'garment', [4001, 4006], 2505, 2, 600, 20,
     'Luck is mostly knowing when to strike.',
     ['bonus bCritAtkRate,15;',
      'autobonus "{ bonus bCritical,30; }",30,8000,BF_WEAPON,"{ specialeffect2 EF_GLORIA; }";'],
     ['Critical damage +15%', '3% chance on attack to gain Critical +30 for 8 seconds']),
    (63111, 'FA_Swiftstride', 'Swiftstride', 'shoes', [4009, 4009], 2405, 4, 200, 20,
     'Already somewhere else.',
     ['bonus bSpeedRate,15;', 'bonus bAspdRate,5;'],
     ['Movement speed +15%', 'ASPD +5%']),
    (63112, 'FA_Rootstep', 'Rootstep', 'shoes', [4002, 4014], 2411, 6, 400, 25,
     'Nothing moves it that it doesn\'t want to.',
     ['bonus bMaxHPrate,8;', 'bonus bHPrecovRate,50;', 'bonus bNoKnockback;'],
     ['Max HP +8%', 'Natural HP recovery +50%', "Can't be knocked back"]),
    (63113, 'FA_Marksmans_Glove', 'Marksman\'s Glove', 'accessory', [4021, 4004], 2604, 0, 100, 20,
     'Steady, steady, gone.',
     ['bonus bLongAtkRate,5;', 'bonus bHit,10;'],
     ['Ranged physical damage +5%', 'HIT +10']),
    (63114, 'FA_Clover_Ring', 'Clover Ring', 'accessory', [4001, 4001], 2601, 0, 100, 15,
     'Four leaves, and every one of them lucky.',
     ['bonus bCritical,8;', 'bonus bCritAtkRate,10;'],
     ['Critical +8', 'Critical damage +10%']),
]


def merged_lines(cards, own):
    """The cards' and the piece's own client lines, with lines for the same bonus added up, in first-seen order."""
    totals, order = {}, []
    for line in [line for card in cards for line in CARD_LINES[card]] + own:
        match = re.fullmatch(r'(.*?) ([+-])(\d+)(%?)', line)
        key = (match.group(1), match.group(4)) if match else line
        if key not in totals:
            order.append(key)
            totals[key] = 0
        if match:
            totals[key] += int(match.group(3)) * (1 if match.group(2) == '+' else -1)
    return ['%s %+d%s' % (key[0], totals[key], key[1]) if isinstance(key, tuple) else key for key in order]


def item_db_block(equip):
    out = ['', '  # Fused armor: the Card Fuser\'s armor recipes (npc/custom/fusion.txt), written by deploy/fusion/build.py.',
           '  # Their scripts are the fusion cards\' (deploy/cards/spec.py) and then their own.']
    for item_id, aegis, name, family, cards, look, defense, weight, level, _, own, _ in ARMOR:
        base = equip[look]
        out += ['  - Id: %d' % item_id, '    AegisName: %s' % aegis, '    Name: %s' % name, '    Type: Armor',
                '    Buy: 60000', '    Weight: %d' % weight, '    Defense: %d' % defense, '    Jobs:', '      All: true',
                '    Locations:', '      %s: true' % FAMILIES[family][2], '    ArmorLevel: 1',
                '    EquipLevelMin: %d' % level, '    Refineable: true']
        if family in ('head', 'shield') and base.get('View'):
            out.append('    View: %d' % base['View'])
        out.append('    Script: |')
        out += ['      ' + line for card in cards for line in FUSION[card][2]]
        out += ['      ' + line for line in own]
    return '\n'.join(out) + DB_END


def item_info_block(official):
    out = [INFO_START]
    for item_id, _, name, family, cards, look, defense, weight, level, flavor, _, own in ARMOR:
        entry = re.search(r'\n\t?\[%d\] = \{.*?\n\t\},' % look, official, re.S).group(0)
        field = lambda key: re.search(r'\s%s = ("[^"]*"|\d+)' % key, entry).group(1)  # noqa: E731
        family_name, _, _, kind, position = FAMILIES[family]
        slots = len(cards)
        recipe = '^777777Cards: %s, in order, in a plain %s with %d slots^000000' % (
            ', '.join(FUSION[card][0] for card in cards), family_name, slots)
        lines = ['^B05A00Fused armor^000000', flavor, recipe]
        lines += ['^B05A00%s^000000' % line for line in merged_lines(cards, own)]
        lines += ['Class:^6666CC %s^000000' % kind, 'Defense:^0000FF %d^000000' % defense]
        if position:
            lines.append('Position:^6666CC %s^000000' % position)
        lines += ['Weight:^009900 %d^000000' % (weight // 10), 'Level Requirement:^009900 %d^000000' % level,
                  'Jobs:^6666CC All^000000']
        description = ', '.join('"%s"' % line.replace('"', '\\"') for line in lines)
        out += ['\t[%d] = {\r\n' % item_id,
                '\t\tunidentifiedDisplayName = "%s",\r\n' % name,
                '\t\tunidentifiedResourceName = %s,\r\n' % field('unidentifiedResourceName'),
                '\t\tunidentifiedDescriptionName = { "" },\r\n',
                '\t\tidentifiedDisplayName = "%s",\r\n' % name,
                '\t\tidentifiedResourceName = %s,\r\n' % field('identifiedResourceName'),
                '\t\tidentifiedDescriptionName = { %s },\r\n' % description,
                '\t\tslotCount = 0,\r\n',
                '\t\tClassNum = %s,\r\n' % (field('ClassNum') if family == 'head' else '0'),
                '\t\tcostume = false\r\n',
                '\t},\r\n']
    return ''.join(out) + INFO_END


def npc_block():
    out = [NPC_START]
    for item_id, _, name, family, cards, *_ in ARMOR:
        padded = (cards + [0])[:3]
        out.append('\tcallsub S_Armor, %d, %s, "%s", %s;\t// %s\n'
                   % (item_id, FAMILIES[family][1], FAMILIES[family][0], ', '.join(map(str, padded)), name))
    return ''.join(out) + NPC_END


def replace_between(text, start, end, block, fallback):
    if start in text:
        return text[:text.index(start)] + block + text[text.index(end) + len(end):]
    return fallback(text)


def main():
    ids = [armor[0] for armor in ARMOR]
    assert len(ids) == len(set(ids)), 'an ID is in ARMOR twice'
    recipes = [(FAMILIES[armor[3]][1], tuple(armor[4])) for armor in ARMOR]
    assert len(recipes) == len(set(recipes)), 'two recipes share a family and cards'
    equip = {item['Id']: item for item in yaml.safe_load(EQUIP_DB.read_text(encoding='utf-8'))['Body']}
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']

    text = ITEM_DB.read_text(encoding='utf-8')
    anchor = '\n  # Socketed armor: '
    block = item_db_block(equip)
    text = replace_between(text, DB_START, DB_END, block, lambda t: t.replace(anchor, block + anchor, 1))
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    info = ITEM_INFO.read_bytes().decode('cp949')
    block = item_info_block(official.decode('cp949'))
    anchor = '\t-- Socketed armor, written by deploy/sockets/build.py.\r\n'
    info = replace_between(info, INFO_START, INFO_END, block, lambda t: t.replace(anchor, block + anchor, 1))
    ITEM_INFO.write_bytes(info.encode('cp949'))

    npc = FUSION_NPC.read_text(encoding='utf-8')
    anchor = '\tend;\n}\n'
    npc = replace_between(npc, NPC_START, NPC_END, npc_block(),
                          lambda t: t[:t.rindex(anchor)] + npc_block() + t[t.rindex(anchor):])
    FUSION_NPC.write_text(npc, encoding='utf-8', newline='\n')
    print('%d fused armor pieces written' % len(ARMOR))


if __name__ == '__main__':
    main()
