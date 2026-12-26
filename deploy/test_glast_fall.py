"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_forge import numbers
from test_loose_roots import places
from test_raising_ground import page
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/glast_fall.txt').read_text(encoding='utf-8')
MAP = '1@gl_prq'
NPCS = places(MAP, SCRIPT)
# Where the way in and every door put players: one for each part of the map, at least
ARRIVALS = [(296, 187)] + [(int(x), int(y)) for x, y in re.findall(
    rf'(?:warp instance_mapname\("{MAP}"\), |^{MAP},.*\twarp\t.*,{MAP},)(\d+),\s?(\d+)', SCRIPT, re.M)]
FOES = {mob['Id']: mob for mob in yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        if 31801 <= mob['Id'] <= 31812}


def spots(name):
    """The (x, y) of each place in the script's 'NameX and 'NameY."""
    return list(zip(numbers(f"'{name}X", SCRIPT), numbers(f"'{name}Y", SCRIPT), strict=True))


class GlastFallTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_and_root(self):
        found = set().union(*(reachable(MAP, arrival) for arrival in ARRIVALS))
        listed = {who: spot for who, spot in NPCS.items() if not re.match('#gf(stone|roof)', who)}
        listed.update({who: (int(x), int(y)) for x, y, who in
                       re.findall(rf'^{MAP},(\d+),(\d+),0\twarp\t([^\t]+)', SCRIPT, re.M)})
        listed.update({f'root {i}': spot for i, spot in enumerate(spots('Root'))})
        self.assertGreater(len(listed), 40)
        self.assertEqual([who for who, (x, y) in listed.items() if not any(
            (x + dx, y + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])

    def test_marks_should_be_where_things_stand_when_given_the_scripts_lists(self):
        for name, people in {'Who': ['Sister Agneta#gf', 'Stable Hand#gf', 'White Knight#gf', 'Khalitzburg#gf'],
                             'Box': [f'Feed Box#gfb{i}' for i in range(8)],
                             'Seal': [f'Seal#gfs{i}' for i in range(4)]}.items():
            with self.subTest(name):
                self.assertEqual(spots(name), [NPCS[person] for person in people])

    def test_map_should_have_a_minimap_when_its_marks_need_one(self):
        # The official client has none for this map, and then no mark shows.
        self.assertTrue(list((ROOT / 'client-patch/data/texture').glob(f'*/map/{MAP}.bmp')))

    def test_walkthrough_should_give_the_scripts_numbers_when_given_the_page(self):
        walk = page('wiki/glast')
        [regrow] = re.findall(r"'RootAt\[\.@i\] \+ (\d+)\)", SCRIPT)
        [roots, duel] = re.findall(r"'Until = gettimetick\(2\) \+ (\d+);", SCRIPT)
        [reach, cut] = re.findall(r"'BoxY\[\.@box\], (\d+), (\d+),", SCRIPT)[0]
        [fall, stone] = re.findall(r"'StoneY\[\.@i\], (\d+), (\d+),", SCRIPT)[0]
        for told in (f'grows back {regrow} seconds after it falls, and you have {roots} seconds',
                     f'You have {duel} seconds to get her down', f'stay at least {int(reach) + 1} cells away from it',
                     f'Its sword takes {cut}% of your HP', f'within {fall} cells of one loses {stone}% of their HP',
                     f'and {int(fall) + 1} cells away from the marks', f'has {FOES[31808]["Hp"]:,} HP',
                     f'has {FOES[31811]["Hp"]:,} HP', f'He calls four {FOES[31812]["Name"]}s'):
            self.assertIn(told, walk)
        places_told = {who: spot for who, spot in NPCS.items() if re.search(r'#gf$|#gf0$', who)}
        self.assertEqual([who for who, (x, y) in places_told.items() if f'{x}, {y}' not in walk], [])
        for x, y in spots('Root'):
            self.assertIn(f'{x}, {y}', walk)

    def test_the_four_should_each_have_their_words_when_given_the_scripts_lists(self):
        for name in ('.Name$', '.Asks$', '.Comes$'):
            listed = re.search(rf'setarray {re.escape(name)},(.*?);', SCRIPT, re.S)[1]
            self.assertEqual(len(re.findall(r'"[^"]*"', listed)), 4, name)
        self.assertEqual(len(numbers('.Fallen', SCRIPT)), 4)

    def test_summoned_foes_should_give_nothing_when_defeated(self):
        paying = {foe for foe, mob in FOES.items() if mob.get('BaseExp') or mob.get('Drops') or mob.get('MvpDrops')}
        self.assertEqual((len(FOES), paying), (11, {31801, 31802, 31803, 31804, 31811}))


if __name__ == '__main__':
    unittest.main()
