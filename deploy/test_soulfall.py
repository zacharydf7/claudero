"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import map_cells

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/soulfall.txt').read_text(encoding='utf-8')
ACT = (ROOT / 'npc/custom/act4.txt').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/soul.md').read_text(encoding='utf-8').split())
WALKABLE = 0, 3, 6


def number(name):
    return int(re.search(r'%s = (\d+);' % re.escape(name), SCRIPT)[1])


class SoulfallTests(unittest.TestCase):
    def test_places_should_be_open_ground_when_given_every_way_in_and_boss_lair(self):
        landings = [
            *re.findall(r'warp "(a4_soul\d+)", (\d+), (\d+);', SCRIPT + ACT),
            *re.findall(r'\twarp\t\S+\t\d+,\d+,(a4_soul\d+),(\d+),(\d+)', ACT),
            *re.findall(r'^(a4_soul\d+),(\d+),(\d+),\d\tduplicate\((?:CrossingStone|HeathPyre|Waypoint)\)',
                        SCRIPT + ACT, re.M),
            *re.findall(r'\.Map\$ = "(\w+)";(?:(?!\.Map\$ = ).)*?F_BossHide", \.@boss, \.Map\$, (\d+), (\d+)', SCRIPT,
                        re.S)]
        self.assertEqual(len(landings), 19)
        for name, x, y in landings:
            width, _, cells = map_cells(name)
            self.assertIn(cells[int(y) * width + int(x)], WALKABLE, (name, x, y))

    def test_dead_should_rise_when_given_every_monster_the_heath_spawns(self):
        spawned = set(re.findall(r'^a4_soul01,[\d,]+\tmonster\t[^\t]+\t(\d+),', ACT, re.M))
        kinds = re.search(r'setarray \.Kinds, ([\d, ]+);', SCRIPT)[1].split(', ')
        self.assertEqual(sorted(kinds), sorted(spawned))

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'within {number("$@PyreRange")} cells of a burning pyre',
                     f'up to {number("$@SoulMost")}. Each 10 souls',
                     f'until somebody carries {number(".TollAt")} souls',
                     f'they wait {number(".WaitFor") // 60} minutes where you fell',
                     f'within {number("$@ChainBeat") // 1000} seconds of your last kill',
                     f'gets up when a chain reaches {number(".HarkAt")}'):
            self.assertIn(text, GUIDE)
        rises = [int(n) for n in re.search(r'setarray \.Hp\[1\], ([\d, ]+);', SCRIPT)[1].split(', ')]
        self.assertIn(f'with {rises[0]}% of its HP, then a Gaunt one with {rises[1]}%', GUIDE)
        self.assertEqual((len(rises), rises[2]), (number('.Lives'), 100))


if __name__ == '__main__':
    unittest.main()
