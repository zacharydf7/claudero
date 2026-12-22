"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells

SCRIPT = Path(__file__).resolve().parents[1] / 'npc/custom/mirefen.txt'
WALKABLE = 0, 3, 6


class MirelightTests(unittest.TestCase):
    def test_light_routes_should_be_walkable_step_by_step_when_given_all_ten(self):
        script = SCRIPT.read_text(encoding='utf-8')
        steps = int(re.search(r'\.Steps = (\d+);', script)[1])
        xs, ys = ([int(n) for n in re.search(r'setarray \.Route%s, ([\d,\s]+);' % axis, script)[1].split(',')]
                  for axis in 'XY')
        self.assertEqual((len(xs), len(ys)), (10 * steps, 10 * steps))
        width, _, cells = map_cells('a1_fild08')
        for start in range(0, 10 * steps, steps):
            points = list(zip(xs, ys))[start:start + steps]
            route = [point for point in points if point != (0, 0)]
            self.assertEqual(points[:len(route)], route)
            for x, y in route:
                self.assertIn(cells[y * width + x], WALKABLE, (x, y))
            for (x, y), (next_x, next_y) in zip(route, route[1:]):
                self.assertLessEqual(max(abs(next_x - x), abs(next_y - y)), 7, (x, y))
