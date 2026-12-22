"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells

CUSTOM = Path(__file__).resolve().parents[1] / 'npc/custom'
WALKABLE = 0, 3, 6


class HangmansGroveTests(unittest.TestCase):
    def setUp(self):
        self.script = (CUSTOM / 'hangmans_grove.txt').read_text(encoding='utf-8')

    def numbers(self, name):
        return [int(n) for n in re.search(r'\.%s(?:,| =) ([\d, ]+);' % name, self.script)[1].split(',')]

    def test_npcs_and_hoods_should_stand_on_walkable_cells_when_given_their_places(self):
        width, _, cells = map_cells('a1_fild09')
        places = re.findall(r'^a1_fild09,(\d+),(\d+),\d\t(?:script|duplicate\(\w+\))\t(?!#gnoose)', self.script, re.M)
        self.assertGreater(len(places), 20)
        for x, y in ((int(x), int(y)) for x, y in places):
            self.assertIn(cells[y * width + x], WALKABLE, (x, y))
        # Where the Hangman steps out from is written twice: here and in the hoods' own lines.
        hoods = re.findall(r'^a1_fild09,(\d+),(\d+),\d\tduplicate\(HoodedMan\)', self.script, re.M)
        [row] = self.numbers('HoodY')
        self.assertEqual([(int(x), int(y)) for x, y in hoods], [(x, row) for x in self.numbers('HoodX')])

    def test_hanging_trees_should_spawn_inside_the_walk_when_given_their_spawn_boxes(self):
        west, south, east, north = self.numbers('Walk')
        spawns = (CUSTOM / 'act1.txt').read_text(encoding='utf-8')
        boxes = re.findall(r'^a1_fild09,(\d+),(\d+),(\d+),(\d+)\tmonster\tHanging Tree\t', spawns, re.M)
        self.assertEqual(len(boxes), 3)
        for x, y, across, up in (map(int, box) for box in boxes):
            self.assertTrue(west <= x - across and x + across <= east and south <= y - up and y + up <= north, (x, y))


if __name__ == '__main__':
    unittest.main()
