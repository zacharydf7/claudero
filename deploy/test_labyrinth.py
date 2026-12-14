"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
from labyrinth import ROOMS  # noqa: E402
from maps import LABYRINTH, read_cache  # noqa: E402
from waystones import open_ground, steps_from  # noqa: E402

SCRIPT = (ROOT / 'npc/custom/labyrinth_maps.txt').read_text(encoding='utf-8')
CACHE = read_cache(ROOT / 'db/import/map_cache.dat')


def numbers(body, name):
    """The values of the array that F_LabFloor's case sets with setarray '<name>."""
    return [int(n) for n in re.search(r"setarray '%s, ([\d, ]+);" % name, body).group(1).split(', ')]


class LabyrinthFloorsTest(unittest.TestCase):
    def test_floors_should_put_every_place_on_open_ground_reachable_from_the_start_when_called(self):
        for floor, (name, *_rest) in enumerate(LABYRINTH, 1):
            with self.subTest(name=name):
                body = re.search(r'case %d:\t.*?break;' % floor, SCRIPT, re.S).group(0)
                xs, ys, packed = CACHE[name]
                cells = zlib.decompress(packed)
                rooms = list(zip(numbers(body, 'RoomX'), numbers(body, 'RoomY')))
                doors = list(zip(numbers(body, 'DoorX'), numbers(body, 'DoorY')))
                features = list(zip(numbers(body, 'FeatX'), numbers(body, 'FeatY')))
                self.assertEqual((len(rooms), len(doors), len(features)), (ROOMS, 3 * ROOMS, ROOMS))
                reach = steps_from(cells, xs, ys, rooms[0])
                for spot in rooms + doors + features:
                    self.assertIn(spot, reach, spot)
                    self.assertTrue(open_ground(cells, xs, ys, *spot), spot)
                self.assertEqual(len(set(doors + features)), len(doors + features))

    def test_floors_should_keep_the_boss_out_of_the_room_monsters_when_called(self):
        for floor, (name, *_rest) in enumerate(LABYRINTH, 1):
            with self.subTest(name=name):
                body = re.search(r'case %d:\t.*?break;' % floor, SCRIPT, re.S).group(0)
                boss = int(re.search(r"'BossId = (\d+);", body).group(1))
                mobs = numbers(body, 'Mobs')
                self.assertGreaterEqual(len(mobs), 3)
                self.assertNotIn(boss, mobs)
