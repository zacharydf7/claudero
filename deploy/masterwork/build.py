"""Writes the Masterwork bases in spec.py's MASTERWORKS into the server and client:
- db/import/item_db.yml: the items, between DB_START and DB_END, with their steps and pair bonuses in the item script,
  each followed by its two focused forms (spec.py's FOCI);
- client-patch/SystemEN/itemInfo_C.lua: their client entries, between INFO_START and INFO_END;
- npc/custom/loot.txt: their IDs in .Masterworks, between NPC_START and NPC_END, which F_LootGear drops in place of a
  plain base of the same tier now and then, the Fallen Monastery's Spiritual family in .MwMonastery, which it
  leaves out, and the focused forms in .MwForms with their focus lines in .MwFocus$, two to a Masterwork in
  .Masterworks order, for the Artisan's attuning (crafting.txt) and the Salvager;
- portal/src/guides/masterworks.md: the lists of pieces, from the heading after GUIDE_HEAD_LAST to the end.
A headgear or shield takes its look item's sprite: its View in item_db and its ClassNum in the client.

Then it runs deploy/sockets/build.py, which gives every Masterwork and focused form its socketed copies. Run
deploy/power/build.py after it. Run it from anywhere after changing the spec: python deploy/masterwork/build.py
"""
import importlib.util
import re
import runpy
import sys
import textwrap
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from translation import translation_files  # noqa: E402

# Loaded under its own name: several builders have a spec.py.
_spec = importlib.util.spec_from_file_location('masterwork_spec', Path(__file__).parent / 'spec.py')
masterwork_spec = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(masterwork_spec)
MASTERWORKS = masterwork_spec.MASTERWORKS
PAIRS = masterwork_spec.PAIRS
MONASTERY = masterwork_spec.MONASTERY
FOCI = masterwork_spec.FOCI
FORMS = masterwork_spec.forms()
NAMES = {masterwork[0]: masterwork[2] for masterwork in MASTERWORKS}

ITEM_DB = ROOT / 'db/import/item_db.yml'
EQUIP_DB = ROOT / 'db/re/item_db_equip.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
LOOT_NPC = ROOT / 'npc/custom/loot.txt'
GUIDE = ROOT / 'portal/src/guides/masterworks.md'
# The hand-written part of the guide ends with this section; the builder writes everything after it.
GUIDE_HEAD_LAST = '\n## Where they drop\n'
DB_START = '\n  # Masterwork bases: '
DB_END = '\n  # End of Masterwork bases.\n'
INFO_START = '\t-- Masterwork bases, written by deploy/masterwork/build.py.\r\n'
INFO_END = '\t-- End of Masterwork bases.\r\n'
NPC_START = '\t// Masterwork bases, written by deploy/masterwork/build.py.\n'
NPC_END = '\t// End of Masterwork bases.\n'

# Slot: (item_db Locations key, client Class, unidentified name).
SLOTS = {
    'shoes': ('Shoes', 'Footgear', 'Masterwork Shoes'),
    'garment': ('Garment', 'Garment', 'Masterwork Garment'),
    'accessory': ('Both_Accessory', 'Accessory', 'Masterwork Accessory'),
    'armor': ('Armor', 'Armor', 'Masterwork Armor'),
    'head': ('Head_Top', 'Headgear', 'Masterwork Headgear'),
    'shield': ('Left_Hand', 'Shield', 'Masterwork Shield'),
}
# Shop price by tier: F_ItemTier (bonuses.txt) reads the tier from it.
PRICE = {3: 30000, 4: 50000}
STAT_NAMES = {'bStr': 'STR', 'bAgi': 'AGI', 'bVit': 'VIT', 'bInt': 'INT', 'bDex': 'DEX', 'bLuk': 'LUK'}
COLOR = '^1C6EA4'


