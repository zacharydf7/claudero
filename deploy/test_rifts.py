"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import unittest
from collections import Counter

import maps
import rifts
from stars.build import walk_steps
from test_menu_width import WINDOW, width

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

    def test_kinds_should_have_the_databases_name_when_given_the_written_spawns(self):
        """A monster is named by its spawn line in the game, and by the database on the site and its card."""
        kind = re.compile(r'(Swift|Solid|Furious|Elusive) ')
        spawns = {(int(mob), k[1]) for name, mob in re.findall(
            r'^\w+,[^\t]*\t(?:boss_)?monster\t([^\t]*)\t(\d+),', rifts.OUT.read_text(encoding='utf-8'), re.M)
            if (k := kind.match(name))}
        mobs = rifts.bestiary.monsters()
        self.assertGreater(len(spawns), 100)
        self.assertEqual([(mob, k) for mob, k in sorted(spawns) if not mobs[mob]['Name'].startswith(k)], [])

    def test_rift_maps_should_all_be_copied_when_given_the_pools(self):
        copied = {name for name, *_ in maps.CLONES}
        self.assertEqual([maps.rift_name(pool, i) for pool, sources in maps.RIFTS.items() for i in range(len(sources))
                          if maps.rift_name(pool, i) not in copied], [])

    def test_band_rifts_should_have_a_name_in_the_bestiary_when_given_the_maps(self):
        bestiary = (rifts.ROOT / 'npc/custom/bestiary.txt').read_text(encoding='utf-8')
        for band, (_, name) in maps.BAND_RIFTS.items():
            prefix = maps.rift_name(band, 0)[:-2]
            self.assertIn(f'"{prefix}"))\n\t\treturn "Memory Rift ({name.removeprefix("The ")})";', bestiary)

    def test_band_rifts_should_open_in_their_camp_when_given_the_scripts(self):
        reached, menu = ((rifts.ROOT / f'npc/custom/{file}.txt').read_text(encoding='utf-8')
                         .split(function + '\t{')[1].split('\n}')[0]
                         for file, function in (('rifts', 'F_RiftReached'), ('instances', 'F_GuideMenu')))
        self.assertLessEqual(set(maps.BAND_RIFTS), {int(band) for band in re.findall(r'\tcase (\d+):', reached)})
        opened = (re.findall(r'getarg\(0\) == (\d) && callfunc\("F_RiftReached", (\d+)\)\) \{\s+\.@band = \2;', menu)
                  + re.findall(r'getarg\(0\) == (\d)\)\s+\.@forge = callfunc\("F_RiftReached", (\d+)\);', menu))
        # Selvage's isn't in this menu: Torhild opens it (act6.txt).
        self.assertEqual({(int(home), int(band)) for home, band in opened},
                         {(home, band) for band, (home, _) in maps.BAND_RIFTS.items() if home < 6})

    def test_doors_set_by_hand_should_lead_back_out_when_walked_from_where_players_arrive(self):
        copies = {source: maps.rift_name(pool, i) for pool, sources in maps.RIFTS.items()
                  for i, source in enumerate(sources)}
        for source, ((x, y), (out_x, out_y, reach_x, reach_y)) in rifts.NPC_DOORS.items():
            with self.subTest(source):
                self.assertTrue(abs(x - out_x) > reach_x or abs(y - out_y) > reach_y)
                walk = walk_steps(copies[source], (x, y))
                self.assertTrue(any((i, j) in walk for i in range(out_x - reach_x, out_x + reach_x + 1)
                                    for j in range(out_y - reach_y, out_y + reach_y + 1)))
        for source, (there, back) in rifts.GATES.items():
            with self.subTest(source):
                self.assertIn(back[:2], walk_steps(copies[source], there[4:]))
                self.assertIn(there[:2], walk_steps(copies[source], back[4:]))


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

    def test_feature_quests_should_come_one_at_a_time_when_another_is_under_way(self):
        quests = (rifts.ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8')
        script = (rifts.ROOT / 'npc/custom/under_gardener.txt').read_text(encoding='utf-8')
        last = max(int(quest) for quest in re.findall(r'- Id: (980\d\d)', quests))
        self.assertIn(f'.@q <= {last}; .@q++', script.split('F_Learning\t{')[1].split('\n}')[0])
        for file, function in (('under_gardener', 'F_FeatureQuests'), ('training_grounds', 'F_DrillOffer'),
                               ('rift_search', 'F_RiftOffer'), ('featured', 'F_OddOffer')):
            offer = (rifts.ROOT / f'npc/custom/{file}.txt').read_text(encoding='utf-8')
            self.assertIn('callfunc("F_Learning")', offer.split(function + '\t{')[1].split('\n}')[0], function)

    def test_menu_lines_should_fit_when_given_the_longest_date_or_theme(self):
        power = dict(re.findall(r'MapPower_(\w+) = (\d+)', (rifts.ROOT / 'npc/custom/area_power.txt').read_text(encoding='utf-8')))
        for name, entry in self.site['maps'].items():
            tags = ', Crowded' + (', MVP' if any('mvp' in words.split() for *_, words in entry['finds']) else '')
            for behind in (f' ({entry["level"]}), Dec 28', f' ({entry["level"]}){tags}', f', {power[name]}{tags}'):
                self.assertLessEqual(width(entry['name'] + behind), WINDOW, name)


class FeaturedTests(unittest.TestCase):
    script = (rifts.ROOT / 'npc/custom/featured.txt').read_text(encoding='utf-8')

    def test_every_rift_should_feature_some_of_what_it_opens_when_given_its_maps(self):
        features = [int(n) for n in re.search(r'\$@RiftFeatures\[1\], ([\d, ]+);', self.script)[1].split(',')]
        self.assertEqual(len(features), len(maps.RIFTS))
        for count, pool in zip(features, maps.RIFTS.values()):
            self.assertLessEqual(1, count)
            self.assertLessEqual(count, min(10, len(pool)))

    def test_maps_should_be_sparse_when_given_only_a_few_monsters(self):
        text = rifts.OUT.read_text(encoding='utf-8')
        monsters = Counter()
        for name, count in re.findall(r'^(\w+),[^\t]*\t(?:boss_)?monster\t[^\t]+\t\d+,(\d+)', text, re.M):
            monsters[name] += int(count)
        sparse = re.findall(r'\$@RiftMaps\$\[\d+\] = "(\w+)";.*\$@RiftSparse', text)
        self.assertEqual(sorted(sparse), sorted(name for name, count in monsters.items() if count < rifts.SPARSE))
        self.assertIn('$@RiftSparse[', self.script)

    def test_site_should_tell_the_same_themes_when_compared_with_the_game(self):
        site = (rifts.ROOT / 'portal/src/rifts.ts').read_text(encoding='utf-8')
        told = re.findall(r'\{ name: "(\w+)", says: "([^"]+)" \}', site)
        names, says = (re.findall('"([^"]+)"', re.search(rf'\$@{array}\$\[1\], ([^;]+);', self.script)[1])
                       for array in ('RiftThemes', 'RiftThemeSays'))
        self.assertEqual(list(zip(names, says)), told)
        words = re.search(r'\$@RiftThemeWords\$, ([^;]+);', self.script)[1]
        self.assertEqual(re.findall('"([^"]+)"', words), ['featured'] + [re.sub('s$', '', n.lower()) for n in names])


if __name__ == '__main__':
    unittest.main()
