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

RIME, PEOPLE, SIDE, TOMBS, WARMTH, BLOWS = (
    (ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
    for name in ('rimeholt', 'rimeholt_people', 'act5_side', 'tombs', 'warmth', 'act4_blows'))
SPEC = (ROOT / 'deploy/uniques/spec.py').read_text(encoding='utf-8')
GUIDE, WALK = (re.sub(r'\s+', ' ', (ROOT / f'portal/src/{page}/rimeholt.md').read_text(encoding='utf-8'))
               for page in ('guides', 'wiki'))
MAPS = ('a5_ice01', 'a5_ice02', 'a5_ice03')
PLACES = {at: places(at, PEOPLE) | places(at, SIDE) for at in MAPS}
STEPS = {at: walk_steps(at, start) for at, start in zip(MAPS, ((157, 22), (151, 142), (149, 26)), strict=True)}
# The Frostvein Mineral, the Rimemane Prowler, the Fimbul Shade and Rimefang, in the order of .HomeX
BOSSES = {31415: 'a5_ice01', 31416: 'a5_ice02', 31417: 'a5_ice03', 31053: 'a5_ice03'}
FIRST = numbers('.First', RIME)
FIRES = list(zip(numbers('.FireX', RIME), numbers('.FireY', RIME), strict=True))
ICE = list(zip(numbers('.IceX', RIME), numbers('.IceY', RIME), strict=True))
HALL = number('.Hall', RIME)


def floor_of(fire):
    return sum(fire >= first for first in FIRST[1:])


class PlaceTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_a_player_goes_to(self):
        for at in MAPS:
            for name, cell in PLACES[at].items():
                with self.subTest(name):
                    self.assertTrue(near(cell, 2, STEPS[at]))

    def test_places_should_be_clear_of_the_zones_when_given_every_spawn_box(self):
        for at in MAPS:
            for name, cell in PLACES[at].items():
                for x, y, w, h in boxes(at):
                    with self.subTest(f'{name}, {x}, {y}'):
                        self.assertGreaterEqual(max(abs(cell[0] - x) - w, abs(cell[1] - y) - h), CLEAR)

    def test_bosses_should_come_back_to_where_they_live_when_called(self):
        homes = list(zip(numbers('.HomeX', RIME), numbers('.HomeY', RIME), strict=True))
        for (boss, at), home in zip(BOSSES.items(), homes, strict=True):
            with self.subTest(boss):
                spawn = re.search(rf'^{at},(\d+),(\d+)\tboss_monster\t[^\t]+\t{boss},', ACT, re.M)
                self.assertEqual(tuple(map(int, spawn.groups())), home)
                self.assertIn(home, STEPS[at])
                self.assertIn('NoRandomWalk: true', monster(boss))
        called = {int(boss): (int(x), int(y)) for boss, x, y in
                  re.findall(r'callfunc "F_CallBoss", (\d+), (\d+), (\d+),', PEOPLE)}
        self.assertEqual(called, {31415: homes[0], 31053: homes[3]})


class FireTests(unittest.TestCase):
    def test_fires_should_be_within_reach_when_somebody_is_freezing(self):
        self.assertEqual(FIRST[-1], len(FIRES))
        for fire, cell in enumerate(FIRES):
            with self.subTest(fire=fire, cell=cell):
                self.assertTrue(near(cell, 2, STEPS[MAPS[floor_of(fire)]]))

    def test_every_floor_should_have_a_fire_close_by_when_somebody_loses_their_warmth(self):
        for floor, at in enumerate(MAPS):
            fires = FIRES[FIRST[floor]:FIRST[floor + 1]]
            far = max(min(apart(cell, fire) for fire in fires) for cell in STEPS[at])
            with self.subTest(at):
                self.assertLessEqual(far, 75)       # a third of what 100 Warmth lasts, on foot

    def test_bosses_should_have_a_fire_to_fight_by_when_they_stay_close_to_home(self):
        homes = zip(numbers('.HomeX', RIME), numbers('.HomeY', RIME), strict=True)
        for (boss, at), home in zip(BOSSES.items(), homes, strict=True):
            floor = MAPS.index(at)
            with self.subTest(boss):
                self.assertLessEqual(min(apart(home, fire) for fire in FIRES[FIRST[floor]:FIRST[floor + 1]]),
                                     number('.Strays', RIME))

    def test_lights_should_have_a_marker_of_their_own_when_a_floor_shows_its_braziers(self):
        marks = {798 + fire - FIRST[floor_of(fire)] for fire in range(len(FIRES))}
        shows = PEOPLE[PEOPLE.index('function\tscript\tF_RimeMarks'):]
        quests = {int(mark) for mark in re.findall(r'\b(81\d)\b', shows)}
        self.assertFalse(marks & quests)

    def test_props_should_not_pass_for_a_boss_when_somebody_looks_for_a_trove(self):
        for prop in (31602, 31603, 31997):      # F_BossNear goes by that mode
            self.assertNotIn('StatusImmune', monster(prop))

    def test_wraiths_should_reach_the_halls_fires_when_somebody_keeps_them(self):
        ways = [walk_steps('a5_ice03', moth) for moth in
                zip(numbers('.MothX', RIME), numbers('.MothY', RIME), strict=True)]
        for way, (x, y) in zip(ways, FIRES[HALL:HALL + 4], strict=True):
            steps = [way[cell] for cell in way.keys() & {(x + i, y + j) for i in range(-2, 3) for j in range(-2, 3)}]
            self.assertLessEqual(min(steps), 14)        # F_WalkTo's longest way around something


class LakeTests(unittest.TestCase):
    def test_black_ice_should_lie_where_mammoths_run_when_somebody_lures_them(self):
        reach = number('.IceReach', RIME)
        for x, y in ICE:
            cells = [(x + i, y + j) for i in range(-reach, reach + 1) for j in range(-reach, reach + 1)]
            with self.subTest(x=x, y=y):
                self.assertGreater(sum(cell in STEPS['a5_ice02'] for cell in cells), len(cells) * 0.8)


class TextTests(unittest.TestCase):
    def test_guide_should_give_the_scripts_numbers_when_called(self):
        self.assertEqual(number('.Burns', RIME), 240)           # "for four minutes"
        self.assertEqual(number('.HoleHeals', RIME), 120)       # "After two minutes"
        self.assertEqual(number('.IceHolds', RIME), 3)          # "Three Rime Mammoths"
        for text in (
                f'Within {number(".Warms", RIME)} cells of a fire',
                f'after {("one", "two", "three", "four", "five")[number(".Puffs", RIME) - 1]} seconds it\'s out',
                f'grows three crystals** around itself every {number(".GrowEvery", RIME)} seconds',
                f'rears up** every {number(".RoarEvery", RIME)} seconds',
                f'has a blizzard around it** for {number(".StormStays", RIME)} seconds',
                f'He howls** every {number(".HowlEvery", RIME)} seconds',
                f'Ice comes up** every {number(".PillarEvery", RIME)} seconds',
                f'15% more damage for {number(".StaggerStays", RIME)} seconds',
        ):
            with self.subTest(text):
                self.assertIn(text, GUIDE)
        self.assertEqual(re.findall(r'isequipped\((\d+), (\d+), (\d+)\)', WARMTH), [('62310', '62311', '62312')])
        self.assertIn("('You lose Warmth half as fast', None)", SPEC)

    def test_blows_should_take_warmth_from_whoever_they_hit_when_the_guide_says_so(self):
        takes = {int(mob): int(warmth) for cases, warmth in
                 re.findall(r'((?:\tcase \d+:[^\n]*\n)+)\t\tcallfunc "F_LoseWarmth", (\d+);', BLOWS)
                 for mob in re.findall(r'case (\d+)', cases)}
        self.assertEqual(takes, {31385: 10, 31038: 15, 31388: 15})
        self.assertIn('The blows of the Hag, the Wraith and the Maiden take 10 to 15 Warmth too', GUIDE)
        shapes = dict(zip(numbers('$@BlowMob', BLOWS), numbers('$@BlowShape', BLOWS), strict=True))
        self.assertFalse({shapes[mob] for mob in takes} & {2, 4})        # a line never gets as far as what it takes

    def test_warmth_should_stay_as_it_is_when_somebody_is_hit_where_it_isnt_cold(self):
        self.assertIn('F_LoseWarmth\t{\n\tif (gettimetick(2) > @rimeseen + 2)\n\t\treturn;\n', WARMTH)

    def test_walkthrough_should_give_the_scripts_numbers_when_called(self):
        costs = {boss: re.search(rf'setarray \.Cost{boss}, (\d+), (\d+);', TOMBS) for boss in BOSSES}
        self.assertEqual([cost[1] for cost in costs.values()], ['60170', '60171', '60926', '60925'])
        for text in (
                f'call it for {costs[31415][2]} Winter Tears', f'call it for {costs[31416][2]} Tusk Slivers',
                f'call it for {costs[31417][2]} Snowlace', f'call him for {costs[31053][2]} pieces of Giant\'s Sinew',
                f"If you're more than {number('.TooFar', PEOPLE)} cells away",
                f'After {number(".Waits", PEOPLE)} seconds it goes back',
        ):
            with self.subTest(text):
                self.assertIn(text, WALK)


if __name__ == '__main__':
    unittest.main()
