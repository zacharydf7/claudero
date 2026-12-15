"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('crafting_build',
                                               Path(__file__).resolve().parent / 'crafting' / 'build.py')
crafting = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(crafting)


class CraftingTests(unittest.TestCase):
    DATA = json.loads(crafting.render())

    def test_render_should_name_each_family_and_pad_its_weights_when_given_bonuses_txt(self):
        families = {family['name']: family for family in self.DATA['families']}
        stats = families['STR, AGI, VIT, INT, DEX, LUK']
        self.assertEqual(stats['options'], [3, 4, 5, 6, 7, 8])
        self.assertEqual(len(stats['weights']), 11)
        self.assertEqual(stats['ranges'][:2], [5, 10])
        # The skill power family takes its name from the comment over its S_Skill calls, and an Essence's no pool.
        self.assertTrue(families['Skill power']['skill'])
        self.assertEqual(families['Movement speed (+n%)']['weights'], [0] * 11)

    def test_render_should_read_the_artisans_tables_when_given_the_crafting_scripts(self):
        self.assertEqual(self.DATA['tierPrices'], [5000, 20000, 45000])
        self.assertEqual(self.DATA['catalysts'][0], [60186, [97, 107, 87]])
        self.assertEqual(self.DATA['offering'],
                         {'options': [242, 243, 244, 238], 'prices': [10000, 40000, 120000, 300000]})
        self.assertEqual(self.DATA['refine']['chance'][5], 75)
        self.assertEqual(self.DATA['materials']['seal'], 60056)

    def test_written_file_should_match_the_scripts_when_called(self):
        self.assertEqual(crafting.OUT.read_text(encoding='utf-8'), crafting.render(),
                         'portal/src/crafting.json is stale: run python deploy/crafting/build.py')


if __name__ == '__main__':
    unittest.main()
