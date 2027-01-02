"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deploy'))

from stars.build import walk_steps  # noqa: E402
from test_forge import number, numbers  # noqa: E402
from test_loose_roots import CLEAR, near, places  # noqa: E402
from test_roost import ACT, apart, boxes, monster  # noqa: E402

FORGE, HALL, PEOPLE, TOMBS = (
    (ROOT / path).read_text(encoding='utf-8') for path in
    ('npc/custom/einherjar.txt', 'npc/custom/hall_of_the_slain.txt', 'npc/custom/einherjar_people.txt',
     'npc/custom/tombs.txt'))
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/einherjar.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
PLACES = {'a5_forge': places('a5_forge', PEOPLE), 'a5_dun04': places('a5_dun04', PEOPLE) | places('a5_dun04', HALL)}
STEPS = {at: walk_steps(at, start) for at, start in (('a5_forge', (140, 133)), ('a5_dun04', (48, 11)))}
ANVILS = list(zip(numbers('.AnvilX', FORGE), numbers('.AnvilY', FORGE), strict=True))
# The Einherjar Warlord and the Valkyrie Queen
HOMES = {31423: (number('.HomeX', FORGE), number('.HomeY', FORGE)), 31055: (number('.HomeX', HALL), number('.HomeY', HALL))}
BOSSES = {31423: 'a5_forge', 31055: 'a5_dun04'}


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for at, spots in PLACES.items():
            for name, cell in spots.items():
                with self.subTest(name):
                    self.assertTrue(near(cell, 2, STEPS[at]))

    def test_places_should_be_clear_of_the_zones_when_only_talking_happens_there(self):
        for at, spots in PLACES.items():
            for name, cell in spots.items():
                if re.match('Anvil|White Furnace', name):       # in the middle of it on purpose
                    continue
                for x, y, w, h in boxes(at):
                    with self.subTest(f'{name}, {x}, {y}'):
                        self.assertGreaterEqual(max(abs(cell[0] - x) - w, abs(cell[1] - y) - h), CLEAR)

    def test_bosses_should_come_back_to_where_they_live_when_called(self):
        for boss, home in HOMES.items():
            with self.subTest(boss):
                spawn = re.search(rf'^{BOSSES[boss]},(\d+),(\d+)\tboss_monster\t[^\t]+\t{boss},', ACT, re.M)
                self.assertEqual(tuple(map(int, spawn.groups())), home)
                self.assertIn(home, STEPS[BOSSES[boss]])
                self.assertIn('NoRandomWalk: true', monster(boss))
        called = {int(boss): (int(x), int(y)) for boss, x, y in
                  re.findall(r'callfunc "F_CallBoss", (\d+), (\d+), (\d+),', PEOPLE)}
        self.assertEqual(called, HOMES)


class ForgeTests(unittest.TestCase):
    def test_anvils_should_be_where_the_script_says_when_a_smith_goes_to_one(self):
        self.assertEqual([PLACES['a5_forge'][f'Anvil#ef{n}'] for n in range(len(ANVILS))], ANVILS)
        for x, y in ANVILS:
            with self.subTest(f'{x}, {y}'):
                self.assertIn((x, y - 1), STEPS['a5_forge'])    # where he stands
                self.assertIn((x, y - 2), STEPS['a5_forge'])    # where they get up

    def test_smiths_should_have_an_anvil_close_by_when_somebody_falls_where_they_live(self):
        least = int(re.search(r'\.@least = (\d+);', FORGE)[1])
        zones = [tuple(map(int, zone)) for zone in
                 re.findall(r'^a5_forge,(\d+),(\d+),(\d+),(\d+)\tmonster\tEinherjar Smith', ACT, re.M)]
        for x, y, w, h in zones:
            with self.subTest(f'{x}, {y}'):
                floor = [cell for cell in STEPS['a5_forge'] if abs(cell[0] - x) <= w and abs(cell[1] - y) <= h]
                self.assertLess(max(min(apart(cell, anvil) for anvil in ANVILS) for cell in floor), least)

    def test_lanes_should_lie_side_by_side_in_front_of_the_anvil_when_the_ranks_march(self):
        lanes = numbers('.LaneX', FORGE)
        self.assertEqual({b - a for a, b in zip(lanes, lanes[1:])}, {11})
        self.assertLessEqual(lanes[0] - 5, HOMES[31423][0] - number('.Strays', FORGE))
        self.assertGreaterEqual(lanes[-1] + 5, HOMES[31423][0] + number('.Strays', FORGE))


