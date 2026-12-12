"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import sys
import unittest
from pathlib import Path

UNIQUES = Path(__file__).resolve().parent / 'uniques'
sys.path.insert(0, str(UNIQUES))
_spec = importlib.util.spec_from_file_location('uniques_build', UNIQUES / 'build.py')
uniques = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uniques)
TIER4 = uniques.tiers()[0][4]  # the lowest monster level of Tier 4


class FloorsTests(unittest.TestCase):
    def setUp(self):
        # No lower-tier items to lift the floors, so the tables apply.
        uniques._lift = {}

    def tearDown(self):
        uniques._lift = None

    def test_floors_should_raise_attack_and_weapon_level_when_given_weapon_under_tier_floor(self):
        bow = {'Type': 'Weapon', 'SubType': 'Bow', 'WeaponLevel': 2, 'Attack': 60}

        self.assertEqual(uniques.floors(bow, TIER4), {'WeaponLevel': 4, 'Attack': uniques.ATTACK_FLOOR['Bow'][3]})

    def test_floors_should_return_nothing_when_given_weapon_at_or_above_floor(self):
        bow = {'Type': 'Weapon', 'SubType': 'Bow', 'WeaponLevel': 4, 'Attack': uniques.ATTACK_FLOOR['Bow'][3]}

        self.assertEqual(uniques.floors(bow, TIER4), {})

    def test_floors_should_use_head_floor_when_given_multi_slot_headgear(self):
        mask = {'Type': 'Armor', 'Locations': {'Head_Mid': True, 'Head_Low': True}, 'Defense': 0}

        self.assertEqual(uniques.floors(mask, TIER4), {'Defense': uniques.DEFENSE_FLOOR['Head'][3]})

    def test_floors_should_return_nothing_when_given_accessory(self):
        ring = {'Type': 'Armor', 'Locations': {'Both_Accessory': True}}

        self.assertEqual(uniques.floors(ring, TIER4), {})


class LiftedTests(unittest.TestCase):
    SPEAR = ('Attack', '2hSpear')

    def test_lifted_should_raise_higher_tiers_to_strongest_lower_item_when_given_strong_lower_tier_item(self):
        lift = uniques.lifted([(2, self.SPEAR, 185), (4, self.SPEAR, 170)])
        self.assertEqual((lift[self.SPEAR, 2], lift[self.SPEAR, 4]), (uniques.table_floor(self.SPEAR, 2), 185))

    def test_lifted_should_keep_table_floor_when_given_lower_tier_items_under_it(self):
        lift = uniques.lifted([(1, self.SPEAR, 10), (3, self.SPEAR, 10)])
        self.assertEqual(lift[self.SPEAR, 3], uniques.table_floor(self.SPEAR, 3))

    def test_lifted_should_ignore_other_types_when_given_strong_item_of_another_type(self):
        lift = uniques.lifted([(1, ('Attack', 'Dagger'), 999), (4, self.SPEAR, 170)])
        self.assertEqual(lift[self.SPEAR, 4], uniques.table_floor(self.SPEAR, 4))


class StatLinesTests(unittest.TestCase):
    def test_stat_lines_should_insert_missing_stat_before_weight_when_called(self):
        lines = ['Class:^777777 Bow^000000', 'Attack:^CC0000 60^000000', 'Weight:^009900 50^000000']

        self.assertEqual(uniques.stat_lines(lines, {'Attack': 145, 'WeaponLevel': 4}),
                         ['Class:^777777 Bow^000000', 'Attack:^CC0000 145^000000', 'Weapon Level:^009900 4^000000',
                          'Weight:^009900 50^000000'])

    def test_stat_lines_should_append_stat_when_given_lines_without_weight(self):
        self.assertEqual(uniques.stat_lines(['Class:^777777 Bow^000000'], {'WeaponLevel': 4}),
                         ['Class:^777777 Bow^000000', 'Weapon Level:^009900 4^000000'])


if __name__ == '__main__':
    unittest.main()
