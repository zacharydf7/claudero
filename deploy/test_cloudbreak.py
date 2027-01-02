"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import json
import re
import sys
import unittest
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, engine, near, places  # noqa: E402

RIDGE, PEOPLE, ACT, TOMBS = ((ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
                             for name in ('cloudbreak', 'cloudbreak_people', 'act5', 'tombs'))
MOBS = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
ENGINE = (ROOT / 'src/map/fog.hpp').read_text(encoding='utf-8')
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/cloudbreak.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
MAP = 'a5_fild02'
PLACES = places(MAP, PEOPLE)
STEPS = walk_steps(MAP, (347, 130))
STRIDER, STORMWING = 31414, 31052
BANKS = list(zip(numbers('.InX', RIDGE), numbers('.InY', RIDGE), strict=True))
LOOP = list(zip(numbers('.LoopX', RIDGE), numbers('.LoopY', RIDGE), strict=True))


def monster(number):
    """That monster's rows in the database."""
    return re.search(rf'^  - Id: {number}$(.*?)^  - Id: ', MOBS, re.M | re.S)[1]


def boxes(monster=r'[^\t]+'):
    return [tuple(map(int, box)) for box in
            re.findall(rf'^{MAP},([1-9]\d*),(\d+),(\d+),(\d+)\tmonster\t{monster}\t', ACT, re.M)]


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for name, at in PLACES.items():
            with self.subTest(name):
                self.assertTrue(near(at, 1, STEPS))

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        self.assertEqual(len(boxes()), 7)
        for name, at in PLACES.items():
            for x, y, w, h in boxes():
                with self.subTest(f'{name}, {x}, {y}'):
                    self.assertGreaterEqual(max(abs(at[0] - x) - w, abs(at[1] - y) - h), CLEAR)

    def test_bosses_should_come_back_to_where_they_live_when_called(self):
        for boss in (STRIDER, STORMWING):
            with self.subTest(boss):
                spawn = tuple(map(int, re.search(rf'^{MAP},(\d+),(\d+)\tboss_monster\t[^\t]+\t{boss},', ACT,
                                                 re.M).groups()))
                called = re.search(rf'callfunc "F_CallBoss", {boss}, (\d+), (\d+),', PEOPLE)
                self.assertEqual(spawn, tuple(map(int, called.groups())))
                self.assertIn(spawn, STEPS)


class BossTests(unittest.TestCase):
    def test_bosses_should_stay_where_they_belong_when_nobody_fights_them(self):
        for boss in (STRIDER, STORMWING):
            with self.subTest(boss):
                self.assertIn('NoRandomWalk: true', monster(boss))

    def test_what_a_boss_calls_should_be_melee_when_given_the_monster_database(self):
        called = re.findall(r'"F_BroodCall", [^,]+, [^,]+, (\d+),', RIDGE)
        self.assertEqual(len(called), 1)
        for number in called:
            with self.subTest(number):
                self.assertLessEqual(int(re.search(r'AttackRange: (\d+)', monster(number))[1]), 3)


class CloudTests(unittest.TestCase):
    def test_banks_should_have_a_way_in_and_out_when_the_tide_moves_them(self):
        self.assertEqual(len(BANKS), len(numbers('.OutX', RIDGE)))
        self.assertEqual(len(BANKS), len(numbers('.OutY', RIDGE)))
        # One for each bank, and then the Aerie's
        self.assertEqual(len(re.findall(r'\tCloud Bank#cb\d+\t', RIDGE)), len(BANKS) + len(numbers('.AerieX', RIDGE)))

    def test_pearls_should_lie_where_somebody_can_get_them_when_the_cloud_leaves(self):
        for x, y in BANKS:
            with self.subTest(x=x, y=y):
                cells = [(x + dx, y + dy) for dx in range(-4, 5) for dy in range(-4, 5)]
                self.assertGreater(sum(at in STEPS for at in cells), 10)

    def test_rays_should_lie_in_the_cloud_when_they_spawn(self):
        reach = number('.Reach', RIDGE)
        for x, y, w, h in boxes('Cloud Ray'):
            with self.subTest(x=x, y=y):
                cells = [(i, j) for i in range(x - w, x + w + 1) for j in range(y - h, y + h + 1) if (i, j) in STEPS]
                wet = sum(any((i - bx) ** 2 + (j - by) ** 2 <= reach * (reach + 1) for bx, by in BANKS)
                          for i, j in cells)
                self.assertGreater(wet * 2, len(cells))

    def test_bank_should_be_the_look_the_engine_lets_nobody_click_when_it_lies_over_something(self):
        look = json.loads((ROOT / 'deploy/sprites/cloud_bank.json').read_text(encoding='utf-8'))['id']
        self.assertEqual(engine('CLOUD_BANK_LOOK', ENGINE), look)
        self.assertIn(f'\tscript\tCloud Bank#cb0\t{look},{{', RIDGE)


class StriderTests(unittest.TestCase):
    def test_loop_should_be_walkable_when_the_strider_runs_it(self):
        self.assertTrue(all(at in STEPS for at in LOOP))
        for (x, y), (to_x, to_y) in pairwise([*LOOP, LOOP[0]]):
            # F_WalkTo's longest way
            self.assertLessEqual(max(abs(x - to_x), abs(y - to_y)), 14)

    def test_flags_should_stand_on_the_loop_when_hales_path_follows_it(self):
        flags = [PLACES[f"Hale's Flag#cb{k}"] for k in range(8)]
        self.assertEqual(flags, LOOP[:16:2])

    def test_a_walker_should_be_back_out_of_the_puddles_when_sent_to_a_flag(self):
        backs = list(zip(numbers('.BackX', RIDGE), numbers('.BackY', RIDGE), strict=True))
        self.assertEqual(len(backs), 8)
        for (x, y), flag in zip(backs, LOOP[:16:2], strict=True):
            with self.subTest(flag):
                self.assertIn((x, y), STEPS)
                self.assertLessEqual(max(abs(x - flag[0]), abs(y - flag[1])), 3)
                for (a, b), (c, d) in pairwise([*LOOP, LOOP[0]]):
                    for part in range(41):
                        on = (a + (c - a) * part / 40, b + (d - b) * part / 40)
                        self.assertGreaterEqual(max(abs(x - on[0]), abs(y - on[1])), 3)


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        self.assertEqual(number('.StaysIn', RIDGE), 90)     # "a minute and a half"
        self.assertEqual(number('.PearlStays', RIDGE), 60)      # "after a minute"
        for text in (
                f'{number(".Step", RIDGE) * (number(".Full", RIDGE) - 1)} seconds later the inner ledges',
                f'from farther than {engine("FOG_SEES", ENGINE)} cells',
                f'again for {engine("FOG_SHOWS", ENGINE) // 1000} seconds',
                f"You're {number('.Slows', RIDGE)}% slower", f'once every {number(".RayRest", RIDGE)} seconds',
                f'puddles that crackle** for {number(".PuddleStays", RIDGE)} seconds',
                f'One takes {number(".PuddleHurts", RIDGE)}%',
                f'feathers** every {number(".RainEvery", RIDGE)} seconds',
                f'spreads her feathers** every {number(".VolleyEvery", RIDGE)} seconds',
                f'stops over somebody** every {number(".SnatchEvery", RIDGE)} seconds',
                f'rears back** every {number(".BeatEvery", RIDGE)} seconds',
                f'up to her nest** for {number(".VeilStays", RIDGE)} seconds',
                f'Every {number(".SwoopEvery", RIDGE)} seconds she comes down',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        words = {2: 'two', 8: 'eight', 12: 'twelve'}
        costs = {boss: re.search(rf'setarray \.Cost{boss}, (\d+), (\d+);', TOMBS) for boss in (STRIDER, STORMWING)}
        self.assertEqual([cost[1] for cost in costs.values()], ['60911', '60166'])
        for text in (
                f'leaves {words[number(".Pearls", RIDGE)]} each time',
                f'and {words[number(".PearlsMore", RIDGE)]} more for', f'up to {words[number(".PearlsMost", RIDGE)]}',
                f'within {number(".PearlNear", RIDGE)} cells of somebody',
                f'The puddles last {number(".PuddleStays", RIDGE)} seconds',
                f'call it for {costs[STRIDER][2]} Cloud Ray Veils', f'call her for {costs[STORMWING][2]} Stormquills',
        ):
            with self.subTest(text):
                self.assertIn(text, WALK)
        # "two dives"
        self.assertGreaterEqual(number('.Pearls', RIDGE) * 2, 10)


if __name__ == '__main__':
    unittest.main()
