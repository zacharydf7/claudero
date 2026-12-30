"""Writes npc/custom/album_cards.txt, the cards the card album (npc/custom/album.txt) takes: every monster card that a
monster in the bestiary (npc/custom/bestiary_spawns.txt) drops, with the element and size of the lowest-level such
monster and whether any is an MVP, for the album's element, size and MVP bonuses. It also writes the album's sets
(sets.py, rift_sets.py) and the card albums that open into their cards (books.py), checks that every card in the album's sets is one
of them, and writes each card's own bonus (bonuses.py).

Rerun it after deploy/bestiary/build.py or a change to a card's script, from anywhere:
python deploy/album/build.py
"""
import re
import sys

from bonuses import ROOT, load, write as write_bonuses
from books import write as write_books
from sets import write as write_sets

sys.path.insert(0, str(ROOT / 'deploy'))
from mobs import update  # noqa: E402

OUT = ROOT / 'npc/custom/album_cards.txt'
# The card ID ranges the album takes: album.txt's $@CardFirst and $@CardLast.
RANGES = [(4001, 4999), (63001, 63999), (27001, 27999), (300001, 300999), (64201, 64699)]
ELEMENTS = ['Neutral', 'Water', 'Earth', 'Fire', 'Wind', 'Poison', 'Holy', 'Dark', 'Ghost', 'Undead']
SIZES = ['Small', 'Medium', 'Large']


def main():
    mobs = {}
    for db in ('db/re/mob_db.yml', 'db/import/mob_db.yml'):
        for mob in load(db):
            update(mobs.setdefault(mob['Id'], {}), mob)
    items = [item for db in ('db/re/item_db_etc.yml', 'db/import/item_db.yml') for item in load(db)
             if item.get('Type') == 'Card' and 'AegisName' in item]
    cards = {item['AegisName']: item['Id'] for item in items}
    names = {item['Id']: item['Name'] for item in items}
    spawns = (ROOT / 'npc/custom/bestiary_spawns.txt').read_text(encoding='utf-8')
    listed = [int(i) for i in re.findall(r'\d+', spawns.split('setarray $@BestMobs,')[1].split(';')[0])]
    found = {}
    for mob_id in listed:   # bestiary_spawns.txt lists them by level, lowest first
        mob = mobs[mob_id]
        for drop in mob.get('Drops') or []:
            card = cards.get(drop['Item'])
            if card is None or not any(first <= card <= last for first, last in RANGES):
                continue
            element, size, mvp = found.get(card, (ELEMENTS.index(mob.get('Element', 'Neutral')),
                                                  SIZES.index(mob.get('Size', 'Small')), 0))
            found[card] = (element, size, mvp or int(mob.get('MvpExp', 0) > 0))
    lines = ['//===== Album cards =========================================',
             '//= Written by deploy/album/build.py: the cards the card album (album.txt) takes, each as 1 + its',
             "//= monster's element + 10 * its size + 30 if an MVP drops it. Don't edit it; rerun the script after the",
             "//= bestiary's.",
             '//============================================================', '',
             '-\tscript\tAlbum Cards\t-1,{', '\tend;', '', 'OnInit:']
    lines += ['\t$@AlbCard[%d] = %d;' % (card, 1 + e + 10 * s + 30 * m) for card, (e, s, m) in sorted(found.items())]
    lines += ['\tend;', '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('%d cards written' % len(found))
    sets = write_sets(mobs, cards, names)
    write_books(sets, mobs, cards)
    album = ''.join((ROOT / 'npc/custom' / name).read_text(encoding='utf-8')
                    for name in ('album.txt', 'album_sets.txt'))
    for name, args in re.findall(r'callfunc "F_AlbSet", \d+, "([^"]+)", "[^"]+", ((?:[^;])+);', album):
        missing = [int(card) for card in re.findall(r'\d+', args)[3:] if int(card) not in found]
        if missing:
            raise SystemExit('%s has cards no monster in the bestiary drops: %s' % (name, missing))
    write_bonuses(found)


if __name__ == '__main__':
    main()
