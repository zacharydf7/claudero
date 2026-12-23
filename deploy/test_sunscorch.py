"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells

SCRIPT = (Path(__file__).resolve().parents[1] / 'npc/custom/sunscorch.txt').read_text(encoding='utf-8')
WALKABLE = 0, 3, 6


def number(name):
    return int(re.search(r'\.%s = (\d+);' % name, SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.search(r'setarray %s, ([-\d,\s]+);' % re.escape(name), SCRIPT)[1].split(',')]


class SunClockTests(unittest.TestCase):
    def test_desert_days_should_fit_a_real_day_when_counted_from_midnight(self):
        self.assertEqual(24 * 60 % number('Day'), 0)

    def test_noon_glare_should_fall_in_the_hot_half_when_given_its_times(self):
        self.assertGreaterEqual(number('GlareAt'), number('HotAt'))
        self.assertLessEqual(number('GlareAt') + number('GlareFor'), number('Day'))


class GlintTests(unittest.TestCase):
    def test_glints_should_have_an_npc_each_when_numbered(self):
        found = [int(n) for n in re.findall(r'\tGlint#sg(\d+)\t', SCRIPT)]
        self.assertEqual(found, list(range(number('HazeGlints') + number('Glints'))))

    def test_glare_cells_should_be_walkable_and_clear_of_npcs_when_given_all(self):
        cells = list(zip(numbers('.GlintX'), numbers('.GlintY'), strict=True))
        self.assertGreaterEqual(len(cells), number('Glints'))
        width, _, grid = map_cells('a2_fild01')
        npcs = [(int(x), int(y)) for x, y in re.findall(r'^a2_fild01,(\d+),(\d+),\d+\t', SCRIPT, re.M)]
        for x, y in cells:
            with self.subTest(x=x, y=y):
                self.assertIn(grid[y * width + x], WALKABLE)
                self.assertGreaterEqual(min(max(abs(x - at[0]), abs(y - at[1])) for at in npcs), 5)


class SunRoadTests(unittest.TestCase):
    def test_plates_should_be_offered_in_the_order_they_turn_up_when_read_out(self):
        # Four from the scrap heaps, then the one in the Haze and the one the Packleader ate, as Nasrin quotes them
        quoted = dict.fromkeys(int(n) for n in re.findall(r'\$@SunPlate\$\[(\d)\]', SCRIPT))
        self.assertEqual(numbers('.Found')[4:], [*quoted])


if __name__ == '__main__':
    unittest.main()
