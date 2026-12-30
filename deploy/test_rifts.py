"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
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


class SearchTests(unittest.TestCase):
    script = rifts.OUT.read_text(encoding='utf-8')
    site = json.loads(rifts.FINDS.read_text(encoding='utf-8'))

    def test_finds_should_name_each_monsters_share_kind_and_card_when_given_a_maps_counts(self):
        mobs = {1: {'Name': "Baphomet Jr.", 'Race': 'Demon', 'Element': 'Dark', 'Size': 'Small',
                    'Drops': [{'Item': 'Apple'}, {'Item': 'Baphomet__Card'}]},
                2: {'Name': 'Maya', 'Race': 'Insect', 'Element': 'Earth', 'Size': 'Large', 'Class': 'Boss', 'MvpExp': 9}}
        self.assertEqual(rifts.finds(['Ant Hell F2', 'anthell02'], {2: 1, 1: 3}, mobs, {'Baphomet__Card': 'Bapho Jr. Card'}),
                         [(0, 101, 'ant hell f2 anthell02'), (1, 75, 'baphomet jr demon dark shadow small bapho card'),
                          (2, 25, 'maya insect earth large boss mvp')])

    def test_script_and_site_should_find_the_same_maps_in_the_same_order_when_given_the_written_files(self):
        maps_of = re.findall(r'\$@RiftMaps\$\[(\d+)\] = "(\w+)"', self.script)
        self.assertEqual([name for _, name in maps_of], list(self.site['maps']))
        found = re.findall(r'\$@RiftFind\$\[\d+\] = "(.*)";', self.script)
        self.assertEqual(found, ['|'.join(f'{mob}:{share} {words}' for mob, share, words in entry['finds'])
                                 for entry in self.site['maps'].values()])

    def test_feature_quests_should_come_one_at_a_time_when_something_in_mind_is_under_way(self):
        script = (rifts.ROOT / 'npc/custom/under_gardener.txt').read_text(encoding='utf-8')
        offers = script.split('F_FeatureQuests\t{')[1].split('\n}')[0]
        self.assertRegex(offers, r'checkquest\(98014\) == 1\)\n\t\treturn;\n\tsetquest 98001;')
        self.assertIn('for (.@q = 98001; .@q <= 98014; .@q++)',
                      (rifts.ROOT / 'npc/custom/training_grounds.txt').read_text(encoding='utf-8'))

    def test_menu_lines_should_fit_when_given_the_longest_name_and_date(self):
        for name, entry in self.site['maps'].items():
            self.assertLessEqual(len(f'{entry["name"]} ({entry["level"]}), Jan 25'), 46, name)


if __name__ == '__main__':
    unittest.main()