class HallTests(unittest.TestCase):
    def test_guards_should_have_floor_under_them_when_they_stand_at_their_posts(self):
        posts = list(zip(numbers('.PostX', HALL), numbers('.PostY', HALL), strict=True))
        self.assertEqual(len(set(posts)), 10)
        for post in posts:
            self.assertIn(post, STEPS['a5_dun04'])

    def test_fires_should_be_where_the_script_warms_people_when_she_lights_them(self):
        fires = list(zip(numbers('.FireX', HALL), numbers('.FireY', HALL), strict=True))
        self.assertEqual([PLACES['a5_dun04'][f'Her Fire#eh{n}'] for n in range(4)], fires)

    def test_runes_should_be_in_reach_when_she_has_chosen_somebody(self):
        runes = list(zip(numbers('.RuneX', HALL), numbers('.RuneY', HALL), strict=True))
        in_time = number('.ChoiceLasts', HALL) * 1000 // 150     # cells at the slowest walking speed without a mount
        x, y = HOMES[31055]
        floor = [cell for cell in STEPS['a5_dun04'] if apart(cell, (x, y)) <= 12]
        for rune in runes:
            ways = walk_steps('a5_dun04', rune)
            with self.subTest(rune):
                self.assertGreater(sum(ways[cell] <= in_time + 2 for cell in floor), len(floor) * 0.9)

    def test_clouds_should_have_floor_to_drift_over_when_the_storm_begins(self):
        for sky in zip(numbers('.SkyX', HALL), numbers('.SkyY', HALL), strict=True):
            self.assertIn(sky, STEPS['a5_dun04'])


class TextTests(unittest.TestCase):
    def test_quest_log_should_name_real_places_when_called(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        log = re.search(r'-- The Einherjar Forge and the Hall of the Slain \(npc.*?\n-- ', log, re.S)[0]
        known = set(HOMES.values()) | {cell for spots in PLACES.values() for cell in spots.values()}
        known |= {(int(x), int(y)) for x, y in re.findall(r'^a5_forge,(\d+),(\d+),0\twarp', ACT, re.M)}
        for x, y in {(int(x), int(y)) for x, y in re.findall(r'\((\d+), (\d+)\)', log)} - known:
            with self.subTest(f'{x}, {y}'):     # where many of them live
                self.assertTrue(any(abs(x - at_x) <= w and abs(y - at_y) <= h
                                    for at_x, at_y, w, h in boxes('a5_forge')))

    def test_guide_should_give_the_scripts_numbers_when_called(self):
        self.assertEqual(number('.Strokes', FORGE), 5)              # "five strokes later"
        self.assertEqual(number('.GuardRests', HALL), 60)           # "A minute after"
        self.assertEqual(number('.PatienceIs', HALL), 180)          # "After 3 minutes"
        self.assertEqual(number('.Sworn', HALL), 50)                # "half damage"
        self.assertIn('.@lasts = isequipped(62316, 62317, 62318) ? 900000 : 300000;', PEOPLE)
        for text in (
                f'He needs to be within {number(".Sees", FORGE)} cells',
                f'It has {number(".Better", FORGE)}% more HP and hits {number(".Better", FORGE)}% harder',
                f'There are {number(".MostRisen", FORGE)} Reforged at once at most, and a Smith rests for '
                f'{number(".Rests", FORGE)} seconds',
                f'you do {re.search(r"SC_TEMPERED, .@lasts, (\d+),", PEOPLE)[1]}% more damage for 5 minutes',
                f'every {number(".HexEvery", FORGE)} seconds and draw a circle',
                f'everybody within {number(".HexReach", FORGE)} cells is a toad',
                f'An Einherjar is one for {number(".ToadFor", FORGE)} seconds',
                f'everybody within 8 cells gets {number(".PrayHeals", FORGE)}% of their HP back',
                f'He swings his sword back** every {number(".CleaveEvery", FORGE)} seconds',
                f'Every {number(".RanksEvery", FORGE)} seconds three of the hall\'s four lanes',
                f'hammers himself back together,** for {number(".HammerStays", FORGE)} seconds',
                f'She takes {number(".Charged", HALL) - 100}% more damage',
                f'stay within {number(".FireReach", HALL)} cells of one of her four fires',
                f'Every {number(".WingEvery", HALL)} seconds her wing takes {number(".WingTakes", HALL)} of it',
                f'every {number(".SnuffEvery", HALL)} seconds she puts a fire out',
                f'every {number(".ChoosesEvery", HALL)} seconds she points at one of you',
                f'has {number(".ChoiceLasts", HALL)} seconds to get to the rune',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        costs = {boss: re.search(rf'setarray \.Cost{boss}, (\d+), (\d+);', TOMBS) for boss in BOSSES}
        self.assertEqual([cost[1] for cost in costs.values()], ['60178', '60178'])
        for text in (f'call him for {costs[31423][2]} Forge Heartcoal', f'call her for {costs[31055][2]} Forge Heartcoal'):
            self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
