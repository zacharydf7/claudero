"""Writes the reworked cards in spec.py into the server and client: their script overrides in db/import/item_db.yml,
their descriptions in tbl_override in client-patch/SystemEN/itemInfo_C.lua, and CARDS.md's table.

Run it from anywhere after changing spec.py: python deploy/cards/build.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from spec import SPEC  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ITEM_DB = ROOT / 'db/import/item_db.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
CARDS_MD = ROOT / 'CARDS.md'
SLOTS = {'w': 'Weapon', 's': 'Shield', 'a': 'Armor', 'g': 'Garment', 'f': 'Footgear', 'c': 'Accessory', 'h': 'Headgear'}
DB_START = '\n  # Cards reworked in the card pass'
DB_END = '\n  # Fused weapons: the Card Fuser'
CARD_RESOURCE = '이름없는카드'  # the client's card sprite


def item_db_block():
    out = ['', '  # Cards reworked in the card pass (CARDS.md), written by deploy/cards/build.py from spec.py. Their',
           '  # client descriptions are in tbl_override in client-patch/SystemEN/itemInfo_C.lua.']
    for cid, _, _, _, _, script, _ in sorted(SPEC):
        out += ['  - Id: %d' % cid, '    Script: |'] + ['      ' + line for line in script]
    return '\n'.join(out) + '\n'


def item_info_entries():
    out = []
    for cid, name, slot, _, _, _, desc in sorted(SPEC):
        lines = desc + ['Class:^6666CC Card^000000', 'Compound on:^6666CC %s^000000' % SLOTS[slot],
                        'Weight:^009900 1^000000']
        out += ['\t[%d] = {' % cid, '\t\tunidentifiedDisplayName = "%s Card",' % name,
                '\t\tunidentifiedResourceName = "%s",' % CARD_RESOURCE, '\t\tunidentifiedDescriptionName = { "..." },',
                '\t\tidentifiedDisplayName = "%s Card",' % name, '\t\tidentifiedResourceName = "%s",' % CARD_RESOURCE,
                '\t\tidentifiedDescriptionName = {']
        out += ['\t\t\t"%s",' % line for line in lines[:-1]] + ['\t\t\t"%s"' % lines[-1]]
        out += ['\t\t},', '\t\tslotCount = 0,', '\t\tClassNum = 0,', '\t\tcostume = false,', '\t\tEffectID = 1186',
                '\t},']
    return '\r\n'.join(out) + '\r\n'


def write_item_db():
    text = ITEM_DB.read_text(encoding='utf-8')
    start, end = text.index(DB_START), text.index(DB_END)
    text = text[:start] + item_db_block() + text[end:]
    for card in SPEC:
        assert text.count('  - Id: %d\n' % card[0]) == 1, 'card %d is overridden twice in item_db.yml' % card[0]
    ITEM_DB.write_text(text, encoding='utf-8', newline='')


def write_item_info():
    text = ITEM_INFO.read_bytes().decode('cp949')
    split = text.index('tbl_override = {')
    head, overrides = text[:split], text[split:]
    for card in SPEC:
        overrides = re.sub(r'\t\[%d\] = \{\r\n.*?\r\n\t\},\r\n' % card[0], '', overrides, flags=re.S)
    end = overrides.rindex('}')
    assert overrides[:end].endswith('\t},\r\n')
    ITEM_INFO.write_bytes((head + overrides[:end] + item_info_entries() + overrides[end:]).encode('cp949'))


def write_cards_md():
    rows = ['| Card | Level | Slot | Was | Now |', '|---|---|---|---|---|']
    for _, name, slot, level, was, _, desc in sorted(SPEC, key=lambda c: (c[3], c[1])):
        rows.append('| %s | %d | %s | %s | %s |' % (name, level, SLOTS[slot], was, '; '.join(desc)))
    text = CARDS_MD.read_text(encoding='utf-8')
    start = text.index('| Card | Level |')
    end = text.index('\n\n', start)
    CARDS_MD.write_text(text[:start] + '\n'.join(rows) + text[end:], encoding='utf-8', newline='\n')


if __name__ == '__main__':
    ids = [card[0] for card in SPEC]
    assert len(ids) == len(set(ids)), 'a card is in spec.py twice'
    write_item_db()
    write_item_info()
    write_cards_md()
    print('%d cards written' % len(SPEC))
