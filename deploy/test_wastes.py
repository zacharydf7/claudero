"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from stars.build import walk_steps
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/wastes.txt').read_text(encoding='utf-8')
ACT2 = (ROOT / 'npc/custom/act2.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/wastes.md').read_text(encoding='utf-8'))
START = (184, 24)
LONGEST_WALK = 14  # what a monster walks around a corner (OFFICIAL_WALKPATH, src/map/unit.cpp)


def numbers(name):
    return [int(n) for n in re.search(r'setarray \.%s, ([-\d,\s]+);' % name, SCRIPT)[1].split(',')]


def number(name):
    return int(re.search(r'\t\.%s = (\d+);' % name, SCRIPT)[1])


def far(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def places():
    return [(int(x), int(y)) for x, y in re.findall(r'^a2_fild03,(\d+),(\d+),4\t', SCRIPT, re.M)]


class WalkTests(unittest.TestCase):
    def test_serpents_loop_should_be_walkable_when_followed_point_by_point(self):
        found = reachable('a2_fild03', START)
        points = [divmod(point, 1000) for point in numbers('Loop')]
        self.assertEqual([at for at in points if at not in found], [])
        legs = list(zip(points, points[1:] + points[:1]))
        self.assertLessEqual(max(far(a, b) for a, b in legs), 12)
        self.assertLessEqual(max(walk_steps('a2_fild03', a).get(b, 99) for a, b in legs), LONGEST_WALK)

    def test_places_should_be_reachable_when_given_everything_to_click(self):
        found = reachable('a2_fild03', START)
        self.assertEqual([at for at in places() if at not in found], [])


class CalmTests(unittest.TestCase):
    def test_gusts_should_spare_every_warp_when_given_the_maps_ways_out(self):
        warps = {(int(x), int(y)) for x, y in re.findall(r'^a2_fild03,(\d+),(\d+),\d\twarp', ACT2, re.M)}
        self.assertEqual(set(zip(numbers('WarpX'), numbers('WarpY'))), warps)

    def test_gusts_should_spare_every_place_when_given_everything_to_click(self):
        calm = set(zip(numbers('CalmX'), numbers('CalmY')))
        flags = set(zip(numbers('FlagX'), numbers('FlagY')))
        self.assertEqual([at for at in places() if at not in calm | flags], [])


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'turns every {number("TurnEvery") // 60} minutes',
                     f'Every {number("GustEvery")} seconds a gust',
                     f'it pushes you {number("GustCells")} cells',
                     f"you're {number('TailWind')}% faster",
                     f'{number("TempestMin") // 60} to {number("TempestMax") // 60} minutes after the last one',
                     f'lasts {number("TempestFor") // 60} minutes',
                     f'come every {number("StormEvery")} seconds and push you {number("StormCells")} cells',
                     f'One takes {number("SpoutHurt")}% of your Max HP',
                     f'Nine flags in {number("Par")} seconds',
                     f'makes you {number("Goggles")}% faster'):
            self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
