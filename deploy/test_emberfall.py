"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import deque
from pathlib import Path

from stars.build import map_cells

SCRIPT = Path(__file__).resolve().parents[1] / 'npc/custom/emberfall.txt'
SPAWNS = SCRIPT.with_name('act1.txt')
WALKABLE = 0, 3, 6


class EmberfallTests(unittest.TestCase):
    def test_walking_fire_should_go_round_on_walkable_cells_when_given_its_path(self):
        script = SCRIPT.read_text(encoding='utf-8')
        path = [divmod(int(n), 1000)
                for n in re.search(r'setarray \.Path, ([\d,\s]+);', script)[1].split(',')]
        width, _, cells = map_cells('a1_ember02')
        for (x, y), (next_x, next_y) in zip(path, path[1:] + path[:1]):
            self.assertIn(cells[y * width + x], WALKABLE, (x, y))
            self.assertLessEqual(max(abs(next_x - x), abs(next_y - y)), 7, (x, y))

    def test_homes_should_be_where_a_kind_spawns_when_given_the_welded_monsters(self):
        script = SCRIPT.read_text(encoding='utf-8')
        kinds = re.search(r'setarray \.Kind, ([\d, ]+);', script)[1].split(', ')
        homes = {axis: {int(at) // 5: row.split(', ') for at, row in re.findall(
            r'setarray \.Home%s\[(\d+)\], ([\d, ]+);' % axis, script)} for axis in 'XY'}
        spawned = {}
        for x, y, mob in re.findall(r'^a1_ember01,([1-9]\d*),(\d+),\d+,\d+\tmonster\t[^\t]+\t(\d+),',
                                    SPAWNS.read_text(encoding='utf-8'), re.M):
            spawned.setdefault(mob, []).append((x, y))
        self.assertEqual({kinds[k]: list(zip(xs, homes['Y'][k])) for k, xs in homes['X'].items()}, spawned)

    def test_cold_vents_should_be_in_reach_of_the_warning_when_given_any_cell_the_breath_hits(self):
        script = SCRIPT.read_text(encoding='utf-8')
        warning = int(re.search(r'\.BreathWarns = (\d+);', script)[1])
        vents = [(int(x), int(y)) for x, y in re.findall(r'a1_ember03,(\d+),(\d+),4\tduplicate\(ColdVent\)', script)]
        width, height, cells = map_cells('a1_ember03')
        steps = {vent: 0 for vent in vents}
        queue = deque(vents)
        while queue:
            x, y = queue.popleft()
            for cell in ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                if (cell not in steps and 0 <= cell[0] < width and 0 <= cell[1] < height
                        and cells[cell[1] * width + cell[0]] in WALKABLE):
                    steps[cell] = steps[x, y] + 1
                    queue.append(cell)
        self.assertTrue(set(vents) <= {cell for cell in steps if cells[cell[1] * width + cell[0]] in WALKABLE})
        safe = [tuple(map(int, area)) for area in re.findall(
            r'distance\(getarg\(0\), getarg\(1\), (\d+), (\d+)\) <= (\d+)', script)]
        self.assertEqual(len(safe), 2)  # the way in and the Heartfire's chamber
        # A player walks a cell in 0.15 seconds without any speed bonus, and a vent covers 4 cells around it.
        exposed = {cell: n for cell, n in steps.items()
                   if all(max(abs(cell[0] - x), abs(cell[1] - y)) > reach for x, y, reach in safe)}
        self.assertLessEqual((max(exposed.values()) - 4) * 0.15, warning)
