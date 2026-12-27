"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells

CUSTOM = Path(__file__).resolve().parents[1] / 'npc/custom'
SCRIPT = (CUSTOM / 'tidefall.txt').read_text(encoding='utf-8')
SPAWNS = (CUSTOM / 'act3.txt').read_text(encoding='utf-8')
WALKABLE = 0, 3, 6


def numbers(name):
    return [int(n) for n in re.search(re.escape(name) + r', ([\d,\s]+);', SCRIPT)[1].split(',')]


class TidefallTests(unittest.TestCase):
    def test_rot_should_follow_the_causeways_when_it_spreads(self):
        width, _, cells = map_cells('a3_tide01')
        rings = [(int(x), int(y)) for x, y in
                 re.findall(r'^a3_tide01,(\d+),(\d+),4\tduplicate\(RingTree\)', SCRIPT, re.M)]
        self.assertEqual(len(rings), 15)

        def ring_at(x, y):
            return next((k for k, (rx, ry) in enumerate(rings) if max(abs(x - rx), abs(y - ry)) <= 12), None)

        links = set()
        for start, (rx, ry) in enumerate(rings):
            # Walk outward from the ring, and stop at the first other ring or once out on a bank.
            todo = [(x, y) for x in range(rx - 12, rx + 13) for y in range(ry - 12, ry + 13)
                    if cells[y * width + x] in WALKABLE]
            seen = set(todo)
            while todo:
                x, y = todo.pop()
                at = ring_at(x, y)
                if at not in (None, start):
                    links.add((start, at))
                    continue
                for step in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    wide = sum(cells[(step[1] + j) * width + step[0] + i] in WALKABLE
                               for i in range(-6, 7) for j in range(-6, 7))
                    if step not in seen and cells[step[1] * width + step[0]] in WALKABLE and (
                            ring_at(*step) is not None or wide < 128):
                        seen.add(step)
                        todo.append(step)
        spreads = {(start, to) for start, bits in enumerate(numbers('setarray .Next'))
                   for to in range(15) if bits & 1 << to}
        self.assertEqual(spreads, links)

    def test_tide_should_decide_for_every_monster_when_given_the_coasts_spawns(self):
        spawned = re.findall(r'^a3_tide02,[\d,]+\t(?:boss_)?monster\t[^\t]+\t(\d+),', SPAWNS, re.M)
        decided = numbers('setarray .Out[0]') + numbers('setarray .Out[3]') + [
            int(re.search(r'\.Stranded = (\d+);', SCRIPT)[1])]
        self.assertEqual(sorted(set(map(int, spawned))), sorted(decided))

    def test_ferry_should_arrive_on_open_ground_when_given_every_landing(self):
        landings = re.findall(r'^(\w+),(\d+),(\d+),4\tduplicate\(FerryLanding\)', SCRIPT, re.M)
        self.assertEqual(len(landings), 9)
        for name, x, y in landings:
            width, _, cells = map_cells(name)
            self.assertIn(cells[(int(y) - 3) * width + int(x)], WALKABLE, (name, x, y))

    def test_quest_log_should_say_where_each_sanctum_bell_is_when_the_pilot_is_lost(self):
        quests = (CUSTOM.parents[1] / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        bells = re.findall(r'^a3_shrine,(\d+),(\d+),\d\tduplicate\(SanctumBell\)\t(\w+)', SCRIPT, re.M)
        self.assertEqual(len(bells), 4)
        for x, y, name in bells:
            self.assertIn(f'{name} ({x}, {y})', quests)


if __name__ == '__main__':
    unittest.main()