def variants(item_id):
    """The Masterwork <item_id> and its focused forms, as (ID, focus), the focus None for the Masterwork itself."""
    return [(item_id, None)] + [(form_id, focus) for form_id, base, focus in FORMS if base == item_id]


def display_name(name, focus):
    return name + (' of ' + focus if focus else '')


def worn(item_id):
    """A check that the Masterwork <item_id> or one of its focused forms is worn."""
    return ' || '.join('isequipped(%d)' % i for i, _ in variants(item_id))


def script_lines(item_id, inherent, requires, refine, focus=None):
    """The item script of the Masterwork <item_id>, or of its form with <focus>: the inherent bonuses and the focus,
    then each step and pair bonus behind its check. The account's rank for the Masterwork raises all but the pairs."""
    lines = [script for script, _ in inherent] + ([FOCI[focus][0]] if focus else [])
    if requires:
        stat, steps = requires
        lines.append('.@stat = readparam(%s);' % stat)
        lines += ['if (.@stat >= %d) { %s }' % (at, ' '.join(s for s, _ in bonuses)) for at, bonuses in steps]
    if refine:
        lines.append('.@refine = getrefine();')
        lines += ['if (.@refine >= %d) { %s }' % (at, ' '.join(s for s, _ in bonuses)) for at, bonuses in refine]
    pairs = ['if (%s) { %s }' % (worn(partner), ' '.join(s for s, _ in bonuses))
             for piece, partner, bonuses in PAIRS if piece == item_id]
    return lines + (['norefinescale;'] + pairs if pairs else [])


def partners(item_id):
    """Each item <item_id> pairs with, as (name, its pair bonus lines joined)."""
    return [(NAMES[partner if piece == item_id else piece], ', '.join(line for _, line in bonuses))
            for piece, partner, bonuses in PAIRS if item_id in (piece, partner)]


def pair_lines(item_id):
    """The description's line for each item <item_id> pairs with."""
    return ['^777777Worn with %s (any focus):^000000 %s' % pair for pair in partners(item_id)]


_equip = None


def equip_db():
    """The official equipment, by ID, for a headgear's or shield's View."""
    global _equip
    if _equip is None:
        _equip = {item['Id']: item for item in yaml.safe_load(EQUIP_DB.read_text(encoding='utf-8'))['Body']}
    return _equip


def item_db_block():
    out = ['', '  # Masterwork bases: gear bases with fixed properties (#96), written by deploy/masterwork/build.py.',
           '  # Their steps read the base stat (readparam) and the item\'s own refine (getrefine), and their pair',
           '  # bonuses check for the partner or one of its focused forms (isequipped). Each base is followed by its',
           '  # two focused forms, which add their focus.']
    for (item_id, aegis, name, slot, look, tier, defense, weight, level, _,
         inherent, requires, refine) in MASTERWORKS:
        view = equip_db()[look].get('View')
        for form_id, focus in variants(item_id):
            out += ['  - Id: %d' % form_id, '    AegisName: %s' % (aegis + ('_' + focus if focus else '')),
                    '    Name: %s' % display_name(name, focus), '    Type: Armor',
                    '    Buy: %d' % PRICE[tier], '    Weight: %d' % weight, '    Defense: %d' % defense, '    Jobs:',
                    '      All: true', '    Locations:', '      %s: true' % SLOTS[slot][0], '    ArmorLevel: 1',
                    '    EquipLevelMin: %d' % level] + (['    Refineable: true'] if refine else []) \
                + (['    View: %d' % view] if view else []) + ['    Script: |']
            out += ['      ' + line for line in script_lines(item_id, inherent, requires, refine, focus)]
    return '\n'.join(out) + DB_END


