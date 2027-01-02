"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('obtainable_build',
                                               Path(__file__).resolve().parent / 'obtainable' / 'build.py')
obtainable = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(obtainable)


class ObtainableTests(unittest.TestCase):
    DATA = json.loads(obtainable.JSON_OUT.read_text(encoding='utf-8'))
    HIDDEN_ITEMS = set(DATA['hidden']['items'])
    HIDDEN_MONSTERS = set(DATA['hidden']['monsters'])

    def test_written_file_should_show_items_with_a_source_when_given_drops_shops_and_random_rewards(self):
        # Jellopy (drops), a tier unique and its socketed copy, a charm, a Venture's unique, gear only the loot's bases
        # give (Arm Guard) and a starting item (Adventurer's Traveling Clothes).
        for item in (909, 61001, 680012, 64101, 61470, 2117, 2393):
            self.assertNotIn(item, self.HIDDEN_ITEMS, item)

    def test_written_file_should_hide_items_nothing_gives_when_given_undropped_mythics(self):
        self.assertLessEqual({66001, 66002, 66003, 66004}, self.HIDDEN_ITEMS)   # none drops yet (MYTHICS.md)

    def test_written_file_should_hide_items_nothing_gives_when_given_the_walking_fires_cells(self):
        # ember_hollow.txt's .Path holds cells as x * 1000 + y, and these are also the IDs of official items.
        self.assertLessEqual({312204, 312206, 313330}, self.HIDDEN_ITEMS)

    def test_written_file_should_hide_items_nothing_gives_when_given_round_amounts_of_exp_and_zeny(self):
        self.assertLessEqual({420000, 500000, 600000}, self.HIDDEN_ITEMS)
        self.assertFalse({820000, 840000} & self.HIDDEN_ITEMS)   # monsters drop these two

    def test_written_file_should_show_this_servers_monsters_when_given_ones_only_scripts_spawn(self):
        # A Venture boss (Dreadmare) and a spawned one (Poring) show; Santa Poring, which nothing spawns here, doesn't.
        self.assertNotIn(31424, self.HIDDEN_MONSTERS)
        self.assertNotIn(1002, self.HIDDEN_MONSTERS)
        self.assertIn(1062, self.HIDDEN_MONSTERS)

    def test_written_file_should_hide_monsters_when_they_are_only_how_a_thing_looks(self):
        self.assertLessEqual({31676, 30900}, self.HIDDEN_MONSTERS)   # the Small Country's mountain, a crate in Morrow
        # The Powder Keg, a Training Dummy and the Straw Boss, whose HP their scripts raise, and a Mothlight
        self.assertEqual({31746, 31757, 31913, 31713} & self.HIDDEN_MONSTERS, set())

    def test_written_file_should_hide_monsters_and_their_cards_when_their_dungeon_is_not_open_yet(self):
        self.assertLessEqual(set(range(31820, 31840)), self.HIDDEN_MONSTERS)
        self.assertLessEqual(set(range(63400, 63420)), self.HIDDEN_ITEMS)   # Gloamhaven Manor's cards (#269)

    def test_written_file_should_give_christmas_its_own_when_given_its_monsters_and_cards(self):
        christmas = self.DATA['events']['christmas']
        self.assertIn(31065, christmas['monsters'])   # Krampus
        self.assertIn(60016, christmas['items'])      # Candy Cane, from Santa Claus only
        self.assertNotIn(1002, christmas['monsters'])
        self.assertNotIn(909, christmas['items'])

    def test_calendar_should_end_only_items_santa_and_the_elf_alone_give_when_given_christmas(self):
        # events.ts's CALENDAR lists what ends with Christmas (#179): each must be the event's own, dropped by no
        # monster, and given by no loot, chest or present of the event's (christmas.txt's "Event loot" part).
        events = (obtainable.SRC / 'events.ts').read_text(encoding='utf-8')
        ends = [int(n) for found in re.findall(r'ends: \[([^\]]*)\]', events) for n in re.findall(r'\d+', found)]
        self.assertTrue(ends)
        dropped = {drop[0] for monster in json.loads((obtainable.SRC / 'database.json').read_text(encoding='utf-8'))
                   ['monsters'] for drop in monster['drops']}
        script = (obtainable.ROOT / 'npc/custom/christmas.txt').read_text(encoding='utf-8')
        loot = script[script.index('//===== Event loot'):]
        ranges = [range(int(a), int(b) + 1) for a, b in re.findall(r'rand\((\d+), (\d+)\)', loot)]
        for item in ends:
            self.assertIn(item, self.DATA['events']['christmas']['items'], item)
            self.assertNotIn(item, dropped, item)
            self.assertIn(str(item), script[:script.index('//===== Event loot')], item)
            self.assertNotRegex(loot, r'\b%d\b' % item, item)
            self.assertFalse(any(item in given for given in ranges), item)

    def test_written_file_should_match_the_scripts_when_called(self):
        self.assertEqual(obtainable.JSON_OUT.read_text(encoding='utf-8'), obtainable.render(),
                         'rerun python deploy/obtainable/build.py')


if __name__ == '__main__':
    unittest.main()
