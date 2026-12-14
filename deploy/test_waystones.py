"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import WAYSTONES, read_cache  # noqa: E402
from waystones import NAME_TABLE, REACH, steps_from  # noqa: E402

SCRIPT = (ROOT / 'npc/custom/waystone_maps.txt').read_text(encoding='utf-8')
INSTANCES = (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8')
CACHE = read_cache(ROOT / 'db/import/map_cache.dat')


def places(name):
    """Each NPC the generated script puts on the map: {NPC name: (x, y)}."""
    return {npc: (int(x), int(y)) for x, y, npc in
            re.findall(r'^%s,(\d+),(\d+),\d+\tduplicate\(\w+\)\t([^\t]+)\t' % name, SCRIPT, re.M)}


def case(index):
    """The body of F_WayMap's case for the map."""
    return re.search(r'case %d:\t.*?break;' % index, SCRIPT, re.S).group(0)


class WaystoneMapsTest(unittest.TestCase):
    def test_maps_should_place_every_npc_within_reach_of_the_entrance_when_called(self):
        for index, (name, *_rest) in enumerate(WAYSTONES, 1):
            with self.subTest(name=name):
                enter = re.search(r'Map: %s\n\s+X: (\d+)\n\s+Y: (\d+)' % name, INSTANCES)
                xs, ys, packed = CACHE[name]
                reach = steps_from(zlib.decompress(packed), xs, ys, (int(enter[1]), int(enter[2])))
                found = places(name)
                boss = re.search(r"'BossX = (\d+);\s+'BossY = (\d+);", case(index))
                spots = list(found.values()) + [(int(boss[1]), int(boss[2]))]
                # A guide, a ward, ten relics, four braziers and a chest
                self.assertEqual(len(found), 17)
                for spot in spots:
                    self.assertLessEqual(reach.get(spot, REACH + 1), REACH, spot)

    def test_maps_should_give_every_map_four_regular_monsters_and_a_boss_apart_when_called(self):
        for index, (name, *_rest) in enumerate(WAYSTONES, 1):
            with self.subTest(name=name):
                body = case(index)
                mobs = [int(n) for n in re.search(r"setarray 'Mobs, ([\d, ]+);", body).group(1).split(', ')]
                waves = [int(n) for n in re.search(r"setarray 'WaveMob, ([\d, ]+);", body).group(1).split(', ')]
                boss = int(re.search(r"'BossId = (\d+);", body).group(1))
                self.assertGreaterEqual(len(mobs), 4)
                self.assertEqual(len(waves), 8)
                self.assertTrue(set(waves) <= set(mobs))
                self.assertNotIn(boss, mobs)

    def test_name_table_should_name_each_map_option_after_its_map_when_called(self):
        table = NAME_TABLE.read_text(encoding='utf-8', errors='replace')
        names = re.findall(r'\] = "Map: ([^"]*)"', table)
        self.assertEqual(names, [shown.split(': ', 1)[1] for _, _, shown, _ in WAYSTONES])


if __name__ == '__main__':
    unittest.main()
