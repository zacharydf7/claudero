"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, near, places  # noqa: E402

ROOST, PEOPLE, ACT, TOMBS = ((ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
                             for name in ('roost', 'roost_people', 'act5', 'tombs'))
MOBS = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
STATUS = (ROOT / 'db/import/status.yml').read_text(encoding='utf-8')
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/roost.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
MAPS = ('a5_wyrm01', 'a5_wyrm02')
PLACES = {at: places(at, PEOPLE) for at in MAPS}
STEPS = {'a5_wyrm01': walk_steps('a5_wyrm01', (270, 269)), 'a5_wyrm02': walk_steps('a5_wyrm02', (115, 31))}
# The Clutchkeeper, the Thrice-Crowned Wyrm and the Elder Wyrm, in the order of .HomeX
BOSSES = {31418: 'a5_wyrm01', 31419: 'a5_wyrm02', 31054: 'a5_wyrm02'}
CLUTCHES = list(zip(numbers('.ClutchX', ROOST), numbers('.ClutchY', ROOST), strict=True))
WAYS_HOME = numbers('.ClutchHole', ROOST)
HOLES = list(zip(numbers('.HoleX', ROOST), numbers('.HoleY', ROOST), strict=True))
WAY = list(zip(numbers('.WayX', PEOPLE), numbers('.WayY', PEOPLE), strict=True))


def monster(number):
    """That monster's rows in the database."""
    return re.search(rf'^  - Id: {number}$(.*?)^  - Id: ', MOBS, re.M | re.S)[1]


def boxes(at):
    return [tuple(map(int, box)) for box in
            re.findall(rf'^{at},([1-9]\d*),(\d+),(\d+),(\d+)\tmonster\t', ACT, re.M)]


def apart(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for at in MAPS:
            for name, cell in PLACES[at].items():
                with self.subTest(name):
                    self.assertTrue(near(cell, 1, STEPS[at]))

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        self.assertEqual([len(boxes(at)) for at in MAPS], [8, 8])
        for at in MAPS:
            for name, cell in PLACES[at].items():
                # Gold lies where the monsters are, and the Skulk's den is by one of their tunnels.
                if name.startswith('Gold Heap') or name == "A Skulk's Stash":
                    continue
                for x, y, w, h in boxes(at):
                    with self.subTest(f'{name}, {x}, {y}'):
                        self.assertGreaterEqual(max(abs(cell[0] - x) - w, abs(cell[1] - y) - h), CLEAR)

    def test_bosses_should_come_back_to_where_they_live_when_called(self):
        homes = zip(numbers('.HomeX', ROOST), numbers('.HomeY', ROOST), strict=True)
        for (boss, at), home in zip(BOSSES.items(), homes, strict=True):
            with self.subTest(boss):
                spawn = re.search(rf'^{at},(\d+),(\d+)\tboss_monster\t[^\t]+\t{boss},', ACT, re.M)
                called = re.search(rf'callfunc "F_CallBoss", {boss}, (\d+), (\d+),', PEOPLE)
                self.assertEqual({tuple(map(int, found.groups())) for found in (spawn, called)}, {home})
                self.assertIn(home, STEPS[at])
                self.assertIn('NoRandomWalk: true', monster(boss))


class NestTests(unittest.TestCase):
    def test_clutches_should_lie_where_somebody_can_get_to_them_when_a_skulk_wants_one(self):
        for clutch in CLUTCHES:
            with self.subTest(clutch):
                self.assertIn(clutch, STEPS['a5_wyrm01'])

    def test_eggs_should_not_pass_for_a_boss_when_somebody_looks_for_a_trove(self):
        for egg in (31598, 31599):      # F_BossNear goes by that mode
            self.assertNotIn('StatusImmune', monster(egg))

    def test_skulks_should_reach_a_clutch_when_they_wander_around_their_tunnel(self):
        smells = number('.SkulkSmells', ROOST)
        self.assertLessEqual(smells, 14)        # F_WalkTo's longest way around something
        ways = [walk_steps('a5_wyrm01', clutch) for clutch, hole in zip(CLUTCHES, WAYS_HOME, strict=True) if hole]
        dens = [box for box in boxes('a5_wyrm01') if box[:2] in HOLES]
        self.assertEqual(len(dens), len(HOLES))
        for x, y, w, h in dens:
            with self.subTest(x=x, y=y):
                cells = [(i, j) for i in range(x - w, x + w + 1) for j in range(y - h, y + h + 1)
                         if (i, j) in STEPS['a5_wyrm01']]
                hungry = sum(any(way.get(cell, 99) <= smells for way in ways) for cell in cells)
                self.assertGreater(hungry * 2, len(cells))

    def test_skulks_should_get_home_with_an_egg_when_they_take_it_from_any_side(self):
        self.assertEqual(sorted(filter(None, WAYS_HOME)), list(range(1, len(HOLES) + 1)))
        for (x, y), hole in zip(CLUTCHES, WAYS_HOME, strict=True):
            way = walk_steps('a5_wyrm01', HOLES[hole - 1]) if hole else {}
            for cell in way.keys() & {(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}:
                with self.subTest(clutch=(x, y), cell=cell):
                    self.assertLessEqual(way[cell], 14)     # F_WalkTo's longest way around something

    def test_the_thiefs_way_should_be_walkable_when_somebody_follows_it(self):
        self.assertTrue(all(cell in STEPS['a5_wyrm01'] for cell in WAY))
        for a, b in pairwise(WAY):
            self.assertLessEqual(apart(a, b), 9)
        self.assertLessEqual(apart(WAY[-1], PLACES['a5_wyrm01']["A Skulk's Stash"]), 3)


class HoardTests(unittest.TestCase):
    def test_heaps_should_be_all_marked_when_a_quest_wants_gold(self):
        heaps = [name for name in PLACES['a5_wyrm02'] if name.startswith('Gold Heap')]
        self.assertEqual(len(heaps), 21)
        self.assertIn(f'callfunc "F_SpotMarks", "Gold Heap#wr", {len(heaps)}, .@gold ? (1 << {len(heaps)}) - 1',
                      PEOPLE)
        self.assertIn('Twenty-one heaps of gold', GUIDE)

    def test_greed_should_be_worth_what_the_guide_says_when_somebody_takes_gold(self):
        script = re.search(r'Status: Greed$(.*?)(?=^  - Status:|\Z)', STATUS, re.M | re.S)[1]
        drops = re.search(r'bDropAddRace,RC_All,.*?\*\s*(\d+)', script)[1]
        self.assertIn(f'drop {drops}% more for you** for each point, so up to {int(drops) * 10}% more', GUIDE)
        self.assertIn(f'hit you {number(".GreedHurts", ROOST)}% harder** for each point', GUIDE)
        self.assertEqual(number('.GreedMost', ROOST), 10)
        self.assertEqual(number('.LostStays', ROOST), 300)      # "for five minutes"


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        self.assertEqual(number('.Regrows', ROOST), 180)        # "after three minutes"
        self.assertEqual(len(CLUTCHES), 12)
        glows = numbers('.GlowFor', ROOST)
        for text in (
                f'She coils** every {number(".CoilEvery", ROOST)} seconds',
                f'calls to the nests** every {number(".CallEvery", ROOST)} seconds',
                f'for up to {number(".CurlStays", ROOST)} seconds',
                f'every {glows[0]} seconds at first, then every {glows[1]}, and at the end every {glows[2]}',
                f'He rears up** every {number(".BreathEvery", ROOST)} seconds',
                f'His tail draws in** every {number(".TailEvery", ROOST)} seconds',
                f'goes down into the gold** for {number(".UnderStays", ROOST)} seconds',
                f'Every {number(".GeyserEvery", ROOST)} seconds gold comes up',
                f"it's dark for {number('.DarkStays', ROOST)} seconds",
                f'He breathes every {number(".DarkBreath", ROOST)} seconds',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        costs = {boss: re.search(rf'setarray \.Cost{boss}, (\d+), (\d+);', TOMBS) for boss in BOSSES}
        self.assertEqual([cost[1] for cost in costs.values()], ['60918', '60173', '60915'])
        for text in (
                f'call her for {costs[31418][2]} Skulk\'s Trinkets', f'call it for {costs[31419][2]} Goldscale Pearls',
                f'call him for {costs[31054][2]} Hoard Coins',
                f'at least {number(".TooClose", PEOPLE)} cells behind, and never more than {number(".TooFar", PEOPLE)}',
                f'every Goldscale Drake within {number(".GreedSmells", ROOST)} cells goes for you',
        ):
            with self.subTest(text):
                self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
