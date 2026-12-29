"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('loot_filter', Path(__file__).resolve().parent / 'loot_filter.py')
loot_filter = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(loot_filter)

ENGINE = (loot_filter.ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
COMMANDS = (loot_filter.ROOT / 'npc/custom/commands.txt').read_text(encoding='utf-8')
PORTAL = (loot_filter.ROOT / 'portal/src/lootFilter.ts').read_text(encoding='utf-8')


class LootFilterTests(unittest.TestCase):
    SCRIPT, DATA = loot_filter.render()
    ITEMS = loot_filter.load('item_db')
    GROUPS = {int(first) + i: int(group) for first, groups in re.findall(r'\$@LootGroup\[(\d+)], (.*);', SCRIPT)
              for i, group in enumerate(groups.split(', '))}
    QUESTS = {int(at) // loot_filter.QUEST_ITEM_MOST: [int(item) for item in items.split(', ')]
              for at, items in re.findall(r'\$@QuestItem\[(\d+)], (.*);', SCRIPT)}

    def test_files_should_be_up_to_date_when_built_from_the_databases_and_scripts(self):
        for path, text in ((loot_filter.OUT, self.SCRIPT), (loot_filter.JSON_OUT, self.DATA)):
            self.assertEqual(path.read_text(encoding='utf-8'), text, 'rerun python deploy/loot_filter.py')

    def test_groups_should_leave_out_what_nobody_should_lose_when_a_whole_group_is_filtered(self):
        named = {self.ITEMS[item]['Name']: group for item, group in self.GROUPS.items()}
        self.assertEqual(named['Jellopy'], loot_filter.MATERIAL)
        self.assertEqual(named['Fresh Fish'], loot_filter.CONSUMABLE)
        # Willow's, whose card our mob_db changes
        self.assertEqual(named['Solid Trunk'], loot_filter.MATERIAL)
        for name in ('Health Potion', 'Fly Wing', 'Oridecon', 'Elunium', 'Old Blue Box'):
            self.assertEqual(named[name], loot_filter.BY_NAME, name)
        # Keys and zeny, and a Poring Card
        self.assertFalse(self.GROUPS.keys() & {*loot_filter.NEVER, 4001})

    def test_items_should_be_unsold_when_shops_do_not_buy_them(self):
        unsold = {self.ITEMS[item]['Name'] for item in json.loads(self.DATA)['unsold']}
        # A sell price of 0, and an item marked as not for sale
        self.assertLessEqual({'Silver Arrow', 'Awakening Shard'}, unsold)
        self.assertFalse({'Jellopy', 'Fly Wing'} & unsold)

    def test_menus_should_lift_the_loop_guard_when_a_filter_is_full(self):
        self.assertRegex(COMMANDS, r'\nOnLootFilter:\n\tfreeloop\(1\);')

    def test_quest_items_should_be_ones_the_filter_covers_when_given_every_quest(self):
        self.assertTrue(self.QUESTS)
        for quest, items in self.QUESTS.items():
            self.assertLessEqual(len(items), loot_filter.QUEST_ITEM_MOST, quest)
            self.assertLessEqual(set(items), self.GROUPS.keys(), quest)

    def test_limits_should_agree_in_the_engine_the_scripts_and_the_portal_when_given_their_settings(self):
        def engine(name):
            return int(re.search(rf'\b{name} = (\d+);', ENGINE)[1])

        self.assertEqual(engine('QUEST_ITEM_MOST'), loot_filter.QUEST_ITEM_MOST)
        for name, variable, constant in (('LOOT_KEEP_NONE', 'KeepNone', 'KEEP_NONE'),
                                         ('LOOT_KEEP_MOST', 'KeepMost', 'MAX_LOOT_KEEP'),
                                         ('LOOT_ITEM_MOST', 'ItemMost', 'MAX_LOOT_ITEMS')):
            self.assertIn(f'\t.{variable} = {engine(name)};', COMMANDS)
            self.assertIn(f'const {constant} = {engine(name)};', PORTAL)
        most = re.search(r'\t\.KeepUpTo = (\d+);', COMMANDS)[1]
        self.assertIn(f'const MAX_LOOT_HELD = {most};', PORTAL)

    def test_settings_should_name_the_same_variables_when_the_engine_the_scripts_and_the_portal_use_them(self):
        variables = re.findall(r'"(\w+)"', re.search(r'setarray \$@LootVar\$,(.*?);', COMMANDS, re.S)[1])
        for variable in variables:
            self.assertIn(f'"{variable}"', ENGINE)
        kinds = re.findall(r'\{ key: "(\w+)", label: "([\w ]+)" }', PORTAL)
        script = [re.findall(r'"([\w ]+)"', re.search(rf'setarray \.@{name}\$, ("Gear"|"Loot gear")(.*?);', COMMANDS)[0])
                  for name in ('var', 'name')]
        self.assertEqual(kinds, list(zip(*script)))
        portal = {f'Loot{kind}{part}' for kind, _ in kinds for part in ('Keep', 'Rest')}
        portal |= set(re.findall(r'\["(Loot\w+)", ', PORTAL))
        self.assertEqual(portal, set(variables))


if __name__ == '__main__':
    unittest.main()
