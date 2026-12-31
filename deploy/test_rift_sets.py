"""Checks the card album's Rift Collections (deploy/album/rift_sets.py, board #331) and the cards of the rifts' kinds of
monsters (deploy/cards/kinds.py)."""
import importlib.util
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy/album'))
import build as album  # noqa: E402
import rift_sets  # noqa: E402
import sets  # noqa: E402

_spec = importlib.util.spec_from_file_location('card_kinds', ROOT / 'deploy/cards/kinds.py')
kinds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kinds)

ITEMS, IDS = kinds.hunt.item_table()
MOBS = kinds.bestiary.monsters()
CARDS = {name: i for name, i in IDS.items() if ITEMS[i].get('Type') == 'Card'}
NAMES = {i: ITEMS[i]['Name'] for i in CARDS.values()}
LIVING = rift_sets.living()[0]
SCRIPT = (ROOT / 'npc/custom/album_sets.txt').read_text(encoding='utf-8')
HEADING = len(sets.ACTS) + 1 + sets.GROUPS.index('Rift Collections')


def script_sets():
    """{set: (heading, regular cards, rare or boss cards)} in album_sets.txt."""
    out = {}
    for heading, name, count, cards in re.findall(
            r'"F_AlbSet", (\d+), "([^"]+)", "[^"]+", (\d+), 0, 0, ([\d,\s]+);', SCRIPT):
        found = [int(card) for card in re.findall(r'\d+', cards)]
        out[name] = int(heading), found[:int(count)], found[int(count):]
    return out


def card_of(mob):
    return next((CARDS[drop['Item']] for drop in mob.get('Drops') or [] if drop['Item'] in CARDS), None)


