"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from test_skyfall import reachable  # noqa: E402
from tide import build as tide  # noqa: E402

SCRIPT = (ROOT / 'npc/custom/tyrants_throne.txt').read_text(encoding='utf-8')
GUIDE = re.sub(r'\s+', ' ', (ROOT / 'portal/src/guides/throne.md').read_text(encoding='utf-8'))
DOOR = 100, 192
CAMP = (30, 160), (26, 164), (34, 163)  # what's left in the empty camp
STONE = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]


def number(name):
    return int(re.search(rf'\t{re.escape(name)} = (\d+);', SCRIPT)[1])


def numbers(name):
    return [int(n) for n in re.search(rf'setarray {re.escape(name)}, ([\d, ]+);', SCRIPT)[1].split(', ')]


def placed(name=''):
    return [(int(x), int(y)) for x, y in
            re.findall(rf'^a3_dun03,(\d+),(\d+),4\t(?:script|duplicate\([^)]+\))\t{name}', SCRIPT, re.M)]


class TideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = re.findall(r'"(\d+)"', (ROOT / 'npc/custom/throne_tide.txt').read_text(encoding='utf-8'))

    def stage(self, x, y):
        return int(self.rows[y // tide.BLOCK][x // tide.BLOCK])

    def test_rows_should_be_what_the_map_gives_when_built_again(self):
        self.assertEqual(self.rows, tide.rows())

    def test_tide_should_stay_away_when_given_the_places_players_rest(self):
        maren, = placed('Sister Maren')
        for at in (DOOR, maren, *CAMP):
            self.assertEqual(self.stage(*at), 0, at)

    def test_stones_should_be_walkable_and_in_the_first_ring_when_given_all_their_cells(self):
        stones, found = placed('Dry Stone'), reachable(tide.MAP, DOOR)
        self.assertEqual(stones, list(zip(numbers('.StoneX'), numbers('.StoneY'), strict=True)))
        for x, y in stones:
            for a, b in STONE:
                self.assertIn((x + a, y + b), found)
                self.assertEqual(self.stage(x + a, y + b), 1)


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        places = placed()
        self.assertEqual(len(places), 3 + 3 + 1 + 1)
        self.assertEqual([at for at in places if at not in reachable(tide.MAP, DOOR)], [])


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        low, *stages = numbers('.StageFor')
        first, second, last = numbers('.Mark')
        for text in (f'A round takes {(low + sum(stages)) // 60} minutes: it\'s gone for {low} seconds, and the stages last '
                     f'{stages[0]}, {stages[1]} and {stages[2]}', f'walk {number(".WetSlow")}% slower and lose {number(".WetHurt")}% of '
                     f'your Max HP every {number(".WetEvery")} seconds. It stops at {number(".WetLeast")}%',
                     f'get {number(".SweepReach") + 1} cells away within a second, or it takes {number(".SweepHurt")}%',
                     f'close-range damage for {number(".SpikesFor")} seconds',
                     f'a stage higher for {number(".HornFor")} seconds', f'Down to {first}% of his HP',
                     f'every {number(".TridentEvery")} seconds he levels his trident',
                     f'up to {number(".TridentReach")} cells away, for {number(".TridentHurt")}% of their Max HP',
                     f'Down to {second}%', f'at its highest for {number(".HighFor")} seconds',
                     f'each sinks {number(".StoneFor")} seconds after', f'Down to {last}%',
                     f'every {number(".WhirlEvery")} seconds whirlpools', f'within {number(".WhirlReach")} cells, for '
                     f'{number(".WhirlHurt")}% of their Max HP. Get {number(".WhirlReach") + 1} cells away',
                     f'takes 1% more every {number(".WorseEvery")} seconds', f'stays dry for {number(".LowAfter") // 60} minutes',
                     f'for more than {number(".DryMost")} seconds'):
            with self.subTest(text):
                self.assertIn(text, GUIDE)


if __name__ == '__main__':
    unittest.main()