def description(item_id, tier, flavor, inherent, requires, refine, slot, defense, weight, level, focus=None):
    lines = ['%sTier %d Masterwork^000000' % (COLOR, tier), flavor]
    lines += ['^C47A00%s^000000' % line for _, line in inherent]
    if focus:
        lines.append('^C47A00%s focus: %s^000000' % (focus, FOCI[focus][1]))
    if requires:
        stat, steps = requires
        lines += ['^777777Base %s %d:^000000 %s' % (STAT_NAMES[stat], at, ', '.join(l for _, l in bonuses))
                  for at, bonuses in steps]
    lines += ['^777777Refine +%d:^000000 %s' % (at, ', '.join(l for _, l in bonuses)) for at, bonuses in refine]
    lines += pair_lines(item_id)
    others = ' or '.join('%s (%s)' % (f, FOCI[f][1]) for f in masterwork_spec.FOCUS[item_id] if f != focus)
    lines.append('^777777The Artisan can %s %s.^000000' % ('switch its focus to' if focus else 'attune it to', others))
    lines += ['Class:^6666CC %s^000000' % SLOTS[slot][1], 'Defense:^0000FF %d^000000' % defense,
              'Weight:^009900 %d^000000' % (weight // 10), 'Level Requirement:^009900 %d^000000' % level,
              'Jobs:^6666CC All^000000']
    return ', '.join('"%s"' % line.replace('"', '\\"') for line in lines)


def item_info_block(official):
    out = [INFO_START]
    for (item_id, _, name, slot, look, tier, defense, weight, level, flavor,
         inherent, requires, refine) in MASTERWORKS:
        entry = official[official.index('[%d] = {' % look):]
        resource = re.search(r'\sidentifiedResourceName = ("[^"]*")', entry).group(1)
        class_num = re.search(r'\sClassNum = (\d+)', entry).group(1)
        unidentified = ('"An unidentified %sTier %d Masterwork^000000 item.", '
                        '"Use a ^6666CCMagnifier^000000 to reveal it."' % (COLOR, tier))
        for form_id, focus in variants(item_id):
            out += ['\t[%d] = {\r\n' % form_id,
                    '\t\tunidentifiedDisplayName = "%s",\r\n' % SLOTS[slot][2],
                    '\t\tunidentifiedResourceName = %s,\r\n' % resource,
                    '\t\tunidentifiedDescriptionName = { %s },\r\n' % unidentified,
                    '\t\tidentifiedDisplayName = "%s",\r\n' % display_name(name, focus),
                    '\t\tidentifiedResourceName = %s,\r\n' % resource,
                    '\t\tidentifiedDescriptionName = { %s },\r\n'
                    % description(item_id, tier, flavor, inherent, requires, refine, slot, defense, weight, level,
                                  focus),
                    '\t\tslotCount = 0,\r\n',
                    '\t\tClassNum = %s,\r\n' % class_num,
                    '\t\tcostume = false\r\n',
                    '\t},\r\n']
    return ''.join(out) + INFO_END


def npc_block():
    ids = ', '.join(str(masterwork[0]) for masterwork in MASTERWORKS)
    monastery = ', '.join(str(item_id) for item_id in MONASTERY)
    forms = ', '.join(str(form_id) for form_id, _, _ in FORMS)
    # Menu text for the Artisan's select, so never a colon, which separates its choices.
    foci = ', '.join('"%s (%s)"' % (focus, FOCI[focus][1]) for _, _, focus in FORMS)
    return NPC_START + ('\tsetarray .Masterworks, %s;\n\tsetarray .MwMonastery, %s;\n\tsetarray .MwForms, %s;\n'
                        '\tsetarray .MwFocus$, %s;\n' % (ids, monastery, forms, foci)) + NPC_END


def guide_block():
    """The guide's lists: a heading per group, then each piece with its bonuses, foci and pair bonuses."""
    groups = [('Boots', lambda m: m[3] == 'shoes' and m[0] not in MONASTERY),
              ('Garments', lambda m: m[3] == 'garment'),
              ('Accessories', lambda m: m[3] == 'accessory'),
              ('The Fallen Monastery', lambda m: m[0] in MONASTERY)]
    assert sum(sum(1 for m in MASTERWORKS if keep(m)) for _, keep in groups) == len(MASTERWORKS), \
        'a Masterwork is in no guide group, or in two'
    text = ''
    for title, keep in groups:
        members = list(filter(keep, MASTERWORKS))
        tiers, levels = {m[5] for m in members}, {m[8] for m in members}
        assert len(tiers) == len(levels) == 1, 'the guide group %s mixes tiers or levels' % title
        text += '\n## %s (tier %d, worn from level %d)\n\n' % (title, *tiers, *levels)
        for item_id, _, name, *_, inherent, _, _ in members:
            line = '- **[%s](/database/items/%d):** %s. Foci: %s.' % (
                name, item_id, ', '.join(t for _, t in inherent),
                ' or '.join('%s (%s)' % (f, FOCI[f][1]) for f in masterwork_spec.FOCUS[item_id]))
            line += ''.join(' Worn with %s: %s.' % pair for pair in partners(item_id))
            text += '\n'.join(textwrap.wrap(line, 120, subsequent_indent='  ', break_long_words=False,
                                             break_on_hyphens=False)) + '\n'
    return text


def replace_between(text, start, end, block, anchor):
    if start in text:
        return text[:text.index(start)] + block + text[text.index(end) + len(end):]
    assert anchor in text, 'anchor not found: %r' % anchor
    return text.replace(anchor, block + anchor, 1)


def main():
    ids = [masterwork[0] for masterwork in MASTERWORKS]
    assert len(ids) == len(set(ids)), 'an ID is in MASTERWORKS twice'
    assert all(67000 <= i < 68000 for i in ids), 'Masterwork IDs are 67000-67999'
    slots = {masterwork[0]: masterwork[3] for masterwork in MASTERWORKS}
    for piece, partner, _ in PAIRS:
        assert slots[piece] != 'accessory', 'a pair bonus is on an accessory: %d' % piece
        assert partner in slots, 'a pair names an ID MASTERWORKS lacks: %d' % partner
    assert set(MONASTERY) <= set(ids), 'MONASTERY lists an ID MASTERWORKS lacks'
    form_ids = [form_id for form_id, _, _ in FORMS]
    assert all(67100 <= i < 67200 for i in form_ids), 'focused forms are 67100-67199'
    assert not any(67100 <= i < 67200 for i in ids), 'Masterwork IDs leave 67100-67199 to the focused forms'
    assert all(len(set(masterwork_spec.FOCUS[i])) == 2 for i in ids), 'a Masterwork needs two different foci'
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']

    text = ITEM_DB.read_text(encoding='utf-8')
    text = replace_between(text, DB_START, DB_END, item_db_block(), '\n  # Socketed armor: ')
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    info = ITEM_INFO.read_bytes().decode('cp949')
    info = replace_between(info, INFO_START, INFO_END, item_info_block(official.decode('cp949', 'replace')),
                           '\t-- Socketed armor, written by deploy/sockets/build.py.\r\n')
    ITEM_INFO.write_bytes(info.encode('cp949'))

    npc = LOOT_NPC.read_text(encoding='utf-8')
    npc = replace_between(npc, NPC_START, NPC_END, npc_block(),
                          '\t// .TierBases holds .Bases grouped by tier')
    LOOT_NPC.write_text(npc, encoding='utf-8', newline='')

    guide = GUIDE.read_text(encoding='utf-8')
    head = guide[:guide.index('\n## ', guide.index(GUIDE_HEAD_LAST) + len(GUIDE_HEAD_LAST))]
    GUIDE.write_text(head + guide_block(), encoding='utf-8', newline='')
    print('%d Masterwork bases and %d focused forms written' % (len(MASTERWORKS), len(FORMS)))
    runpy.run_path(str(ROOT / 'deploy/sockets/build.py'), run_name='__main__')


if __name__ == '__main__':
    main()
