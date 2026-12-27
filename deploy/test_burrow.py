"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from stars.build import map_cells
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/burrow.txt').read_text(encoding='utf-8')
ACT2 = (ROOT / 'npc/custom/act2.txt').read_text(encoding='utf-8')


def numbers(name):
    return [int(n) for n in re.search(r'setarray \.%s, ([-\d,\s]+);' % name, SCRIPT)[1].split(',')]


def lanes():
    return list(zip(numbers('LaneX0'), numbers('LaneX1'), numbers('LaneY0'), numbers('LaneY1')))


def places(map_name):
    return [(int(x), int(y)) for x, y in re.findall(r'^%s,(\d+),(\d+),4\t' % map_name, SCRIPT, re.M) if (x, y) != ('1', '1')]


class LaneTests(unittest.TestCase):
    def test_lanes_should_be_open_when_given_every_cell(self):
        width, _height, cells = map_cells('a2_hive01')
        blocked = [(x, y) for x0, x1, y0, y1 in lanes() for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
                   if cells[y * width + x] not in (0, 3, 6)]
        self.assertEqual(blocked, [])

    def test_npcs_should_stay_out_of_the_lanes_when_given_the_first_floor(self):
        self.assertEqual([(x, y) for x, y in places('a2_hive01') for x0, x1, y0, y1 in lanes()
                          if x0 <= x <= x1 and y0 <= y <= y1], [])

    def test_warps_should_land_outside_the_lanes_when_they_lead_to_the_first_floor(self):
        spots = [(int(x), int(y)) for x, y in re.findall(r',a2_hive01,(\d+),(\d+)$', ACT2, re.M)]
        width, _height, cells = map_cells('a2_hive01')
        self.assertTrue(spots)
        self.assertEqual([(x, y) for x, y in spots if cells[y * width + x] not in (0, 3, 6)], [])
        self.assertEqual([(x, y) for x, y in spots for x0, x1, y0, y1 in lanes()
                          if x0 <= x <= x1 and y0 <= y <= y1], [])


class ScentTests(unittest.TestCase):
    def test_scents_should_drop_in_the_burrow_when_given_the_three(self):
        mobs = yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        dropped = {drop['Item'] for mob in mobs if 31201 <= mob['Id'] <= 31209 for drop in mob.get('Drops', [])}
        self.assertEqual({'Masking_Musk', 'Alarm_Gland', 'Brood_Musk'} - dropped, set())


class FlightTests(unittest.TestCase):
    def test_flight_paths_should_be_walkable_when_followed_point_by_point(self):
        found = reachable('a2_hive02', (102, 144))
        for route in range(5):
            points = [divmod(point, 1000) for point in numbers('Route%d' % route)]
            self.assertEqual([at for at in points if at not in found], [], route)
            self.assertLessEqual(max(max(abs(a - c), abs(b - d)) for (a, b), (c, d) in zip(points, points[1:])), 12)


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_the_second_floors_npcs(self):
        found = reachable('a2_hive02', (102, 144))
        self.assertEqual(len(places('a2_hive02')), 7)
        self.assertEqual([at for at in places('a2_hive02') if at not in found], [])


if __name__ == '__main__':
    unittest.main()
