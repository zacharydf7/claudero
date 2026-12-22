"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import deque
from pathlib import Path

from stars.build import map_cells

SCRIPT = Path(__file__).resolve().parents[1] / 'npc/custom/rotwood_den.txt'
WALKABLE = 0, 3, 6
LONGEST_WALK = 14  # what a monster walks around a corner (OFFICIAL_WALKPATH, src/map/unit.cpp)


class ShiftBellTests(unittest.TestCase):
    def test_wave_routes_should_be_short_enough_to_walk_when_given_every_way_in(self):
        script = SCRIPT.read_text(encoding='utf-8')
        width, _, cells = map_cells('a1_den')

        def numbers(pattern):
            return [int(n) for n in re.search(pattern, script)[1].split(',')]

        def around(x, y, reach):
            """The walkable cells within `reach` of x,y."""
            return [(i, j) for i in range(x - reach, x + reach + 1) for j in range(y - reach, y + reach + 1)
                    if cells[j * width + i] in WALKABLE]

        def walks(start):
            """How many cells each cell within LONGEST_WALK of `start` is from it."""
            found, queue = {start: 0}, deque([start])
            while queue:
                x, y = queue.popleft()
                for i, j in around(x, y, 1):
                    corners_free = all(cells[b * width + a] in WALKABLE for a, b in ((i, y), (x, j)))
                    if (i, j) not in found and corners_free and found[x, y] < LONGEST_WALK:
                        found[i, j] = found[x, y] + 1
                        queue.append((i, j))
            return found

        [bell_x], [bell_y], [dig_x], [dig_y] = (numbers(r'\t\.%s = (\d+);' % n)
                                                for n in ('BellX', 'BellY', 'DigX', 'DigY'))
        dig_east, dig_north = map(int, re.search(r'\.@x < (\d+) \|\| \.@y < (\d+)\) \{\s*callfunc "F_HWWalk", \.@gid, '
                                                 r'\.DigX', script).groups())
        to_dig = walks((dig_x, dig_y))
        to_bell = [walks(cell) for cell in around(bell_x, bell_y, 1)]
        self.assertTrue(all((dig_x, dig_y) in goal for goal in to_bell))
        ways_in = list(zip(*(numbers(r'setarray \.Mouth%s, ([\d, ]+);' % axis) for axis in 'XY')))
        self.assertEqual(len(ways_in), 3)
        for way in ways_in:
            for x, y in around(*way, 4):
                goals = [to_dig] if x < dig_east or y < dig_north else to_bell
                self.assertTrue(all((x, y) in goal for goal in goals), (x, y))


if __name__ == '__main__':
    unittest.main()
