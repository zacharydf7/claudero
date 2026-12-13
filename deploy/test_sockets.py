"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import sys
import unittest
from pathlib import Path

import yaml

DEPLOY = Path(__file__).resolve().parent
sys.path.insert(0, str(DEPLOY))
_spec = importlib.util.spec_from_file_location('sockets_build', DEPLOY / 'sockets' / 'build.py')
sockets = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sockets)


def item(item_id, kind, slots=0, *locations):
    return {'Id': item_id, 'AegisName': 'Item_%d' % item_id, 'Type': kind, 'Slots': slots,
            'Locations': {location: True for location in locations or ('Right_Hand',)}}


class UniqueChainsTests(unittest.TestCase):
    def test_unique_chains_should_number_copies_by_slot_count_when_given_weapon(self):
        chains = sockets.unique_chains({61001: item(61001, 'Weapon', 2)})

        self.assertEqual(chains, [(61001, [(3, 680013, False), (4, 680014, False)])])

    def test_unique_chains_should_stop_at_three_slots_when_given_body_armor(self):
        chains = sockets.unique_chains({62001: item(62001, 'Armor', 0, 'Armor')})

        self.assertEqual([slots for slots, _, _ in chains[0][1]], [1, 2, 3])

    def test_unique_chains_should_stop_at_two_slots_when_given_accessory(self):
        chains = sockets.unique_chains({61002: item(61002, 'Armor', 1, 'Both_Accessory')})

        self.assertEqual(chains, [(61002, [(2, 680022, False)])])

    def test_unique_chains_should_skip_item_when_given_shadow_gear_full_weapon_or_other_item(self):
        custom = {61003: item(61003, 'ShadowGear', 0, 'Shadow_Armor'), 61004: item(61004, 'Weapon', 4),
                  60001: item(60001, 'Weapon')}

        self.assertEqual(sockets.unique_chains(custom), [])


class SocketsScriptTests(unittest.TestCase):
    def test_sockets_script_should_lead_old_copy_to_new_copy_with_one_more_slot_when_given_unique(self):
        uniques = sockets.unique_chains({61001: item(61001, 'Weapon', 2)})

        script = sockets.sockets_script(uniques, uniques)

        self.assertIn('setarray .From, 61001, 680013, 610013;', script)
        self.assertIn('setarray .To, 680013, 680014, 680014;', script)


class CopiesTests(unittest.TestCase):
    def test_copies_should_name_original_after_aegis_name_when_given_unique(self):
        lines = sockets.copies({61001: item(61001, 'Weapon', 3)}, [(61001, [(4, 680014, False)])], True)

        self.assertEqual(lines[:3], ['  - Id: 680014', '    AegisName: Item_61001_S4', '    Original: Item_61001'])

    def test_copies_should_alias_new_copy_when_given_old_copy(self):
        lines = sockets.copies({61001: item(61001, 'Weapon', 3)}, [(61001, [(4, 610014, False)])], True, True)

        self.assertEqual(lines[:4], ['  - Id: 610014', '    AegisName: Item_61001_S4_Old',
                                     '    AliasName: Item_61001_S4', '    Original: Item_61001'])

    def test_copies_should_leave_out_original_when_given_armor_base(self):
        lines = sockets.copies({2301: item(2301, 'Armor', 0, 'Armor')}, [(2301, [(1, 65001, False)])], False)

        self.assertFalse(any('Original' in line for line in lines))


class SocketedUniquesTests(unittest.TestCase):
    def test_item_db_should_have_every_unique_copy_when_called(self):
        # deploy/uniques/build.py runs deploy/sockets/build.py, so a new unique or set piece gets its copies there.
        custom = {entry['Id']: entry for entry in
                  yaml.safe_load(sockets.ITEM_DB.read_text(encoding='utf-8'))['Body']}
        for base, steps in sockets.unique_chains(custom):
            for _, copy, _ in steps:
                with self.subTest(copy=copy):
                    self.assertEqual(custom.get(copy, {}).get('Original'), custom[base]['AegisName'])

    def test_item_db_should_keep_every_old_copy_after_its_new_copy_when_called(self):
        # The engine resolves an AliasName while loading, so an old copy listed before its new copy fails to load.
        body = yaml.safe_load(sockets.ITEM_DB.read_text(encoding='utf-8'))['Body']
        index = {entry['Id']: i for i, entry in enumerate(body)}
        chains = sockets.unique_chains({entry['Id']: entry for entry in body})
        for (_, steps), (_, old_steps) in zip(chains, sockets.old_chains(chains)):
            for (_, copy, _), (_, old, _) in zip(steps, old_steps):
                with self.subTest(old=old):
                    self.assertEqual(body[index[old]].get('AliasName'), body[index[copy]]['AegisName'])
                    self.assertGreater(index[old], index[copy])


class PutBlockTests(unittest.TestCase):
    def test_put_block_should_add_comma_to_entry_before_block_when_given_text_without_block(self):
        before = 'tbl = {\r\n\t[1] = {\r\n\t}\r\n'

        text = sockets.put_block(before + '}', '-- a', '-- b', '-- a\r\n-- b\r\n', len(before))

        self.assertEqual(text, 'tbl = {\r\n\t[1] = {\r\n\t},\r\n-- a\r\n-- b\r\n}')

    def test_put_block_should_add_comma_to_entry_before_block_when_given_text_with_block(self):
        text = sockets.put_block('\t}\r\n-- a\r\nold\r\n-- b\r\n}', '-- a', '-- b\r\n', '-- a\r\nnew\r\n-- b\r\n', 0)

        self.assertEqual(text, '\t},\r\n-- a\r\nnew\r\n-- b\r\n}')

    def test_put_block_should_leave_entry_unchanged_when_given_entry_with_comma(self):
        text = sockets.put_block('\t},\r\n-- a\r\nold\r\n-- b\r\n}', '-- a', '-- b\r\n', '-- a\r\nnew\r\n-- b\r\n', 0)

        self.assertEqual(text, '\t},\r\n-- a\r\nnew\r\n-- b\r\n}')


if __name__ == '__main__':
    unittest.main()
