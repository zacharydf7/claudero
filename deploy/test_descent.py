"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from itertools import combinations
from pathlib import Path

from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'npc/custom/descent.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/descent.md').read_text(encoding='utf-8'))
ENTRY = {'a2_dun01': (21, 229), 'a2_dun02': (78, 203), 'a2_dun03': (35, 262)}


def number(name):
    return int(re.search(rf'\.{name} = (\d+);', SCRIPT)[1])


def spots(name):
    xs, ys = ([int(n) for n in re.search(rf'setarray \.{name}{axis}, ([\d, ]+);', SCRIPT)[1].split(', ')] for axis in 'XY')
    return list(zip(xs, ys, strict=True))


def placed(pattern):
    return [(m[1], int(m[2]), int(m[3])) for m in
            re.finditer(rf'^(a2_dun0\d),(\d+),(\d+),\d+\t(?:script|duplicate\(\S+\))\t{pattern}', SCRIPT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_steps_on_or_clicks(self):
        for area, start in ENTRY.items():
            found = reachable(area, start)
            # Markers that move wait at 1,1.
            places = [(x, y) for at, x, y in placed('') if at == area and (x, y) != (1, 1)]
            with self.subTest(area):
                self.assertTrue(places)
                self.assertEqual([at for at in places if at not in found], [])

    def test_markers_should_stand_on_their_hazard_when_given_the_cracks_and_the_vents(self):
        self.assertEqual([at[1:] for at in placed(r'#dccrack\d+')], spots('Crack'))
        self.assertEqual([at[1:] for at in placed(r'#dcvent\d+')], spots('Vent'))
        self.assertEqual(len(spots('Vent')), 2 * number('Vents'))

    def test_tools_should_lie_apart_with_two_under_cracks_when_given_all_five(self):
        tools = [at[1:] for at in placed(r'Rubble#dt\d')]
        self.assertEqual(len(tools), 5)
        self.assertTrue(all(max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 8 for a, b in combinations(tools, 2)))
        self.assertEqual(sum(any(max(abs(x - cx), abs(y - cy)) <= 1 for cx, cy in spots('Crack')) for x, y in tools), 2)

    def test_places_should_be_clear_of_the_zones_when_given_the_people_and_the_caches(self):
        spawns = (ROOT / 'npc/custom/act2.txt').read_text(encoding='utf-8')
        zones = [(m[1], *map(int, m.groups()[1:])) for m in
                 re.finditer(r'^(a2_dun0[1-3]),(\d+),(\d+),(\d+),(\d+)\t(?:boss_)?monster\t', spawns, re.M)]
        self.assertEqual(len(zones), 14)
        places = placed(r'(?:Bashir|The Last Sunkeeper|Old Cache)#')
        self.assertEqual(len(places), 6)
        for area, px, py in places:
            for at, x, y, across, up in zones:
                if at == area:
                    with self.subTest(place=(area, px, py), zone=(x, y)):
                        self.assertTrue(abs(px - x) >= across + 5 or abs(py - y) >= up + 5)


class GuideTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        for text in (f'comes down {number("FallAfter")} seconds later', f'takes {number("RockHurt")}% of your Max HP and stuns',
                     f'a second for {number("BurnFor")} seconds', f'again after {number("TouchEvery")} seconds',
                     f'a second worse, up to {number("BurnStacks")}%',
                     f'within {number("BreathAt")} cells of one, it breathes in',
                     f'lose {number("BreathHurt")}% of your Max HP',
                     f'The same one can do it again after {number("TellEvery")} seconds', f'only within {number("SeesAt")} cells',
                     f'leaves smoke for {number("SmokeFor")} seconds', f'within {number("SmokeReach")} cells of it lose',
                     f'Every {number("LavaEvery")} seconds it breathes in', f'lava {number("LavaLong")} cells long',
                     f'{number("LavaHurt")}% of your Max HP if you', f'{number("LavaBurn")}% for each second',
                     f'burns for {number("LavaFor")} seconds', f'slag for {number("DiveFor")} seconds',
                     f'within a cell loses {number("VentHurt")}% of their Max HP', f'rest for {number("VentRest")} seconds',
                     f'everybody within {number("PyreReach")} cells loses {number("PyreHurt")}% of their Max HP',
                     f'within {number("SlamAt")} cells of one, it raises',
                     f'that close loses {number("SlamHurt")}% of their Max HP',
                     f'Every {number("ChargeEvery")} seconds it lowers', f'charges {number("ChargeLong")} cells',
                     f'{number("ChargeHurt")}% of your Max HP, and it pushes', f'For {number("TiredFor")} seconds it stands',
                     f'takes {number("TiredTakes") - 100}% more damage', f'every {number("SpiritEvery")} seconds it calls'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_guide_should_give_every_recipe_when_called(self):
        recipes = ' '.join(re.findall(r'setarray \.Recipe\$, (.*?);', SCRIPT, re.S))
        self.assertEqual(re.findall(r'"([^"]+)"', recipes),
                         ['60664 20 60097 20 60101 5', '60664 15 60097 15 60101 3', '60664 15 60097 15 60101 3',
                          '60665 3 60096 20', '60665 5 60096 10', '60666 5 60097 10', '60668 5 60100 10', '60096 3'])
        for text in ('20 Drudge Rivets, 20 Ashen Scales and 5 Royal Resin, and the others 15, 15 and 3 each',
                     '3 Salamander Tongues and 20 Ember Motes', '5 Salamander Tongues and 10 Ember Motes',
                     '5 Burnt Horns and 10 Ashen Scales',
                     '5 Sun-Etched Discs, one from each Sun King, and 10 Gilt Rivets', 'makes two from 3 Ember Motes'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
