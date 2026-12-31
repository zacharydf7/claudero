"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location('stars_build', Path(__file__).resolve().parent / 'stars' / 'build.py')
stars = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stars)

SCRIPT = stars.SCRIPT.read_text(encoding='utf-8')
PORTAL = (stars.ROOT / 'portal/src/journal.ts').read_text(encoding='utf-8')


class StarTests(unittest.TestCase):
    DATA = json.loads(stars.JSON_OUT.read_text(encoding='utf-8'))
    RIFTS = [row for row in DATA['maps'] if row['region'] in stars.RIFT_REGIONS.values()]
    ACTS = [row for row in DATA['maps'] if row['region'] not in stars.RIFT_REGIONS.values()]
    QUESTS, TITLES = stars.chronicle([(row['map'], row['name']) for row in ACTS])

    def test_quests_should_be_up_to_date_when_built_from_the_acts(self):
        self.assertEqual({row['map']: row['quests'] for row in self.ACTS}, self.QUESTS)
        self.assertEqual(self.DATA['quests'], {str(quest): title for quest, title in self.TITLES.items()})

    def test_quests_should_count_on_every_floor_when_a_dungeon_has_them(self):
        self.assertIn(90201, self.QUESTS['a3_root01'])
        self.assertEqual(self.QUESTS['a3_root01'], self.QUESTS['a3_root02'])

    def test_quests_should_count_on_one_map_when_they_span_several(self):
        for quest, place in stars.SPANNING_QUESTS.items():
            maps = [row['name'] for row in self.DATA['maps'] if quest in row['quests']]
            self.assertEqual({stars.FLOOR.sub('', name) for name in maps}, {place}, self.TITLES[quest])

    def test_quests_should_leave_out_features_and_classes_when_an_act_has_them(self):
        self.assertFalse({quest for quest in self.TITLES if 98000 <= quest < 99000 or quest in stars.NOT_CHRONICLED})

    def test_maps_should_have_quests_when_they_are_not_known_to_have_none(self):
        none = {stars.FLOOR.sub('', row['name']) for row in self.ACTS if not row['quests']}
        self.assertEqual(none, {"Allfather's Temple", 'Einherjar Forge', "The Anvil's Face", 'Lutie Snowfield',
                                'Toy Factory'})

    def test_towns_without_monsters_should_have_no_star_when_an_act_lists_them(self):
        self.assertNotIn('a6_morrow', {row['map'] for row in self.ACTS})

    def test_star_names_should_agree_in_the_script_and_the_portal_when_given_their_bits(self):
        def names(text, pattern):
            return re.findall(r'"([^"]*)"', re.search(pattern, text)[1])

        self.assertEqual(names(SCRIPT, r'setarray \$@StarStar\$, (.*);'), names(PORTAL, r'STAR_NAMES = \[(.*)\];'))

    def test_every_rift_map_should_have_stars_and_show_them_when_entered(self):
        rifts = (stars.ROOT / 'npc/custom/rift_maps.txt').read_text(encoding='utf-8')
        opened = re.findall(r'\$@RiftMaps\$\[\d+\] = "([^"]+)"', rifts)
        self.assertEqual({row['map'] for row in self.RIFTS}, set(opened))
        self.assertEqual(set(re.findall(r'^(\w+)\tmapflag\tloadevent$', rifts, re.M)), set(opened))

    def test_rift_maps_should_have_no_chests_or_quests_when_given_the_written_stars(self):
        self.assertEqual([row['map'] for row in self.RIFTS if row['chests'] or row['quests']], [])

    def test_chests_should_keep_away_from_arrivals_when_given_the_warps(self):
        text = stars.OUT.read_text(encoding='utf-8')
        maps = dict(re.findall(r'\$@StarMaps\$\[(\d+)\] = "([^"]+)"', text))
        stride = int(re.search(r'\$@StarSpotStride = (\d+);', text)[1])
        numbers = lambda row: map(int, row.split(', '))
        spots = {(maps[str(int(at) // stride // 2)], spot) for at, xs, ys in re.findall(
            r'setarray \$@StarSpotX\[(\d+)\], ([\d, ]+); setarray \$@StarSpotY\[\d+\], ([\d, ]+);', text)
            for spot in zip(numbers(xs), numbers(ys))}
        warps = [m for path in (stars.ROOT / 'npc/custom').glob('*.txt')
                 for line in path.read_text(encoding='utf-8', errors='replace').splitlines() if (m := stars.WARP.match(line))]
        arrivals = {(m[2], (int(m[3]), int(m[4]))) for m in warps if m[1] != m[2]}
        self.assertGreater(len(arrivals), 200)
        self.assertEqual([(name, spot) for name, spot in spots for there, at in arrivals if name == there
                          and max(abs(spot[0] - at[0]), abs(spot[1] - at[1])) < stars.APART], [])

    def test_quick_should_go_by_the_kills_in_half_an_hour_when_given_spawns(self):
        self.assertFalse(stars.quick([(1, 3)], 50))
        self.assertFalse(stars.quick([(4, 3)], 50))
        self.assertTrue(stars.quick([(4, 3), (1, 3)], 50))
        self.assertTrue(stars.quick([(1, 0)], 50))


if __name__ == '__main__':
    unittest.main()
