"""Writes the card albums (board #158): box items that open into a regular card (npc/custom/album.txt's F_AlbBook).
- The Album Page, which custom monsters drop (loot.txt), and 10 of which the Album Keeper binds into a Worn Album;
- the Worn Album, a regular card from monsters up to level WORN_LEVEL;
- the Collector's Album, a regular card the account's album lacks, from a set it has started;
- a Regional Album for each set but the Christmas one, a regular card of that set, named after it ("Haunted Woods Album").
A regular card here is one of a set's (sets.py), not a boss or rare one, and a Worn Album's come from the area sets only,
not the Rift Collections. This writes their entries in
db/import/item_db.yml and client-patch/SystemEN/itemInfo_C.lua, each between its markers, and npc/custom/album_books.txt
with the Worn Album's cards.

build.py calls write() with the area sets it works out.
"""
import importlib.util
import re
import sys

import yaml

from bonuses import ROOT
from sets import AREAS, bestiary

sys.path.insert(0, str(ROOT / 'deploy'))
from translation import translation_files  # noqa: E402

_spec = importlib.util.spec_from_file_location('sockets_build', ROOT / 'deploy/sockets/build.py')
sockets_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sockets_build)

ITEM_DB = ROOT / 'db/import/item_db.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
OUT = ROOT / 'npc/custom/album_books.txt'
PAGE, WORN, COLLECTOR = 60270, 60271, 60272
# The first area set's Regional Album, then one per set. Other items have the IDs after the first REGIONAL_ROOM, so the
# rest are numbered from REGIONAL_MORE on.
REGIONAL, REGIONAL_ROOM, REGIONAL_MORE = 60280, 50, 62101
WORN_LEVEL = 50
PAGES = 10	# the pages a Worn Album takes (album.txt's $@AlbPages)
DB_START = '\n  # Card albums: '
DB_END = '\n  # End of card albums.\n'
INFO_START = '\t-- Card albums, written by deploy/album/books.py.\r\n'
INFO_END = '\t-- End of card albums.\r\n'
# The official items whose looks they borrow: the Worn Out Page, the Old Card Album and the Mystical Card Album.
LOOKS = {PAGE: 1097, WORN: 616, COLLECTOR: 12246}
PICK = 'If your album already holds the card, a second one is rolled and you keep the one you pick.'


def regional(i):
    """The ID of the Regional Album of the area set at place i, from 0."""
    return REGIONAL + i if i < REGIONAL_ROOM else REGIONAL_MORE + i - REGIONAL_ROOM


def items():
    """[(ID, AegisName, name, weight in tenths, script, description lines, look)] for each card album."""
    out = [(PAGE, 'Album_Page', 'Album Page', 1, None,
            ['A loose page from a card collector\'s album.',
             'The Album Keeper binds %d of them into a Worn Album.' % PAGES], LOOKS[PAGE]),
           (WORN, 'Worn_Album', 'Worn Album', 20, 'callfunc "F_AlbBook", 0;',
            ['A battered card album with one card still tucked inside.',
             'Opens into a random regular card from monsters up to level %d. %s' % (WORN_LEVEL, PICK)], LOOKS[WORN]),
           (COLLECTOR, 'Collectors_Album', "Collector's Album", 20, 'callfunc "F_AlbBook", 1;',
            ['A collector\'s album kept in good order.',
             'Opens into a random regular card your album is missing, from a set it has started, or as a Worn Album '
             'if there is none.'], LOOKS[COLLECTOR])]
    for i, (_, name, _, maps, _) in enumerate(AREAS):
        out.append((regional(i), 'Album_' + re.sub(r'\W', '', name.title()), name + ' Album', 20,
                    'callfunc "F_AlbBook", 2, %d;' % (i + 1),
                    [('A card album from %s with one card still tucked inside.' if maps else
                      'A card album labeled %s, with one card still tucked inside.') % name,
                     'Opens into a random regular card from the %s set. %s' % (re.sub('^The ', '', name), PICK)],
                    LOOKS[WORN]))
    return out