class RiftSetTests(unittest.TestCase):
    def test_every_rift_card_should_be_in_exactly_one_set_when_given_the_rifts_monsters(self):
        found = Counter(card for _, regular, rare in script_sets().values() for card in regular + rare)
        dropped = {card_of(MOBS[mob]) for mob in LIVING} - {None}

        self.assertEqual({card: found[card] for card in dropped if found[card] != 1}, {})
        self.assertGreater(len(dropped), 880)

    def test_every_rift_collection_should_have_enough_cards_when_given_the_script(self):
        rifts = {name: parts for name, parts in script_sets().items() if parts[0] == HEADING}

        self.assertEqual(set(rifts), {*rift_sets.FAMILIES, *rift_sets.PLACES})
        for name, (_, regular, rare) in rifts.items():
            with self.subTest(name):
                self.assertGreaterEqual(len(regular), rift_sets.LEAST_REGULAR)
                self.assertGreaterEqual(len(regular + rare), rift_sets.LEAST)

    def test_every_kind_should_be_a_rare_card_of_its_kins_set_when_both_live_in_the_rifts(self):
        home = {card: (name, card in regular) for name, (_, regular, rare) in script_sets().items()
                for card in regular + rare}
        by_aegis = {mob['AegisName']: mob for mob in MOBS.values()}
        checked = 0
        for mob_id in LIVING:
            base = rift_sets.base_of(MOBS[mob_id], by_aegis)
            if base is None or base['Id'] not in LIVING or card_of(base) is None:
                continue
            # The two cards that Act 4's sets hold keep them; their kinds have a Rift Collection.
            place = home[card_of(base)][0]
            if place in rift_sets.FAMILIES or place in rift_sets.PLACES:
                checked += 1
                self.assertEqual(home[card_of(MOBS[mob_id])], (place, False), MOBS[mob_id]['Name'])
        self.assertGreater(checked, 250)

    def test_placed_should_keep_a_card_where_it_was_listed_when_the_rifts_changed(self):
        listed, home = rift_sets.listed, {card.id: name for name, found in self.placed().items() for card in found}
        self.addCleanup(setattr, rift_sets, 'listed', listed)
        moved = next(card for card, name in home.items() if name == 'Amatsu')
        rift_sets.listed = lambda: {**home, moved: 'Payon', IDS['Poring_Card']: 'Payon'}

        found = {card.id: name for name, cards in self.placed().items() for card in cards}

        self.assertEqual((found[moved], found[IDS['Poring_Card']]), ('Payon', 'Poring Family'))

    @staticmethod
    def placed():
        areas = sets.area_cards(sets.spawns_by_map(MOBS), MOBS, CARDS)
        held = {card for regular, bosses in areas for card in regular + bosses}
        return rift_sets.placed(MOBS, CARDS, NAMES, held, sets.bestiary.is_boss)

    def test_master_list_should_match_the_script_when_called(self):
        listed = {}
        for card, name in rift_sets.listed().items():
            listed.setdefault(name, []).append(card)

        self.assertEqual(listed, {name: regular + rare for name, (heading, regular, rare) in script_sets().items()
                                  if heading == HEADING}, 'rerun python deploy/album/build.py')

    def test_sets_should_have_names_and_titles_of_their_own_when_given_every_set(self):
        rifts = [(name, title) for heading, name, title, *_ in sets.AREAS if heading == HEADING]
        titles = Counter(title for _, _, title, *_ in sets.AREAS) + Counter(title for _, title, _ in sets.ACTS)
        names = Counter(name for _, name, *_ in sets.AREAS)

        self.assertEqual([pair for pair in rifts if names[pair[0]] > 1 or titles[pair[1]] > 1], [])

    def test_sets_should_keep_their_places_when_an_area_is_added(self):
        """Accounts (#LegacyAlb) and Regional Albums know a set by its place in the list."""
        self.assertEqual([i for i, (heading, *_) in enumerate(sets.AREAS) if heading == HEADING], [*range(85, 138), 143])

    def test_ranges_should_match_the_album_script_when_given_album_txt(self):
        script = (ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
        first, last = (re.search(r'setarray \$@Card%s, ([\d, ]+);' % which, script)[1] for which in ('First', 'Last'))

        self.assertEqual((first, last), tuple(', '.join(str(ids[i]) for ids in album.RANGES) for i in (0, 1)))


class KindTests(unittest.TestCase):
    def test_every_kind_in_the_rifts_should_have_a_card_when_given_the_spawns(self):
        self.assertEqual(sorted(kinds.MONSTERS),
                         sorted(mob for mob in LIVING if re.match(r'C[1245]_', MOBS[mob]['AegisName'])),
                         'add the new ones at the end of MONSTERS in deploy/cards/kinds.py')

    def test_written_cards_should_match_their_kin_when_called(self):
        stale = "the kinds' cards are stale: run python deploy/cards/kinds.py"
        found = kinds.cards(ITEMS, IDS)

        self.assertIn(kinds.item_db_block(found), kinds.foils.ITEM_DB.read_text(encoding='utf-8'), stale)
        self.assertIn(kinds.item_info_block(found), kinds.foils.ITEM_INFO.read_bytes().decode('cp949'), stale)
        text = kinds.CARDS_MD.read_text(encoding='utf-8')
        self.assertEqual(kinds.with_table(text), text, stale)
        for card, _, _, _, mob in found:
            self.assertEqual(card_of(MOBS[mob['Id']]), card, mob['Name'])

    def test_slot_should_be_any_equipment_when_a_card_fits_everything(self):
        anywhere = {'Name': 'A', 'Locations': dict.fromkeys(('Head_Top', 'Armor', 'Right_Hand'), True)}
        hats = {**anywhere, 'Locations': dict.fromkeys(('Head_Top', 'Head_Mid', 'Head_Low'), True)}

        self.assertIn('Compound on:^6666CC Any equipment^', kinds.item_info_block([(1, anywhere, [])]))
        self.assertIn('Compound on:^6666CC Headgear^', kinds.item_info_block([(1, hats, [])]))

    def test_joined_should_raise_an_amount_where_it_stands_when_the_card_gives_it_already(self):
        added = [(6, 'bonus bFlee,{};', 'FLEE +{}'), (2, 'bonus bFlee2,{};', 'Perfect Dodge +{}')]

        self.assertEqual(kinds.joined(added, ['bonus bLuk,6;', 'bonus bFlee2,6;'], ['LUK +6', 'Perfect Dodge +6']),
                         (['bonus bFlee,6;', 'bonus bLuk,6;', 'bonus bFlee2,8;'],
                          ['FLEE +6', 'LUK +6', 'Perfect Dodge +8']))

    def test_description_should_leave_out_sets_and_item_lines_when_given_an_official_entry(self):
        entry = ('[1] = {\n\tidentifiedDescriptionName = { "MATK +5", "___", "When equipped with X Card:", "MATK +9", '
                 '"___", "^0000CCType:^000000 Card" },')

        self.assertEqual(kinds.description(entry), ['MATK +5'])


if __name__ == '__main__':
    unittest.main()
