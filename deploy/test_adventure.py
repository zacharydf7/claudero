"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('adventure_build',
                                               Path(__file__).resolve().parent / 'adventure' / 'build.py')
adventure = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(adventure)


class StringsTests(unittest.TestCase):
    def test_strings_should_join_concatenated_pieces_when_given_a_list_of_arguments(self):
        self.assertEqual(adventure.strings('"a", "b " +\n\t\t"c", "d \\"e\\""'), ['a', 'b c', 'd "e"'])


class VenturesTests(unittest.TestCase):
    VENTURES = adventure.ventures()

    def test_ventures_should_list_every_venture_the_scripts_set_up_when_called(self):
        script = (adventure.ROOT / 'npc/custom/ventures.txt').read_text(encoding='utf-8')
        setup = script[script.index('function\tscript\tF_VenSetup'):]
        numbers = {int(n) for n in re.findall(r'\tcase (\d+):', setup[:setup.index('\n}\n')])} | {3}
        self.assertEqual([v['id'] for v in self.VENTURES], sorted(numbers))

    def test_ventures_should_give_each_its_uniques_and_five_stars_when_called(self):
        for v in self.VENTURES:
            self.assertTrue(v['uniques'] and v['chase']['name'], v['name'])
            self.assertEqual(len(v['stars']), 5, v['name'])
            self.assertTrue(all(v['stars']), v['name'])

    def test_ventures_should_read_the_normal_levels_when_the_entrance_offers_a_normal_run(self):
        levels = {v['id']: v['levels'] for v in self.VENTURES}
        self.assertEqual(levels[1], [15, 25])
        self.assertIsNone(levels[5])

    def test_ventures_should_read_the_waypoint_when_the_entrance_asks_for_one(self):
        waypoints = {v['id']: v['waypoint'] for v in self.VENTURES}
        self.assertEqual(waypoints[1], {'var': '#A1Waypoints', 'bit': 2, 'name': 'Wolfrun Hills'})
        self.assertIsNone(waypoints[3])

    def test_written_files_should_match_the_scripts_when_called(self):
        written = json.loads(adventure.JSON_OUT.read_text(encoding='utf-8'))
        self.assertEqual(written, {'ventures': self.VENTURES}, 'rerun python deploy/adventure/build.py')
        self.assertEqual(adventure.NPC_OUT.read_text(encoding='utf-8'), adventure.npc_text(self.VENTURES),
                         'rerun python deploy/adventure/build.py')


if __name__ == '__main__':
    unittest.main()
