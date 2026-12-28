"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from collections import Counter

import maps
import rifts

MOBS = {1618: {}, 1080: {}, 1619: {}, 1147: {'MvpExp': 100}}


class QuickenTests(unittest.TestCase):
    def test_quicken_should_cut_the_wait_and_leave_a_gravestone_when_given_a_rare_monster(self):
        self.assertEqual(rifts.quicken('ein_fild07,0,0\tmonster\tUngoliant\t1618,1,86400000,86000000', MOBS, {1618, 1080, 1147}),
                         'ein_fild07,0,0\tboss_monster\tUngoliant\t1618,1,900000,300000')

    def test_quicken_should_give_an_mvp_30_to_40_minutes_when_given_a_longer_wait(self):
        self.assertEqual(rifts.quicken('anthell02,0,0,0,0\tboss_monster\tMaya\t1147,1,7200000,600000,1', MOBS, {1618, 1080, 1147}),
                         'anthell02,0,0,0,0\tboss_monster\tMaya\t1147,1,1800000,600000,1')

    def test_quicken_should_keep_the_line_when_given_a_short_wait(self):
        line = 'ein_fild07,0,0\tmonster\tPorcellio\t1619,36,5000'
        self.assertEqual(rifts.quicken(line, MOBS, {1618, 1080, 1147}), line)

    def test_quicken_should_leave_plants_without_a_gravestone_when_given_a_long_wait(self):
        self.assertEqual(rifts.quicken('ein_fild07,0,0\tmonster\tGreen Plant\t1080,1,1800000,900000', MOBS, {1618, 1080, 1147}),
                         'ein_fild07,0,0\tmonster\tGreen Plant\t1080,1,900000,300000')

    def test_quicken_should_leave_no_gravestone_when_given_a_monster_the_map_has_many_of(self):
        self.assertEqual(rifts.quicken('iz_dun03,0,0\tmonster\tHydra\t1068,1,1800000,900000', MOBS, set()),
                         'iz_dun03,0,0\tmonster\tHydra\t1068,1,900000,300000')

    def test_quicken_should_keep_the_longest_wait_at_20_minutes_when_given_a_short_wait_with_a_long_random_part(self):
        self.assertEqual(rifts.quicken('ra_fild01,0,0\tmonster\tOwl Viscount\t1618,3,5000,1800000', MOBS, set()),
                         'ra_fild01,0,0\tmonster\tOwl Viscount\t1618,3,5000,1195000')

    def test_rift_maps_should_give_no_monster_more_than_three_gravestones_when_given_the_written_spawns(self):
        stones = Counter()
        for m in re.finditer(r'^(\w+),[^\t]*\tboss_monster\t[^\t]*\t(\d+),(\d+)', rifts.OUT.read_text(encoding='utf-8'), re.M):
            stones[m[1], m[2]] += int(m[3])
        self.assertGreater(len(stones), 20)
        self.assertLessEqual(max(stones.values()), rifts.FEW)

    def test_rift_maps_should_have_no_wait_over_40_minutes_when_given_the_written_spawns(self):
        spawn = r'^\w+,[^\t]*\t(?:boss_)?monster\t[^\t]*\t\d+,\d+,(\d+)(?:,(\d+))?'
        waits = [int(m[1]) + int(m[2] or 0)
                 for m in re.finditer(spawn, rifts.OUT.read_text(encoding='utf-8'), re.M)]
        self.assertGreater(len(waits), 1000)
        self.assertLessEqual(max(waits), 40 * rifts.MINUTE)

    def test_rift_maps_should_all_be_copied_when_given_the_pools(self):
        copied = {name for name, *_ in maps.CLONES}
        self.assertEqual([maps.rift_name(pool, i) for pool, sources in maps.RIFTS.items() for i in range(len(sources))
                          if maps.rift_name(pool, i) not in copied], [])

    def test_band_rifts_should_have_a_name_in_the_bestiary_when_given_the_maps(self):
        bestiary = (rifts.ROOT / 'npc/custom/bestiary.txt').read_text(encoding='utf-8')
        for band, (_, name) in maps.BAND_RIFTS.items():
            prefix = maps.rift_name(band, 0)[:-2]
            self.assertIn(f'"{prefix}"))\n\t\treturn "Memory Rift ({name.removeprefix("The ")})";', bestiary)


if __name__ == '__main__':
    unittest.main()