def item_db_block(books):
    out = ['', '  # Card albums: box items that open into a regular card (board #158). Written by deploy/album/books.py;',
           '  # their client entries are in tbl_custom in itemInfo_C.lua.']
    for item_id, aegis, name, weight, script, _, _ in books:
        entry = {'Id': item_id, 'AegisName': aegis, 'Name': name, 'Type': 'Usable' if script else 'Etc', 'Buy': 20,
                 'Weight': weight, 'Flags': {'BuyingStore': True}}
        if script:
            entry['Script'] = sockets_build.Literal(script + '\n')
        dumped = yaml.safe_dump([entry], sort_keys=False, allow_unicode=True, width=1000)
        out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return '\n'.join(out) + DB_END


def item_info_block(official, books):
    out = [INFO_START]
    for item_id, _, name, weight, _, lines, look in books:
        resource = re.search(r'identifiedResourceName = "([^"]*)"', sockets_build.client_entry(official, look))[1]
        text = ', '.join('"%s"' % line for line in lines + ['Weight:^009900 %g^000000' % (weight / 10)])
        out += ['\t[%d] = {' % item_id]
        for state in ('unidentified', 'identified'):
            out += ['\t\t%sDisplayName = "%s",' % (state, name), '\t\t%sResourceName = "%s",' % (state, resource),
                    '\t\t%sDescriptionName = { %s },' % (state, text)]
        out += ['\t\tslotCount = 0,', '\t\tClassNum = 0,', '\t\tcostume = false', '\t},']
    return '\r\n'.join(out) + '\r\n' + INFO_END


def worn_cards(sets, mobs, cards):
    """The Worn Album's cards: the area sets' regular cards that a monster up to WORN_LEVEL drops. The Rift Collections'
    stay out, so an old Worn Album still opens into what the acts' monsters drop."""
    levels = {}
    for mob in (mob for mob in mobs.values() if not bestiary.is_boss(mob)):
        for drop in mob.get('Drops') or []:
            card = cards.get(drop['Item'])
            if card is not None:
                levels[card] = min(levels.get(card, 999), mob.get('Level', 1))
    return sorted({card for (*_, maps, _), (regular, _) in zip(AREAS, sets) if maps for card in regular
                   if levels.get(card, 999) <= WORN_LEVEL})


def script(worn):
    lines = ['//===== Card albums =========================================',
             "//= Written by deploy/album/books.py: the cards a Worn Album opens into (album.txt's F_AlbBook, #158).",
             "//= Don't edit it; rerun deploy/album/build.py.",
             '//============================================================', '',
             '-\tscript\tAlbum Books\t-1,{', '\tend;', '', 'OnInit:', '\tdeletearray $@AlbWorn;']
    for i in range(0, len(worn), 12):
        lines.append('\tsetarray $@AlbWorn[%d], %s;' % (i, ', '.join(map(str, worn[i:i + 12]))))
    return '\n'.join(lines + ['\tend;', '}', ''])


def write(sets, mobs, cards):
    """sets: each set's (regular cards, boss cards), in AREAS order (sets.py); mobs and cards as build.py has them."""
    books = items()
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']
    text = ITEM_DB.read_text(encoding='utf-8')
    text = sockets_build.put_block(text, DB_START, DB_END, item_db_block(books), len(text.rstrip('\n')))
    ITEM_DB.write_text(text, encoding='utf-8', newline='')
    info = ITEM_INFO.read_bytes().decode('cp949')
    block = item_info_block(official.decode('cp949', 'replace'), books)
    end = info.index('}\r\n\r\n-- Table for Official Overrides')
    info = sockets_build.put_block(info, INFO_START, INFO_END, block, end)
    ITEM_INFO.write_bytes(info.encode('cp949'))
    worn = worn_cards(sets, mobs, cards)
    OUT.write_text(script(worn), encoding='utf-8', newline='\n')
    print('%d card albums written, %d cards in the Worn Album' % (len(books), len(worn)))
